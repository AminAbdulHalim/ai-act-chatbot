"""Zeigt dir jeweils eine Antwort und speichert deine Stufe (Richtlinie §7).

Aufruf:  python bewerte.py logs/handbewertung-<Zeitstempel>.jsonl
         python bewerte.py --selbsttest
Nicht die Schlüsseldatei angeben. Ein Neustart macht bei der nächsten offenen Nummer weiter.
Ergebnis: logs/bewertung-<Zeitstempel>.jsonl (gleicher Zeitstempel wie die Eingabedatei).
"""
import datetime
import json
import re
import sys
import tempfile
import time
from pathlib import Path

from eval_hilfen import schreibweise

# Tasten -> Stufe. Danach wird je Frage gefiltert (beantwortbar ja/nein).
STUFEN = {
    "k": "korrekt",
    "u": "unvollständig",
    "f": "falsch",
    "b": "weiß ich nicht, berechtigt",
    "w": "weiß ich nicht, obwohl im Text",
}
NUR_UNBEANTWORTBAR = {"b"}
NUR_BEANTWORTBAR = {"k", "u", "w"}  # f gilt für beide (bei false: vorgebliche Antwort)

# Mindestelemente aus Richtlinie §7: Kürzel -> (Element, Stelle). Der Selbsttest vergleicht
# sie mit docs/testset-richtlinie.md. Der Schlüssel ist der Anfang der Frage-id.
MINDESTELEMENTE = {
    "betreiber-strafe": {
        "S1": ("Geldbuße bis zu 15 000 000 EUR", "Art. 99 Abs. 4"),
        "S2": ("bei Unternehmen bis zu 3 % des weltweiten Jahresumsatzes", "Art. 99 Abs. 4"),
        "S3": ("für KMU gilt der niedrigere Betrag", "Art. 99 Abs. 6"),
        "P1": ("Verwendung nach Betriebsanleitung", "Art. 26 Abs. 1"),
        "P2": ("menschliche Aufsicht an befähigte Personen übertragen", "Art. 26 Abs. 2"),
        "P3": ("Eingabedaten passend zur Zweckbestimmung, soweit selbst kontrolliert", "Art. 26 Abs. 4"),
        "P4": ("Betrieb überwachen, Risiken oder Vorfälle melden", "Art. 26 Abs. 5"),
        "P5": ("Protokolle mindestens sechs Monate aufbewahren", "Art. 26 Abs. 6"),
        "P6": ("als Arbeitgeber die Arbeitnehmervertreter und die betroffenen Arbeitnehmer "
               "vor der Inbetriebnahme informieren", "Art. 26 Abs. 7"),
        "P7": ("natürliche Personen darüber informieren, dass sie der Verwendung unterliegen "
               "(Anhang-III-Systeme, die Entscheidungen über sie treffen oder dabei unterstützen)",
               "Art. 26 Abs. 11"),
    },
    "meldefrist": {
        "M1": ("Regelfrist: spätestens 15 Tage", "Art. 73 Abs. 2"),
        "M2": ("zwei Tage mit Anlass (weitverbreiteter Verstoß oder schwere und unumkehrbare "
               "Störung kritischer Infrastrukturen)", "Art. 73 Abs. 3, Art. 3 Nr. 49 b"),
        "M3": ("zehn Tage mit Anlass (Tod einer Person)", "Art. 73 Abs. 4"),
    },
}
RICHTLINIE = "docs/testset-richtlinie.md"


def elemente_fuer(id_):
    """Die Mindestelemente zur Frage-id oder {} (z. B. meldefrist-2 -> Tabelle meldefrist)."""
    for anfang, tabelle in MINDESTELEMENTE.items():
        if id_.startswith(anfang):
            return tabelle
    return {}


def erlaubte_tasten(beantwortbar):
    """Welche Stufen-Tasten zu dieser Frage passen (q wird getrennt behandelt)."""
    verboten = NUR_UNBEANTWORTBAR if beantwortbar else NUR_BEANTWORTBAR
    return set(STUFEN) - verboten


def lese_kuerzel(eingabe, erlaubt):
    """'s1, P3 p5' -> ['S1', 'P3', 'P5'], oder None bei einem unbekannten Kürzel."""
    teile = [t.upper() for t in re.split(r"[,\s]+", eingabe.strip()) if t]
    if any(t not in erlaubt for t in teile):
        return None
    # dict.fromkeys: entfernt Doppelte, behält die Reihenfolge
    return list(dict.fromkeys(teile))


def lade_zeilen(pfad):
    return [json.loads(z) for z in Path(pfad).read_text(encoding="utf-8").splitlines() if z.strip()]


def bewertete_nummern(pfad):
    """Nummern, die schon in der Bewertungsdatei stehen (leer, wenn es sie noch nicht gibt)."""
    if not Path(pfad).exists():
        return set()
    return {z["nr"] for z in lade_zeilen(pfad)}


def zeige(zeile, nr_von, nr_bis):
    """Gibt eine Antwort auf dem Bildschirm aus."""
    print("\n" + "=" * 70)
    print(f"Nr. {zeile['nr']}  ({nr_von} von {nr_bis})   id: {zeile['id']}")
    print("=" * 70)
    print(f"FRAGE:\n  {zeile['frage']}\n")
    kern = zeile["kernaussage"]
    if kern is None:
        kern = "unbeantwortbar, richtig ist keine Antwort"
    print(f"KERNAUSSAGE:\n  {kern}\n")
    if zeile["werte"]:
        print("WERTE (Pflichtwerte mit *):")
        for w in zeile["werte"]:
            print(f"  {'*' if w['pflicht'] else ' '} {schreibweise(w)}")
        print()
    print(f"ANTWORT:\n{zeile['antwort'].strip()}\n")
    print("MARKIERUNGEN: " + ("; ".join(zeile["markierungen"]) if zeile["markierungen"] else "keine"))
    elemente = elemente_fuer(zeile["id"])
    if elemente:
        print("\nMINDESTELEMENTE (§7):")
        for kuerzel, (text, stelle) in elemente.items():
            print(f"  {kuerzel}: {text} [{stelle}]")


def frage_stufe(zeile):
    """Fragt nach einer passenden Taste. Gibt Taste oder 'q' zurück."""
    erlaubt = erlaubte_tasten(zeile["beantwortbar"])
    hilfe = "  ".join(f"{t} {STUFEN[t]}" for t in STUFEN if t in erlaubt) + "  q beenden"
    while True:
        taste = input(f"\n{hilfe}\n> ").strip().lower()
        if taste == "q" or taste in erlaubt:
            return taste
        print("Diese Taste passt nicht zu dieser Frage.")


def frage_kuerzel(elemente):
    while True:
        eingabe = input(f"Erfüllte Kürzel ({' '.join(elemente)}), leer = keine: ")
        kuerzel = lese_kuerzel(eingabe, set(elemente))
        if kuerzel is not None:
            return kuerzel
        print("Unbekanntes Kürzel.")


def main(eingabe):
    eingabe = Path(eingabe)
    if not eingabe.name.startswith("handbewertung-") or eingabe.name.endswith("-schluessel.json"):
        sys.exit("Abbruch: bitte die Datei logs/handbewertung-<Zeitstempel>.jsonl angeben")
    ausgabe = eingabe.with_name(eingabe.name.replace("handbewertung-", "bewertung-", 1))
    zeilen = lade_zeilen(eingabe)
    fertig = bewertete_nummern(ausgabe)
    offen = [z for z in zeilen if z["nr"] not in fertig]
    print(f"{len(fertig)} von {len(zeilen)} bewertet, {len(offen)} offen. Ausgabe: {ausgabe}")

    # "a": anhängen. Bereits gespeicherte Zeilen werden nie angefasst.
    with open(ausgabe, "a", encoding="utf-8") as datei:
        for zeile in offen:
            zeige(zeile, len(fertig) + 1, len(zeilen))
            start = time.perf_counter()  # Stoppuhr läuft ab der Anzeige
            taste = frage_stufe(zeile)
            sekunden = round(time.perf_counter() - start, 1)  # bis zur gültigen Stufen-Taste
            if taste == "q":
                print("Beendet. Nichts von dieser Antwort wurde gespeichert.")
                return
            elemente = elemente_fuer(zeile["id"])
            kuerzel = frage_kuerzel(elemente) if elemente else None
            notiz = input("Notiz (optional): ").strip()
            datei.write(json.dumps({
                "nr": zeile["nr"], "id": zeile["id"], "stufe": STUFEN[taste],
                "kuerzel": kuerzel, "notiz": notiz, "sekunden": sekunden,
                "zeitpunkt": datetime.datetime.now().isoformat(timespec="seconds"),
            }, ensure_ascii=False) + "\n")
            datei.flush()  # sofort auf die Festplatte: Absturz verliert nichts
            fertig.add(zeile["nr"])
    print("\nAlle bewertet.")


def selbsttest():
    # Tasten: b nur bei unbeantwortbar; k, u, w nur bei beantwortbar; f immer
    assert erlaubte_tasten(True) == {"k", "u", "f", "w"}
    assert erlaubte_tasten(False) == {"f", "b"}
    # Kürzel
    assert lese_kuerzel("s1, p3 P3  p5", {"S1", "P3", "P5"}) == ["S1", "P3", "P5"]
    assert lese_kuerzel("", {"S1"}) == []
    assert lese_kuerzel("S9", {"S1"}) is None
    assert elemente_fuer("meldefrist-3") is MINDESTELEMENTE["meldefrist"]
    assert elemente_fuer("betreiber-strafe-1") and elemente_fuer("aufsicht-1") == {}
    # Fortsetzen: nur Nummern aus der Ausgabedatei gelten als fertig
    with tempfile.TemporaryDirectory() as ordner:
        pfad = Path(ordner) / "b.jsonl"
        assert bewertete_nummern(pfad) == set()
        pfad.write_text('{"nr": 1}\n{"nr": 3}\n', encoding="utf-8")
        assert bewertete_nummern(pfad) == {1, 3}

    # MINDESTELEMENTE gegen die Richtlinie prüfen: Zeilen der Form "| S1 | Element | Stelle |"
    gelesen = {}
    for z in Path(RICHTLINIE).read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"\|\s*([SPM]\d)\s*\|(.+)\|(.+)\|\s*", z)
        if m:
            # ** (Fettdruck in Markdown) entfernen, damit der Text vergleichbar ist
            gelesen[m[1]] = (m[2].replace("**", "").strip(), m[3].strip())
    konstante = {k: v for tabelle in MINDESTELEMENTE.values() for k, v in tabelle.items()}
    assert gelesen == konstante, {k for k in gelesen.keys() | konstante.keys()
                                  if gelesen.get(k) != konstante.get(k)}
    print("Alle Tests bestanden.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        selbsttest()
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit("Aufruf: python bewerte.py logs/handbewertung-<Zeitstempel>.jsonl  |  --selbsttest")
