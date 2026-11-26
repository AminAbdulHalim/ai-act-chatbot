from sentence_transformers import SentenceTransformer

from ai_act_chunks import GROESSE, UEBERLAPPUNG, zerlege_einheiten
from ai_act_index import MODELL
from ai_act_laden import bereinige, lade_text, zerlege_in_einheiten


def zaehle_tokens(modell, texte):
    """Gibt für jeden Text die Anzahl Tokens zurück (Liste von Zahlen)."""
    # Der Tokenizer liefert eine Liste von Listen (je Text eine Liste von Token-IDs).
    # Die Länge der inneren Liste ist die Tokenzahl. Die Warnung bei Texten über
    # der Grenze ist hier erwartet: Sie ist der Beweis, nicht der Fehler.
    ids = modell.tokenizer(texte)["input_ids"]
    return [len(i) for i in ids]


def zeige_statistik(name, zahlen, grenze):
    """Gibt Durchschnitt, Maximum und Anzahl der Chunks über der Grenze aus."""
    ueber = sum(1 for z in zahlen if z > grenze)
    print(f"{name}")
    print(f"  Durchschnitt: {sum(zahlen) / len(zahlen):.1f} Tokens")
    print(f"  Maximum:      {max(zahlen)} Tokens")
    print(f"  Über {grenze}:     {ueber} von {len(zahlen)} ({ueber / len(zahlen):.1%})")


if __name__ == "__main__":
    modell = SentenceTransformer(MODELL)
    grenze = modell.max_seq_length  # nicht hart codiert (128)

    # Chunks genau wie in ai_act_index.py erzeugen
    roh = lade_text("daten/CELEX_02024R1689-20260727_DE_TXT.pdf")
    zeilen = bereinige(roh).split("\n")
    einheiten = zerlege_in_einheiten(zeilen)
    chunks = zerlege_einheiten(einheiten, GROESSE, UEBERLAPPUNG)
    print(f"{len(chunks)} Chunks, Grenze des Modells: {grenze} Tokens\n")

    # Variante 1: nur der Chunk-Text. Variante 2: "Quelle: Titel" + Zeilenumbruch + Text
    nur_text = [c["text"] for c in chunks]
    mit_titel = [f"{c['quelle']}: {c['titel']}\n{c['text']}" for c in chunks]

    zahlen_text = zaehle_tokens(modell, nur_text)
    zahlen_titel = zaehle_tokens(modell, mit_titel)

    print()
    zeige_statistik("Nur Text", zahlen_text, grenze)
    zeige_statistik("Mit Überschrift", zahlen_titel, grenze)

    # Die drei längsten Chunks der Variante mit Überschrift (ohne Text).
    # Zahl steht im Tupel vorn, damit sorted() danach sortiert.
    # Chunks sind Dicts und nicht vergleichbar; bei gleicher Zahl entscheidet
    # daher der Index i, bevor Python je die Dicts vergleichen müsste.
    rangliste = sorted(zip(zahlen_titel, range(len(chunks)), chunks), key=lambda t: (t[0], t[1]), reverse=True)
    print("\nDie 3 längsten Chunks (mit Überschrift):")
    for tokens, _, c in rangliste[:3]:
        print(f"  {c['quelle']}, chunk_nr {c['chunk_nr']}: {tokens} Tokens")
