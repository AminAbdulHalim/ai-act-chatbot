import pymupdf

# Beginn der Seitenkopfzeilen; bei neuer Dokumentennummer nur hier ändern
SEITENKOPF = "02024R1689 — DE"


def lade_text(pfad):
    """Liest eine PDF und gibt den Text aller Seiten als ein String zurück.

    Die Seiten sind durch \\n getrennt.
    """
    dokument = pymupdf.open(pfad)  # PDF öffnen
    # Für jede Seite den Text holen; das Ergebnis ist eine Liste von Strings
    seitentexte = [seite.get_text() for seite in dokument]
    dokument.close()  # Datei wieder freigeben
    return "\n".join(seitentexte)  # alle Seiten mit \n verbinden


def bereinige(text):
    """Bereinigt den Text, der aus der PDF extrahiert wurde.

    Gibt einen String zurück, dessen Zeilen durch \\n getrennt sind.
    """
    # 1. Text in einzelne Zeilen zerlegen und an den Rändern von Leerzeichen befreien
    zeilen = [z.strip() for z in text.split("\n")]
    # 2. Leerzeilen, Seitenkopfzeilen und Markerzeilen (▼ / ►) herausfiltern
    zeilen = [
        z for z in zeilen
        if z and not z.startswith((SEITENKOPF, "▼", "►"))
    ]
    # 3. Zeilen wieder zu einem String verbinden
    text = "\n".join(zeilen)
    # 4. Wörter wieder zusammensetzen, die am Zeilenende getrennt wurden
    return text.replace("\xad\n", "")

def finde_grenzen(zeilen):
    """Findet die Zeilen, mit denen etwas Neues beginnt.

    Das sind Artikel N, ANHANG ..., KAPITEL ... und ABSCHNITT ....
    Gibt eine Liste von Tupeln (index, zeile) zurück, in Textreihenfolge.
    """
    grenzen = []  # hier sammeln wir die Treffer
    for nr, zeile in enumerate(zeilen):  # enumerate liefert Nummer und Zeile
        ist_artikel = zeile.startswith("Artikel ") and zeile[8:].isdigit()
        ist_anderes = zeile.startswith(("ANHANG ", "KAPITEL ", "ABSCHNITT "))
        if ist_artikel or ist_anderes:
            grenzen.append((nr, zeile))  # Tupel aus Nummer und Zeilentext
    return grenzen

def zerlege_in_einheiten(zeilen):
    """Zerlegt den Text in Einheiten (je Artikel und je Anhang).
    Gibt eine Liste von Dictionaries mit den Schlüsseln quelle, titel,
    kapitel, abschnitt und text zurück.
    """
    grenzen = finde_grenzen(zeilen)
    einheiten = []
    kapitel = ""    # zuletzt gemerktes Kapitel
    abschnitt = ""  # zuletzt gemerkter Abschnitt
    for i, (start, bezeichnung) in enumerate(grenzen):
        # Ende des Inhalts: Anfang der nächsten Grenze, sonst Ende der Liste
        if i + 1 < len(grenzen):
            ende = grenzen[i + 1][0]
        else:
            ende = len(zeilen)
        inhalt = zeilen[start + 1:ende]  # Zeilen nach der Grenze bis vor die nächste
        erste = inhalt[0] if inhalt else ""  # erste Inhaltszeile (Titel), falls vorhanden

        if bezeichnung.startswith("KAPITEL "):
            kapitel = bezeichnung + " " + erste
            abschnitt = ""  # neues Kapitel beginnt ohne Abschnitt
        elif bezeichnung.startswith("ABSCHNITT "):
            abschnitt = bezeichnung + " " + erste
        else:  # Artikel N oder ANHANG ...
            if bezeichnung.startswith("ANHANG "):
                kapitel = ""  # Anhänge gehören zu keinem Kapitel
                abschnitt = ""
            einheiten.append({
                "quelle": bezeichnung,
                "titel": erste,
                "kapitel": kapitel,
                "abschnitt": abschnitt,
                "text": "\n".join(inhalt[1:]),  # alles nach dem Titel
            })
    return einheiten

if __name__ == "__main__":
    roh = lade_text("daten/CELEX_02024R1689-20260727_DE_TXT.pdf")
    zeilen = bereinige(roh).split("\n")
    einheiten = zerlege_in_einheiten(zeilen)
    print("Einheiten:", len(einheiten))
    print("Längste:", sorted([(len(e["text"]), e["quelle"]) for e in einheiten], reverse=True)[:3])
    art14 = [e for e in einheiten if e["quelle"] == "Artikel 14"][0]
    print(art14["kapitel"], "|", art14["abschnitt"])
    anhang3 = [e for e in einheiten if e["quelle"] == "ANHANG III"][0]
    print(repr(anhang3["kapitel"]), "|", anhang3["titel"])