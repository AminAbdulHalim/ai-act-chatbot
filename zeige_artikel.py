"""Gibt den Text einer Einheit aus, z. B.: python zeige_artikel.py "Artikel 113"."""
import sys

from ai_act_laden import bereinige, lade_text, zerlege_in_einheiten

if __name__ == "__main__":
    if len(sys.argv) < 2:  # sys.argv[0] ist der Skriptname, [1] der erste Parameter
        raise SystemExit('Aufruf: python zeige_artikel.py "Artikel 113"')
    name = sys.argv[1]

    # Pipeline wie in ai_act_index.py
    roh = lade_text("daten/CELEX_02024R1689-20260727_DE_TXT.pdf")
    zeilen = bereinige(roh).split("\n")
    einheiten = zerlege_in_einheiten(zeilen)

    # Die Einheit mit genau diesem Namen suchen (next liefert None, wenn es keine gibt)
    einheit = next((e for e in einheiten if e["quelle"] == name), None)
    if einheit is None:
        raise SystemExit(f"Keine Einheit mit dem Namen '{name}' gefunden.")

    print(f"{einheit['quelle']}: {einheit['titel']}\n")
    print(einheit["text"])
