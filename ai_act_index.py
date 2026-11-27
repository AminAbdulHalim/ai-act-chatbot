import argparse
import time

import chromadb
from sentence_transformers import SentenceTransformer

from ai_act_chunks import GROESSE, UEBERLAPPUNG, zerlege_einheiten
from ai_act_laden import bereinige, lade_text, zerlege_in_einheiten

MODELL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DB_PFAD = "chroma_db"


def baue_index(chunks, collection, mit_titel=False):
    """Bettet alle Chunks ein und speichert sie dauerhaft in der Collection `collection`.

    Bei mit_titel=True wird für das Einbetten "quelle: titel" + Zeilenumbruch vor
    jeden Chunk gesetzt. Gespeichert (documents=) wird weiterhin der reine Chunk-Text.
    """
    modell = SentenceTransformer(MODELL)
    client = chromadb.PersistentClient(path=DB_PFAD)  # speichert auf der Festplatte

    # Nur die Collection mit genau diesem Namen löschen; andere bleiben erhalten
    try:
        client.delete_collection(collection)
    except Exception:
        pass  # gab es noch nicht: nichts zu löschen
    sammlung = client.create_collection(
        name=collection,
        configuration={"hnsw": {"space": "cosine"}},
    )

    # Listen für Chroma: je Chunk eine ID, ein Text und ein Metadaten-Dictionary
    ids = [f"{c['quelle']}-{c['chunk_nr']}" for c in chunks]
    texte = [c["text"] for c in chunks]
    metadaten = [
        {
            "quelle": c["quelle"],
            "titel": c["titel"],
            "kapitel": c["kapitel"],
            "abschnitt": c["abschnitt"],
            "chunk_nr": c["chunk_nr"],
        }
        for c in chunks
    ]

    # Texte, die das Modell tatsächlich einbettet (ggf. mit Überschrift davor)
    if mit_titel:
        einbett_texte = [f"{c['quelle']}: {c['titel']}\n{c['text']}" for c in chunks]
    else:
        einbett_texte = texte

    start = time.time()
    vektoren = modell.encode(einbett_texte, batch_size=32, show_progress_bar=True).tolist()
    sammlung.add(ids=ids, documents=texte, metadatas=metadaten, embeddings=vektoren)
    dauer = time.time() - start

    print(f"Collection: {collection}")
    print("Anzahl Einträge:", sammlung.count())
    print(f"Zeit: {dauer:.1f} Sekunden")


def oeffne_index(collection, modell=None):
    """Öffnet die Collection `collection`. Gibt (modell, sammlung) zurück.

    Wird ein bereits geladenes `modell` übergeben, wird es wiederverwendet
    und nicht noch einmal geladen.
    """
    if modell is None:
        modell = SentenceTransformer(MODELL)
    sammlung = chromadb.PersistentClient(path=DB_PFAD).get_collection(collection)
    return modell, sammlung


def suche(modell, sammlung, frage, k):
    """Gibt die k besten Treffer als Liste von Dicts zurück.

    Jedes Dict: rang, abstand, quelle, chunk_nr, text.
    """
    frage_vektor = modell.encode([frage]).tolist()
    ergebnis = sammlung.query(query_embeddings=frage_vektor, n_results=k)

    treffer = []
    # [0] = Treffer für die erste (und einzige) Frage; rang zählt ab 1
    for rang, (text, meta, abstand) in enumerate(
        zip(ergebnis["documents"][0], ergebnis["metadatas"][0], ergebnis["distances"][0]),
        start=1,
    ):
        treffer.append(
            {
                "rang": rang,
                "abstand": abstand,
                "quelle": meta["quelle"],
                "chunk_nr": meta["chunk_nr"],
                "text": text,
            }
        )
    return treffer


if __name__ == "__main__":
    # Parameter aus der Kommandozeile; ohne Angabe gelten die Standardwerte
    parser = argparse.ArgumentParser(
        description="Baut den Index neu (dauert einige Minuten). Eine Collection mit demselben Namen wird ersetzt."
    )
    parser.add_argument("--name", default="ai_act", help="Name der Collection (Standard: ai_act)")
    parser.add_argument("--groesse", type=int, default=GROESSE, help=f"Chunk-Größe in Zeichen (Standard: {GROESSE})")
    parser.add_argument(
        "--ueberlappung", type=int, default=UEBERLAPPUNG, help=f"Überlappung in Zeichen (Standard: {UEBERLAPPUNG})"
    )
    # store_true: Schalter ohne Wert; ist er angegeben, ist args.mit_titel True, sonst False
    parser.add_argument("--mit-titel", action="store_true", help="Überschrift beim Einbetten voranstellen")
    args = parser.parse_args()

    roh = lade_text("daten/CELEX_02024R1689-20260727_DE_TXT.pdf")
    zeilen = bereinige(roh).split("\n")
    einheiten = zerlege_in_einheiten(zeilen)
    chunks = zerlege_einheiten(einheiten, args.groesse, args.ueberlappung)

    print(f"Baue '{args.name}': {len(chunks)} Chunks, Größe {args.groesse}, Überlappung {args.ueberlappung}, mit Titel: {args.mit_titel}")
    baue_index(chunks, args.name, mit_titel=args.mit_titel)
