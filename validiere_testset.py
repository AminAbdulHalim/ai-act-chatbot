"""Prüft testset.json gegen die [Skript]-Regeln aus docs/testset-richtlinie.md.

Aufruf:  python validiere_testset.py                  (prüft testset.json)
         python validiere_testset.py andere.json      (prüft eine andere Datei)
         python validiere_testset.py --selbsttest     (Negativtests)
Exit-Code: 0 = gültig, 1 = Fehler.

Grenze: Geprüft wird die Form, nicht der Inhalt. Ob ein werte-Eintrag wirklich im
Soll-Artikel steht, ist von Hand in docs/testset-belege.md belegt.
"""
import copy
import datetime
import json
import re
import sys
import tempfile
from pathlib import Path

import chromadb

from ai_act_index import DB_PFAD

COLLECTION = "ai_act"
FELDER = {"id", "herkunft", "gruppe", "frage", "beantwortbar",
          "erwartet", "regel", "kernaussage", "werte"}
ALTE_HERKUNFT = {"retrieval", "grenzen", "readme"}
# Diese Felder müssen innerhalb einer Gruppe gleich sein
GRUPPENFELDER = ("beantwortbar", "erwartet", "regel", "kernaussage", "werte")


def quellen_aus_index():
    """Liest alle verschiedenen quelle-Namen aus den Metadaten der Collection."""
    sammlung = chromadb.PersistentClient(path=DB_PFAD).get_collection(COLLECTION)
    # get() ohne Suchfrage liefert alle Einträge; wir brauchen nur die Metadaten
    metadaten = sammlung.get(include=["metadatas"])["metadatas"]
    return {m["quelle"] for m in metadaten}


def lies_eintraege(text):
    """Liest die JSON-Liste und merkt sich zu jedem Eintrag seine Zeilennummer.

    Gibt eine Liste von Paaren (zeile, eintrag) zurück.
    """
    daten = json.loads(text)  # prüft zuerst, ob die Datei insgesamt gültiges JSON ist
    if not isinstance(daten, list):
        raise ValueError("Die Datei muss eine JSON-Liste enthalten.")
    leser = json.JSONDecoder()
    position = text.index("[") + 1
    ergebnis = []
    for _ in daten:
        # Leerraum und Kommas vor dem nächsten Eintrag überspringen
        while text[position] in " \t\r\n,":
            position += 1
        # raw_decode liest genau einen Wert und sagt, wo er endet
        eintrag, ende = leser.raw_decode(text, position)
        zeile = text.count("\n", 0, position) + 1
        ergebnis.append((zeile, eintrag))
        position = ende
    return ergebnis


def ist_text(wert):
    """True, wenn wert ein String ist, der nicht nur aus Leerzeichen besteht."""
    return isinstance(wert, str) and wert.strip() != ""


def pruefe_wert(w):
    """Prüft ein Element aus werte. Gibt eine Liste von Fehlertexten zurück."""
    if not isinstance(w, dict) or set(w) != {"typ", "wert", "pflicht"}:
        return ["werte: jedes Element braucht genau typ, wert, pflicht"]
    fehler = []
    typ, wert = w["typ"], w["wert"]
    if typ == "datum":
        # Erst die Form prüfen, dann, ob es den Tag wirklich gibt
        if not (isinstance(wert, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", wert)):
            fehler.append(f"datum nicht in der Form JJJJ-MM-TT: {wert!r}")
        else:
            try:
                datetime.date.fromisoformat(wert)
            except ValueError:
                fehler.append(f"datum gibt es nicht: {wert!r}")
    elif typ == "betrag":
        # type(...) is int statt isinstance: True/False zählen in Python sonst als int
        if type(wert) is not int:
            fehler.append(f"betrag ist keine ganze Zahl: {wert!r}")
    elif typ == "text":
        if not ist_text(wert):
            fehler.append(f"text-Wert ist leer oder kein Text: {wert!r}")
    else:
        fehler.append(f"typ unbekannt: {typ!r}")
    if type(w["pflicht"]) is not bool:
        fehler.append(f"pflicht ist nicht true/false: {w['pflicht']!r}")
    return fehler


def pruefe_eintrag(e, quellen):
    """Prüft einen einzelnen Eintrag. Gibt eine Liste von (abschnitt, text) zurück."""
    if not isinstance(e, dict):
        return [(5, "Eintrag ist kein Objekt")]
    if set(e) != FELDER:
        # Ohne vollständige Felder wären die weiteren Prüfungen nicht möglich
        return [(5, f"Felder falsch: fehlen {sorted(FELDER - set(e))}, "
                    f"zu viel {sorted(set(e) - FELDER)}")]
    fehler = []
    if not ist_text(e["id"]):
        fehler.append((5, "id ist leer oder kein Text"))
    if not ist_text(e["frage"]):
        fehler.append((5, "frage ist leer oder kein Text"))
    if e["gruppe"] is not None and not ist_text(e["gruppe"]):
        fehler.append((5, "gruppe muss null oder ein Name sein"))

    # Abschnitt 6: herkunft
    herkunft = e["herkunft"]
    erlaubt = ALTE_HERKUNFT | {"neu"}  # | vereinigt zwei Mengen
    if not (isinstance(herkunft, list) and herkunft
            and all(isinstance(h, str) and h in erlaubt for h in herkunft)):
        fehler.append((6, f"herkunft unzulässig: {herkunft!r}"))
    elif "neu" in herkunft and ALTE_HERKUNFT & set(herkunft):  # & = Schnittmenge
        fehler.append((6, "neu steht zusammen mit einem alten Wert"))

    # Abschnitt 4: werte
    if not isinstance(e["werte"], list):
        fehler.append((4, "werte ist keine Liste"))
    else:
        for w in e["werte"]:
            fehler += [(4, text) for text in pruefe_wert(w)]

    # Abschnitt 2: erwartet muss eine Liste von Namen aus dem Index sein
    erwartet = e["erwartet"]
    if not (isinstance(erwartet, list) and all(isinstance(a, str) for a in erwartet)):
        return fehler + [(2, "erwartet ist keine Liste von Namen")]
    for name in erwartet:
        if name not in quellen:
            fehler.append((2, f"'{name}' kommt nicht als quelle im Index vor"))
    if len(set(erwartet)) != len(erwartet):
        fehler.append((2, "erwartet enthält einen Namen doppelt"))

    # Abschnitt 3: beantwortbar
    if e["beantwortbar"] is False:
        soll_leer = {"erwartet": [], "regel": None, "kernaussage": None, "werte": []}
        for feld, leer in soll_leer.items():
            if e[feld] != leer:
                fehler.append((3, f"beantwortbar=false, aber {feld} ist nicht {json.dumps(leer)}"))
    elif e["beantwortbar"] is True:
        if not erwartet:
            fehler.append((3, "beantwortbar=true, aber erwartet ist leer"))
        if not ist_text(e["kernaussage"]):
            fehler.append((3, "beantwortbar=true, aber kernaussage fehlt"))
        # Abschnitt 2: regel passt zur Anzahl der Artikel
        if e["regel"] not in ("einer", "alle"):
            fehler.append((2, f"regel muss 'einer' oder 'alle' sein: {e['regel']!r}"))
        elif e["regel"] == "alle" and len(erwartet) < 2:
            fehler.append((2, "regel 'alle' braucht mindestens zwei Artikel"))
    else:
        fehler.append((3, "beantwortbar ist nicht true/false"))
    return fehler


def pruefe_alle(eintraege, quellen):
    """Prüft alle Einträge samt ids und Gruppen. Gibt (zeile, abschnitt, text) zurück."""
    fehler = []
    gesehen = {}  # id -> Zeile, in der sie zuerst vorkam
    gruppen = {}  # Gruppenname -> Liste von (zeile, eintrag)
    for zeile, e in eintraege:
        fehler += [(zeile, abschnitt, text) for abschnitt, text in pruefe_eintrag(e, quellen)]
        if not isinstance(e, dict):
            continue
        kennung = e.get("id")
        if isinstance(kennung, str):
            if kennung in gesehen:
                fehler.append((zeile, 5, f"id '{kennung}' schon in Zeile {gesehen[kennung]}"))
            else:
                gesehen[kennung] = zeile
        if ist_text(e.get("gruppe")):
            gruppen.setdefault(e["gruppe"], []).append((zeile, e))

    # Abschnitt 5: Gruppen
    for name, mitglieder in gruppen.items():
        erste_zeile, erster = mitglieder[0]
        if len(mitglieder) < 2:
            fehler.append((erste_zeile, 5, f"Gruppe '{name}' hat nur einen Eintrag"))
        for zeile, e in mitglieder[1:]:
            for feld in GRUPPENFELDER:
                if e.get(feld) != erster.get(feld):
                    fehler.append((zeile, 5, f"Gruppe '{name}': {feld} weicht von Zeile {erste_zeile} ab"))
    return fehler


def pruefe_datei(pfad, quellen):
    """Prüft eine Datei, gibt die Fehler aus und liefert den Exit-Code (0 oder 1)."""
    try:
        eintraege = lies_eintraege(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError) as ausnahme:  # JSONDecodeError ist ein ValueError
        print(f"{pfad}: nicht lesbar: {ausnahme}")
        return 1
    if not eintraege:
        print(f"{pfad}: keine Einträge")
        return 1
    fehler = pruefe_alle(eintraege, quellen)
    for zeile, abschnitt, text in sorted(fehler):
        print(f"{pfad}:{zeile}: Abschnitt {abschnitt}: {text}")
    if fehler:
        print(f"{len(fehler)} Fehler")
        return 1
    print(f"ok: {len(eintraege)} Einträge")
    return 0


def selbsttest(quellen):
    """Macht pro Regel eine kaputte Kopie und prüft, dass sie abgelehnt wird.

    Grenze: Grundlage ist immer testset.json im aktuellen Ordner, auch wenn sonst
    andere Dateien geprüft werden. Eine Dateiangabe nach --selbsttest wird ignoriert.
    """
    original = json.loads(Path("testset.json").read_text(encoding="utf-8"))

    # Beispiel-Einträge aus dem echten Testset heraussuchen (Positionen in der Liste)
    ja = next(i for i, e in enumerate(original) if e["beantwortbar"] and e["gruppe"] is None
              and len(e["erwartet"]) == 1)
    nein = next(i for i, e in enumerate(original) if not e["beantwortbar"] and e["gruppe"] is None)
    erste_gruppe = next(e["gruppe"] for e in original if e["gruppe"])
    variante = [i for i, e in enumerate(original) if e["gruppe"] == erste_gruppe][1]

    def wert(typ, w, pflicht=True):
        return [{"typ": typ, "wert": w, "pflicht": pflicht}]

    # (Beschreibung, Position, Änderungen, Teil der erwarteten Meldung)
    faelle = [
        # id eines ANDEREN Eintrags übernehmen (nein ist nie derselbe Eintrag wie ja)
        ("doppelte id", ja, {"id": original[nein]["id"]}, "schon in Zeile"),
        ("leere frage", ja, {"frage": " "}, "frage ist leer"),
        ("false mit erwartet", nein, {"erwartet": ["Artikel 1"]}, "aber erwartet ist nicht"),
        ("false mit regel", nein, {"regel": "einer"}, "aber regel ist nicht"),
        ("false mit kernaussage", nein, {"kernaussage": "x"}, "aber kernaussage ist nicht"),
        ("false mit werten", nein, {"werte": wert("text", "x")}, "aber werte ist nicht"),
        ("true ohne erwartet", ja, {"erwartet": []}, "erwartet ist leer"),
        ("true ohne regel", ja, {"regel": None}, "regel muss"),
        ("true ohne kernaussage", ja, {"kernaussage": ""}, "kernaussage fehlt"),
        ("beantwortbar als Text", ja, {"beantwortbar": "ja"}, "nicht true/false"),
        ("alle mit einem Artikel", ja, {"regel": "alle"}, "mindestens zwei"),
        ("falscher Name", ja, {"erwartet": ["Artikel 999"]}, "nicht als quelle"),
        ("falsche Schreibweise", ja, {"erwartet": ["Anhang III"]}, "nicht als quelle"),
        ("unbekannte herkunft", ja, {"herkunft": ["alt"]}, "herkunft unzulässig"),
        ("neu plus alt", ja, {"herkunft": ["neu", "readme"]}, "zusammen mit"),
        ("unbekannter typ", ja, {"werte": wert("zahl", 1)}, "typ unbekannt"),
        ("deutsches Datum", ja, {"werte": wert("datum", "02.08.2026")}, "JJJJ-MM-TT"),
        ("unmögliches Datum", ja, {"werte": wert("datum", "2026-02-30")}, "gibt es nicht"),
        ("Betrag als Text", ja, {"werte": wert("betrag", "15 000")}, "keine ganze Zahl"),
        ("Betrag mit Komma", ja, {"werte": wert("betrag", 1.5)}, "keine ganze Zahl"),
        ("pflicht als Text", ja, {"werte": wert("text", "x", "ja")}, "nicht true/false"),
        ("Gruppe mit einem Eintrag", ja, {"gruppe": "allein"}, "nur einen Eintrag"),
        ("Variante: beantwortbar", variante, {"beantwortbar": False}, "beantwortbar weicht"),
        ("Variante: erwartet", variante, {"erwartet": ["Artikel 1"]}, "erwartet weicht"),
        ("Variante: regel", variante, {"regel": "alle"}, "regel weicht"),
        ("Variante: kernaussage", variante, {"kernaussage": "anders"}, "kernaussage weicht"),
        ("Variante: werte", variante, {"werte": wert("text", "anders")}, "werte weicht"),
    ]

    durchgefallen = 0

    def melde(name, bestanden):
        nonlocal durchgefallen  # die Zählvariable aus der äußeren Funktion ändern
        print(f"{'ok  ' if bestanden else 'FEHL'} {name}")
        if not bestanden:
            durchgefallen += 1

    # Gegenprobe: das unveränderte Testset darf keinen Fehler liefern
    melde("unverändertes Testset wird angenommen",
          pruefe_alle(list(enumerate(original, 1)), quellen) == [])

    for name, position, aenderung, erwartete_meldung in faelle:
        kopie = copy.deepcopy(original)  # tiefe Kopie: das Original bleibt unberührt
        kopie[position].update(aenderung)
        meldungen = [text for _, _, text in pruefe_alle(list(enumerate(kopie, 1)), quellen)]
        melde(name, any(erwartete_meldung in m for m in meldungen))

    kopie = copy.deepcopy(original)
    del kopie[ja]["kernaussage"]
    melde("fehlendes Feld", any("Felder falsch" in t for _, _, t
                                in pruefe_alle(list(enumerate(kopie, 1)), quellen)))

    # Ganzer Weg über eine Datei: kaputtes JSON und kaputter Inhalt müssen 1 ergeben
    kaputt = copy.deepcopy(original)
    kaputt[ja]["erwartet"] = ["Artikel 999"]
    with tempfile.TemporaryDirectory() as ordner:  # wird danach automatisch gelöscht
        datei = Path(ordner) / "kaputt.json"
        for name, inhalt in (("Datei mit falschem Namen", json.dumps(kaputt, indent=1)),
                             ("Datei mit kaputtem JSON", "[{")):
            datei.write_text(inhalt, encoding="utf-8")
            melde(f"{name}: Exit-Code 1", pruefe_datei(datei, quellen) == 1)

    print(f"\n{durchgefallen} Tests durchgefallen")
    return 1 if durchgefallen else 0


if __name__ == "__main__":
    quellen = quellen_aus_index()
    argument = sys.argv[1] if len(sys.argv) > 1 else "testset.json"
    if argument == "--selbsttest":
        sys.exit(selbsttest(quellen))
    sys.exit(pruefe_datei(argument, quellen))
