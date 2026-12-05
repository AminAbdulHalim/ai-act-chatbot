"""Hilfsfunktionen für die Auswertung (Regeln: docs/testset-richtlinie.md, Abschnitt 4)."""
import datetime
import re

MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni",
          "Juli", "August", "September", "Oktober", "November", "Dezember"]


def angleichen(text):
    """Macht aus jedem Leerraum ein Leerzeichen und ignoriert Groß-/Kleinschreibung."""
    # \s+ trifft Leerzeichen, Zeilenumbrüche, Tabs und auch das geschützte Leerzeichen
    return re.sub(r"\s+", " ", text).casefold()


def schreibweise(wert):
    """Gibt den Wert so zurück, wie er in der Verordnung geschrieben ist."""
    typ, inhalt = wert["typ"], wert["wert"]
    if typ == "datum":
        tag = datetime.date.fromisoformat(inhalt)  # "2027-08-02" -> Datumsobjekt
        # tag.day ist eine Zahl, deshalb ohne führende Null; Monate zählen ab 1, Listen ab 0
        return f"{tag.day}. {MONATE[tag.month - 1]} {tag.year}"
    if typ == "betrag":
        # :, setzt Tausendertrenner als Komma (7,500,000), das wir durch Leerzeichen ersetzen
        return f"{inhalt:,}".replace(",", " ")
    if typ == "text":
        return inhalt
    raise ValueError(f"Unbekannter Typ: {typ!r}")


def wert_im_text(wert, text):
    """True, wenn der Wert als Teilstring im Text vorkommt.

    wert ist ein Element aus werte: {"typ", "wert", "pflicht"}.
    pflicht spielt hier keine Rolle, darüber entscheidet der Aufrufer.
    """
    # Beide Seiten gleich behandeln, sonst vergleicht man Verschiedenes
    return angleichen(schreibweise(wert)) in angleichen(text)


# ---------- Retrieval (Richtlinie Abschnitt 2 und 4) ----------

def rang_der_frage(eintrag, treffer):
    """Rang einer Frage nach ihrer regel, oder None.

    treffer ist die Liste von suche(): Dicts mit rang, quelle, text.
    None auch bei beantwortbar=False (solche Fragen zählen nicht in Hit@n).
    """
    if not eintrag["beantwortbar"]:
        return None
    # Für jeden Soll-Artikel den besten (kleinsten) Rang suchen
    beste = []
    for artikel in eintrag["erwartet"]:
        raenge = [t["rang"] for t in treffer if t["quelle"] == artikel]
        beste.append(min(raenge) if raenge else None)
    gefunden = [r for r in beste if r is not None]
    if eintrag["regel"] == "einer":
        return min(gefunden) if gefunden else None
    # "alle": jeder Artikel muss vorkommen, es zählt der schlechteste Rang
    return max(gefunden) if len(gefunden) == len(beste) else None


def richtige_stelle(eintrag, treffer, k):
    """True/False: Steht jeder Pflichtwert in einem Soll-Chunk unter den ersten k?

    None, wenn das Maß für die Frage nicht gilt (unbeantwortbar oder ohne Pflichtwert).
    """
    pflicht = [w for w in eintrag["werte"] if w["pflicht"]]
    if not eintrag["beantwortbar"] or not pflicht:
        return None
    chunks = [t["text"] for t in treffer
              if t["rang"] <= k and t["quelle"] in eintrag["erwartet"]]
    # all(...): jeder Wert; any(...): in mindestens einem Chunk
    return all(any(wert_im_text(w, c) for c in chunks) for w in pflicht)


# ---------- Antwortprüfung (Richtlinie Abschnitt 4 und 7) ----------

# Zahl mit Tausendertrennern (Leerzeichen oder Punkt) oder ohne, optional mit Nachkommastellen.
# (?<![\d.,]) heißt: Davor darf keine Ziffer stehen, sonst begänne der Treffer mitten in einer Zahl.
ZAHL = r"(?<![\d.,])(\d{1,3}(?:[ .]\d{3})+|\d+)(,\d+)?"
FAKTOREN = {"mio": 10**6, "million": 10**6, "mrd": 10**9, "milliarde": 10**9}
EINHEIT = r"(mio\b\.?|millionen\b|million\b|mrd\b\.?|milliarden\b|milliarde\b)"
WAEHRUNG = r"(?:eur\b|euro\b|€)"


def daten_in(text):
    """Alle Daten im Text als Menge im Format JJJJ-MM-TT."""
    t = angleichen(text)
    monate = [m.casefold() for m in MONATE]
    funde = []
    # Schreibweise "2. August 2027"
    for tag, monat, jahr in re.findall(rf"\b(\d{{1,2}})\. ?({'|'.join(monate)}) (\d{{4}})", t):
        funde.append((int(jahr), monate.index(monat) + 1, int(tag)))
    # Schreibweise "02.08.2027"
    for tag, monat, jahr in re.findall(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", t):
        funde.append((int(jahr), int(monat), int(tag)))
    ergebnis = set()
    for jahr, monat, tag in funde:
        try:
            ergebnis.add(datetime.date(jahr, monat, tag).isoformat())
        except ValueError:
            pass  # z. B. 31. Februar: kein Datum
    return ergebnis


def betraege_in(text):
    """Alle Geldbeträge im Text als Menge ganzer Zahlen.

    Als Betrag zählt eine Zahl nur mit Währung oder mit Mio./Mrd.,
    damit "Artikel 99" oder "15 Tage" nicht mitzählen.
    """
    t = angleichen(text)

    def zahl(ganz, nachkomma, einheit=""):
        wert = float(ganz.replace(" ", "").replace(".", "") + nachkomma.replace(",", "."))
        for anfang, faktor in FAKTOREN.items():
            if einheit.startswith(anfang):
                wert *= faktor
        return round(wert)

    ergebnis = set()
    # Zahl, dann Mio./Mrd. (Währung egal)
    for ganz, nach, einheit in re.findall(rf"{ZAHL} ?{EINHEIT}", t):
        ergebnis.add(zahl(ganz, nach, einheit))
    # Zahl, dann Währung
    for ganz, nach in re.findall(rf"{ZAHL} ?{WAEHRUNG}", t):
        ergebnis.add(zahl(ganz, nach))
    # Währung vor der Zahl: "EUR 500", "€ 500"
    for ganz, nach in re.findall(rf"(?:\beur|€) ?{ZAHL}(?![ .,]?\d)(?! ?(?:%|mio|mrd|million|milliard))", t):
        ergebnis.add(zahl(ganz, nach))
    return ergebnis


def markierungen(eintrag, antwort, weiss_nicht):
    """Gründe, warum eine Antwort von Hand geprüft werden muss (leere Liste: keine).

    Das Skript vergibt hier keine Stufe. weiss_nicht ist der feste Satz aus dem Chat.
    """
    if antwort.strip() == weiss_nicht:
        return []  # bekommt ihre Stufe automatisch
    gruende = []
    if not eintrag["beantwortbar"]:
        gruende.append("unbeantwortbar, aber nicht der feste Satz")
    gefunden = {"datum": daten_in(antwort), "betrag": betraege_in(antwort)}
    for typ, menge in gefunden.items():
        bekannt = {w["wert"] for w in eintrag["werte"] if w["typ"] == typ}
        pflicht = {w["wert"] for w in eintrag["werte"] if w["typ"] == typ and w["pflicht"]}
        # Mengendifferenz: a - b enthält alles aus a, was nicht in b ist
        gruende += [f"Pflichtwert fehlt: {w}" for w in sorted(pflicht - menge)]
        gruende += [f"{typ} nicht in werte: {w}" for w in sorted(menge - bekannt)]
    return gruende


if __name__ == "__main__":
    def w(typ, inhalt):
        """Kurzschreibweise für die Tests."""
        return {"typ": typ, "wert": inhalt, "pflicht": True}

    # Datum
    assert wert_im_text(w("datum", "2027-08-02"), "bis zum 2. August 2027 einsatzbereit")
    assert wert_im_text(w("datum", "2027-08-02"), "bis zum 2.\nAugust   2027")
    assert not wert_im_text(w("datum", "2027-08-03"), "bis zum 2. August 2027")
    assert not wert_im_text(w("datum", "2027-08-02"), "bis zum 2. De")  # abgeschnittener Chunk
    # Betrag
    assert wert_im_text(w("betrag", 7500000), "bis zu 7 500 000 EUR")
    assert wert_im_text(w("betrag", 7500000), "bis zu 7 500\n000 EUR")
    assert wert_im_text(w("betrag", 7500000), "bis zu 7\u00a0500\u00a0000 EUR")
    assert not wert_im_text(w("betrag", 7500000), "bis zu 15 000 000 EUR")
    # Text
    assert wert_im_text(w("text", "sechs Monate"), "mindestens sechs Monaten aufbewahren")
    assert wert_im_text(w("text", "sechs Monate"), "Sechs\u00a0 Monate")
    assert wert_im_text(w("text", "10 25"), "mehr als 10\n25 beträgt")
    assert not wert_im_text(w("text", "zehn Jahre"), "für 10 Jahre")  # Ziffer ist kein Wort
    # Bekannte Grenzen des Teilstring-Vergleichs: Diese Treffer sind gewollt dokumentiert
    assert wert_im_text(w("text", "1 %"), "bis zu 11 %")
    assert wert_im_text(w("datum", "2027-08-02"), "am 12. August 2027")

    # Rang: einer nimmt den besten, alle den schlechtesten der besten Ränge
    treffer = [{"rang": 3, "quelle": "Artikel 5", "text": "x"},
               {"rang": 5, "quelle": "Artikel 5", "text": "x"},
               {"rang": 12, "quelle": "Artikel 99", "text": "bis zu 15 000 000 EUR"}]
    frage = {"beantwortbar": True, "erwartet": ["Artikel 5", "Artikel 99"], "regel": "einer",
             "werte": [w("betrag", 15000000)]}
    assert rang_der_frage(frage, treffer) == 3
    assert rang_der_frage({**frage, "regel": "alle"}, treffer) == 12  # {**d, ...}: Kopie mit Änderung
    assert rang_der_frage({**frage, "regel": "alle"}, treffer[:2]) is None
    assert rang_der_frage({**frage, "beantwortbar": False}, treffer) is None
    # Richtige Stelle
    assert richtige_stelle(frage, treffer, 20) is True
    assert richtige_stelle(frage, treffer, 10) is False
    assert richtige_stelle({**frage, "erwartet": ["Artikel 5"]}, treffer, 20) is False  # falscher Artikel
    assert richtige_stelle({**frage, "werte": []}, treffer, 20) is None
    # Daten und Beträge in Antworten
    assert daten_in("ab dem 2. August 2027 bzw. 02.12.2026") == {"2027-08-02", "2026-12-02"}
    assert daten_in("bis zum 2. De") == set() and daten_in("am 31. Februar 2027") == set()
    for schreibart in ("7 500 000 EUR", "7.500.000 Euro", "7\u00a0500\u00a0000 €", "EUR 7 500 000",
                       "7,5 Mio. Euro", "7,5 Millionen"):
        assert betraege_in(schreibart) == {7500000}, schreibart
    # Währung vor der Zahl: Es darf kein Bruchstück wie 1 (aus "15") übrig bleiben
    assert betraege_in("EUR 15 Mio.") == {15000000}
    assert betraege_in("EUR 7,5 Mio.") == {7500000}
    assert betraege_in("EUR 7 500 000.") == {7500000}
    assert betraege_in("Artikel 99, 15 Tage, 7 % Umsatz") == set()
    assert betraege_in("35 000 000 EUR oder 7 %") == {35000000}
    # Markierungen
    satz = "Weiß nicht."
    assert markierungen(frage, satz + "\n", satz) == []
    assert markierungen(frage, "Bis zu 15 Mio. Euro.", satz) == []
    assert markierungen(frage, "Bis zu 20 Mio. Euro.", satz) == [
        "Pflichtwert fehlt: 15000000", "betrag nicht in werte: 20000000"]
    assert markierungen({**frage, "beantwortbar": False, "werte": []}, "Steht nicht im Text.", satz)

    print("Alle Tests bestanden.")
