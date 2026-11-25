import time

import chromadb
from sentence_transformers import SentenceTransformer

from ai_act_chunks import zerlege_einheiten
from ai_act_laden import bereinige, lade_text, zerlege_in_einheiten

MODELL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DB_PFAD = "chroma_db"


def baue_index(chunks, collection):
    """Bettet alle Chunks ein und speichert sie dauerhaft in der Collection `collection`."""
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

    start = time.time()
    vektoren = modell.encode(texte, batch_size=32, show_progress_bar=True).tolist()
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


# True nur, wenn der Index neu gebaut werden soll (dauert ca. 7 Minuten)
INDEX_NEU_BAUEN = False  # nach dem Bau von ai_act_250_50 wieder auf False setzen!

if __name__ == "__main__":
    if INDEX_NEU_BAUEN:
        roh = lade_text("daten/CELEX_02024R1689-20260727_DE_TXT.pdf")
        zeilen = bereinige(roh).split("\n")
        einheiten = zerlege_in_einheiten(zeilen)
        # Kleinere Chunks: 250 Zeichen, 50 Überlappung -> eigene Collection
        chunks = zerlege_einheiten(einheiten, 250, 50)
        baue_index(chunks, "ai_act_250_50")
