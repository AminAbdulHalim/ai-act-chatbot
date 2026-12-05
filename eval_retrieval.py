"""Misst nur das Retrieval zum Testset (Regeln: docs/testset-richtlinie.md, §2 bis §7).

Aufruf:  python eval_retrieval.py               misst und schreibt ein Log nach logs/
         python eval_retrieval.py --selbsttest  prüft die Auswertung an erfundenen Daten
Es wird keine API aufgerufen.
"""
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from ai_act_index import DB_PFAD, MODELL, oeffne_index, suche
from eval_hilfen import rang_der_frage, richtige_stelle
from retrieval_test import STUFEN, hit_at

TESTSET = "testset.json"
TAG = "testset-v1"
COLLECTION = "ai_act"  # wie in ai_act_chat.py; dort nicht importiert, weil das die .env lädt
K_MAX = 25
K_WERTE = (20, 25)
# retrieval_test.py geht bis 50, wir suchen aber nur 25 Treffer (§7)
N_STUFEN = tuple(n for n in STUFEN if n <= K_MAX)


def sha256(pfad):
    """Fingerabdruck einer Datei: Ändert sich ein Byte, ändert sich der ganze Wert."""
    return hashlib.sha256(Path(pfad).read_bytes()).hexdigest()


def git(*argumente):
    """Führt einen git-Befehl aus und gibt seine Ausgabe zurück (Abbruch bei Fehler)."""
    lauf = subprocess.run(["git", *argumente], capture_output=True, text=True,
                          encoding="utf-8", check=True)
    return lauf.stdout.strip()


def herkunft_von(eintrag):
    """'neu' oder 'alt' (§6: retrieval, grenzen und readme zählen als alt)."""
    return "neu" if "neu" in eintrag["herkunft"] else "alt"


def teilmenge_von(eintrag):
    """Ordnet einen Eintrag für den Stilvergleich ein (§5)."""
    gruppe = eintrag.get("gruppe")  # .get: None, wenn das Feld fehlt
    if not gruppe:
        return "Einzelfragen"
    stil = "-" + eintrag["id"].rsplit("-", 1)[1]  # "bussgeld-2" -> "-2"
    # geltung folgt der Stilkonvention nicht und steht deshalb für sich
    return f"geltung {stil}" if eintrag["id"].startswith("geltung-") else f"Stil {stil}"


def messe(eintrag, treffer):
    """Alle Maße für einen Eintrag als Dict (das landet auch im Log)."""
    return {
        "id": eintrag["id"],
        "herkunft": herkunft_von(eintrag),
        "teilmenge": teilmenge_von(eintrag),
        "beantwortbar": eintrag["beantwortbar"],
        "rang": rang_der_frage(eintrag, treffer),
        "richtige_stelle": {str(k): richtige_stelle(eintrag, treffer, k) for k in K_WERTE},
        # Ohne Chunk-Text, damit das Log klein bleibt
        "treffer": [{s: t[s] for s in ("rang", "quelle", "chunk_nr", "abstand")}
                    for t in treffer],
    }


def zaehle(ergebnisse):
    """Fasst eine Liste von Messungen als Anzahlen zusammen: [Treffer, Gesamtzahl]."""
    raenge = [e["rang"] for e in ergebnisse if e["beantwortbar"]]
    summe = {f"Hit@{n}": [hit_at(raenge, n), len(raenge)] for n in N_STUFEN}
    for k in K_WERTE:
        # None heißt "Maß gilt hier nicht" und zählt weder oben noch unten
        werte = [e["richtige_stelle"][str(k)] for e in ergebnisse
                 if e["richtige_stelle"][str(k)] is not None]
        summe[f"richtige Stelle K={k}"] = [sum(werte), len(werte)]  # True zählt als 1
    return summe


def werte_aus(ergebnisse):
    """Zählt getrennt nach herkunft und darin nach Teilmenge; alt und neu nie zusammen."""
    auswertung = {}
    for herkunft in ("alt", "neu"):
        eigene = [e for e in ergebnisse if e["herkunft"] == herkunft]
        tabelle = {"alle": zaehle(eigene)}
        for name in sorted({e["teilmenge"] for e in eigene}):
            tabelle[name] = zaehle([e for e in eigene if e["teilmenge"] == name])
        auswertung[herkunft] = tabelle
    return auswertung


def drucke(auswertung):
    for herkunft, tabelle in auswertung.items():
        print(f"\n=== herkunft: {herkunft} ===")
        for name, summe in tabelle.items():
            print(f"  {name}")
            for mass, (treffer, gesamt) in summe.items():
                print(f"    {mass:<22} {treffer} von {gesamt}")


def stand():
    """Hält fest, gegen welchen Stand gemessen wird. Bricht ab, wenn das Testset abweicht."""
    # Vergleicht die Datei auf der Festplatte mit der Fassung im Tag
    if git("diff", "--name-only", TAG, "--", TESTSET):
        sys.exit(f"Abbruch: {TESTSET} weicht vom Tag {TAG} ab.")
    return {
        "zeitstempel": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "testset_sha256": sha256(TESTSET),
        "tag": TAG,
        "tag_commit": git("rev-parse", f"{TAG}^{{commit}}"),
        "head_commit": git("rev-parse", "HEAD"),
        # Leer = alles committet; "??" markiert Dateien, die git noch nicht kennt
        "git_status": git("status", "--porcelain").splitlines(),
        "skripte_sha256": {p: sha256(p) for p in
                           ("eval_retrieval.py", "eval_hilfen.py", "ai_act_index.py")},
    }


def main():
    kopf = stand()
    zeilen = Path(TESTSET).read_text(encoding="utf-8")
    eintraege = json.loads(zeilen)

    modell, sammlung = oeffne_index(COLLECTION)  # einmal, vor der Schleife
    kopf.update(modell=MODELL, db=DB_PFAD, collection=COLLECTION,
                chunks_in_collection=sammlung.count(), treffer_je_suche=K_MAX)

    # Eine Suche je Eintrag; K = 20 sind die ersten 20 davon
    ergebnisse = [messe(e, suche(modell, sammlung, e["frage"], K_MAX)) for e in eintraege]
    auswertung = werte_aus(ergebnisse)
    drucke(auswertung)

    ordner = Path("logs")
    ordner.mkdir(exist_ok=True)
    pfad = ordner / f"retrieval-{datetime.datetime.now():%Y%m%d-%H%M%S}.json"
    log = {"stand": kopf, "auswertung": auswertung, "ergebnisse": ergebnisse}
    # "x": neu anlegen, niemals ein vorhandenes Log überschreiben
    with open(pfad, "x", encoding="utf-8") as datei:
        json.dump(log, datei, ensure_ascii=False, indent=2)
    print(f"\nLog: {pfad}")


def selbsttest():
    """Erfundene Einträge und Treffer, damit nichts vom echten Ergebnis sichtbar wird."""
    def eintrag(kennung, gruppe, herkunft, beantwortbar=True):
        return {"id": kennung, "gruppe": gruppe, "herkunft": herkunft,
                "beantwortbar": beantwortbar, "erwartet": ["Artikel 1"], "regel": "einer",
                "werte": [{"typ": "text", "wert": "abc", "pflicht": True}]}

    def treffer(rang):
        return [{"rang": rang, "quelle": "Artikel 1", "chunk_nr": 0, "abstand": 0.1,
                 "text": "abc"}]

    assert teilmenge_von(eintrag("x-y-2", "x-y", ["neu"])) == "Stil -2"
    assert teilmenge_von(eintrag("geltung-3", "geltungsbeginn", ["neu"])) == "geltung -3"
    assert teilmenge_von(eintrag("solo-1", None, ["neu"])) == "Einzelfragen"
    assert herkunft_von(eintrag("a-1", None, ["readme", "grenzen"])) == "alt"

    ergebnisse = [
        messe(eintrag("a-1", "a", ["neu"]), treffer(20)),  # Grenze: zählt bei K = 20
        messe(eintrag("a-2", "a", ["neu"]), treffer(21)),  # erst bei K = 25
        messe(eintrag("b-1", None, ["neu"], beantwortbar=False), treffer(1)),
        messe(eintrag("c-1", None, ["retrieval"]), treffer(1)),
    ]
    neu = werte_aus(ergebnisse)["neu"]["alle"]
    assert neu["Hit@20"] == [1, 2] and neu["Hit@25"] == [2, 2]  # b-1 zählt nicht mit
    assert neu["richtige Stelle K=20"] == [1, 2]
    assert neu["richtige Stelle K=25"] == [2, 2]
    assert werte_aus(ergebnisse)["alt"]["alle"]["Hit@1"] == [1, 1]
    assert "treffer" in ergebnisse[0] and "text" not in ergebnisse[0]["treffer"][0]
    print("Selbsttest bestanden.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        selbsttest()
    elif sys.argv[1:]:
        sys.exit("Unbekanntes Argument. Erlaubt ist nur --selbsttest.")
    else:
        main()
