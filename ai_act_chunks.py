
from ai_act_laden import lade_text, bereinige, zerlege_in_einheiten

GROESSE = 400
UEBERLAPPUNG = 80


def zerlege(text, groesse, ueberlappung):
    """Schneidet text in Stücke der Länge groesse, die sich um ueberlappung Zeichen überlappen.

    Gibt eine Liste von Strings zurück.
    """
    # Prüfungen vor der Schleife
    if groesse <= 0:
        raise ValueError(f"groesse ({groesse}) muss größer als 0 sein.")
    if ueberlappung < 0:
        # Negativ hieße: Der Schritt wäre größer als die Chunk-Länge, es gingen Zeichen verloren
        raise ValueError(f"ueberlappung ({ueberlappung}) darf nicht negativ sein.")
    # Ohne Fortschritt würde die Schleife endlos laufen
    if ueberlappung >= groesse:
        raise ValueError(
            f"ueberlappung ({ueberlappung}) muss kleiner sein als groesse ({groesse}), "
            "sonst kommt die Schleife nie voran."
        )

    schritt = groesse - ueberlappung  # so weit rückt der Anfang pro Chunk vor
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + groesse])  # Slicing über das Ende hinaus ist erlaubt
        # Reicht dieser Chunk bis zum Textende, ist er der letzte (sonst entstünden
        # überflüssige Reststücke, die komplett im vorigen Chunk enthalten sind)
        if start + groesse >= len(text):
            break
        start += schritt
    return chunks


def zerlege_einheiten(einheiten, groesse, ueberlappung):
    """Zerlegt jede Einheit in Chunks und behält die Herkunft.

    Gibt eine Liste von Dicts zurück mit: quelle, titel, kapitel, abschnitt, chunk_nr, text.
    """
    ergebnis = []
    for einheit in einheiten:
        stuecke = zerlege(einheit["text"], groesse, ueberlappung)
        # chunk_nr zählt pro Einheit, beginnend bei 0
        for nr, stueck in enumerate(stuecke):
            ergebnis.append({
                "quelle": einheit["quelle"],
                "titel": einheit["titel"],
                "kapitel": einheit["kapitel"],
                "abschnitt": einheit["abschnitt"],
                "chunk_nr": nr,
                "text": stueck,
            })
    return ergebnis


def pruefe_ai_act():
    """Lädt den AI Act, zerlegt ihn in Chunks und gibt fünf Kontrollwerte aus."""
    roh = lade_text("daten/CELEX_02024R1689-20260727_DE_TXT.pdf")
    zeilen = bereinige(roh).split("\n")
    einheiten = zerlege_in_einheiten(zeilen)
    chunks = zerlege_einheiten(einheiten, GROESSE, UEBERLAPPUNG)

    # 1. Anzahl Chunks insgesamt
    print("Chunks insgesamt:", len(chunks))
    # 2. Anzahl Chunks von Artikel 75
    print("Chunks Artikel 75:", sum(1 for c in chunks if c["quelle"] == "Artikel 75"))
    # 3. Längster Chunk
    print("Längster Chunk:", max(len(c["text"]) for c in chunks))
    # 4. Ist quelle eindeutig? set() behält jeden Wert nur einmal
    quellen = {e["quelle"] for e in einheiten}
    print("Verschiedene quelle / Einheiten:", len(quellen), "/", len(einheiten))

    # 5. Zählprobe: Chunk-Texte pro quelle sammeln (Reihenfolge bleibt erhalten)
    gruppen = {}
    for c in chunks:
        gruppen.setdefault(c["quelle"], []).append(c["text"])
    ohne_text = 0  # Einheiten ohne Text haben keine Chunks, sie zählen nicht als Fehler
    stimmt = 0
    for e in einheiten:
        if not e["text"]:
            ohne_text += 1
            continue
        teile = gruppen.get(e["quelle"], [])
        rekonstruiert = teile[0] + "".join(t[UEBERLAPPUNG:] for t in teile[1:])
        if rekonstruiert == e["text"]:
            stimmt += 1
    print("Einheiten ohne Text:", ohne_text)
    print("Zählprobe:", stimmt, "von", len(einheiten) - ohne_text, "Einheiten mit Text stimmen")


if __name__ == "__main__":
    # 250 Blöcke à 4 Ziffern = 1000 Zeichen: "0000000100020003..."
    # Jede Position ist eindeutig, Verschiebungen fallen sofort auf.
    test = "".join(f"{i:04d}" for i in range(250))
    chunks = zerlege(test, 400, 80)
    print("Anzahl Chunks:", len(chunks))
    print("Längen:", [len(c) for c in chunks])
    for c in chunks:
        print("Anfang:", c[:8], "| Ende:", c[-8:])

    # Prüfung 1: Zählprobe - Text aus den Chunks wieder zusammensetzen
    ueberlappung = 80
    rekonstruiert = chunks[0]  # ersten Chunk komplett nehmen
    for chunk in chunks[1:]:
        rekonstruiert += chunk[ueberlappung:]  # vom Rest nur, was nach dem Überlapp kommt
    print("Zählprobe:", rekonstruiert == test)

    # Prüfung 2: Negativtest - Überlapp >= Größe muss einen ValueError auslösen
    try:
        zerlege(test, 400, 400)
    except ValueError as fehler:
        print("ValueError:", fehler)

    # Prüfung 3: Randfälle
    # Erwartung: "kurz" ist kürzer als eine Chunk-Größe -> ein einziger Chunk: ['kurz']
    print("kurz:", zerlege("kurz", 400, 80))
    # Erwartung: leerer Text -> die Schleife läuft nie -> leere Liste: []
    print("leer:", zerlege("", 400, 80))

    # Teil A: negative Überlappung und Größe 0 müssen ebenfalls einen ValueError auslösen
    for g, u in ((400, -50), (0, 0)):
        try:
            zerlege("abc", g, u)
        except ValueError as fehler:
            print(f"ValueError ({g}, {u}):", fehler)

    # Teil B: zwei Einheiten, die erste lang genug für mehrere Chunks, die zweite kurz
    einheiten = [
        {"quelle": "Artikel 1", "titel": "Titel A", "kapitel": "KAPITEL I", "abschnitt": "", "text": test},
        {"quelle": "ANHANG I", "titel": "Titel B", "kapitel": "", "abschnitt": "", "text": "kurz"},
    ]
    for e in zerlege_einheiten(einheiten, 400, 80):
        print(e["quelle"], e["chunk_nr"], len(e["text"]), repr(e["kapitel"]))

    # Gesamtprüfung mit dem echten AI Act
    pruefe_ai_act()
