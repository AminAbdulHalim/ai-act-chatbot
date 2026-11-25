# Retrieval-Experimente

Vergleich zweier Chunk-Größen auf denselben 10 Testfragen (Modell: `paraphrase-multilingual-MiniLM-L12-v2`, Abstand: Kosinus, Top 50).

| Collection      | Chunk-Größe | Überlappung | Anzahl Chunks | Bauzeit        | Hit@1 | Hit@5 | Hit@10 |
|-----------------|-------------|-------------|---------------|----------------|-------|-------|--------|
| `ai_act`        | 400         | 80          | 1330          | ca. 7 Min.     | 1/10  | 4/10  | 4/10   |
| `ai_act_250_50` | 250         | 50          | 2114          | nicht notiert  | 1/10  | 3/10  | 6/10   |

## Einordnung

Ich habe verglichen, ob kleinere Chunks (250 statt 400 Zeichen) den passenden Artikel weiter vorne finden. Das Ergebnis ist gemischt: Bei Hit@1 gibt es keinen Unterschied, bei Hit@5 liegt die große Variante vorn (4 gegen 3), bei Hit@10 die kleine (6 gegen 4). Ein klarer Sieger ergibt sich daraus nicht.

Bei nur 10 Fragen entspricht eine einzige Frage schon 10 Prozentpunkten. Die Unterschiede von 1 bis 2 Fragen können daher reiner Zufall sein, und Artikel 14 wird in beiden Varianten gar nicht gefunden, das Problem liegt also nicht an der Chunk-Größe.
