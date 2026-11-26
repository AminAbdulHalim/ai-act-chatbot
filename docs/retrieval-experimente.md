# Retrieval-Experimente

Vergleich dreier Varianten auf denselben 10 Testfragen (Modell: `paraphrase-multilingual-MiniLM-L12-v2`, Abstand: Kosinus, Top 50). Die dritte Variante (`ai_act_titel`) hat dieselben Chunks wie `ai_act`, bettet aber `Quelle: Titel` + Zeilenumbruch vor dem Chunk-Text ein.

| Collection      | Chunk-Größe | Überlappung | Anzahl Chunks | Bauzeit | Hit@1 | Hit@5 | Hit@10 | Hit@20 | Hit@25 |
|-----------------|-------------|-------------|---------------|---------|-------|-------|--------|--------|--------|
| `ai_act`        | 400         | 80          | 1330          | 448 s   | 1/10  | 4/10  | 4/10   | 7/10   | 9/10   |
| `ai_act_250_50` | 250         | 50          | 2114          | 200 s   | 1/10  | 3/10  | 6/10   | 8/10   | 9/10   |
| `ai_act_titel`  | 400         | 80          | 1330          | 226 s   | 1/10  | 2/10  | 3/10   | 5/10   | 6/10   |

Die Bauzeiten schwanken von Lauf zu Lauf und sind nur grobe Richtwerte.

## Einordnung

Ich habe verglichen, ob kleinere Chunks (250 statt 400 Zeichen) den passenden Artikel weiter vorne finden. Das Ergebnis ist gemischt: Bei Hit@1 gibt es keinen Unterschied, bei Hit@5 liegt die große Variante vorn (4 gegen 3), bei Hit@10 die kleine (6 gegen 4). Ein klarer Sieger ergibt sich daraus nicht.

Bei nur 10 Fragen entspricht eine einzige Frage schon 10 Prozentpunkten. Die Unterschiede von 1 bis 2 Fragen können daher reiner Zufall sein, und Artikel 14 wird in beiden Varianten gar nicht gefunden. Gezeigt ist damit nur, dass diese beiden Chunk-Größen Artikel 14 nicht finden. Ob die Ursache bei der Chunk-Größe allgemein, bei der Frage, der Quellenbezeichnung oder beim Modell liegt, ist offen.

## Überschrift vor dem Chunk (`ai_act_titel`)

Die Überschrift hat nicht geholfen, sondern in diesem Test geschadet: Hit@10 sinkt von 4 auf 3, Hit@25 von 9 auf 6. Bei Artikel 99 wird der Artikel in den Top 50 gar nicht mehr gefunden, bei Artikel 53 erst auf Rang 49. Nur Artikel 10 verbessert sich deutlich (Rang 19 auf 6). Mögliche Ursache: Die Überschrift ist bei jedem Chunk eines Artikels gleich und verändert den Vektor stark, sodass Chunks nach ihrem Titel statt nach ihrem Inhalt ähnlich wirken. Das ist nur eine Vermutung und nicht geprüft.

Zur Fairness: Mit Überschrift sind 34 von 1330 Chunks (2,6 %) länger als die 128 Tokens des Modells, ihr Ende wird beim Einbetten abgeschnitten. Ohne Überschrift sind es 6 (0,5 %). Das erklärt den Rückgang vermutlich nicht allein, ganz ausschließen lässt es sich aber nicht. Bei 10 Fragen gilt außerdem weiter: 1 Frage = 10 Prozentpunkte.

Für den Chatbot folgt daraus: Auf den ersten Plätzen ist keine Variante verlässlich (Hit@5 höchstens 4/10). Erst bei 25 Treffern liegt der richtige Artikel bei `ai_act` und `ai_act_250_50` in 9 von 10 Fällen dabei. Wir sollten Claude deshalb deutlich mehr Treffer übergeben (z. B. 20 bis 25 statt 5) und die Überschrift vorerst weglassen. Artikel 14 bleibt in allen drei Varianten unauffindbar und ist ein eigenes Problem.
