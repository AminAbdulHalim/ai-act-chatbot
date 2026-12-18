# Grenzen des Chatbots

Fünf Fragen in Alltagssprache an `ai_act_chat.py` (Collection `ai_act`, 20 Treffer als Kontext, Modell `claude-haiku-5-5`). Jede Antwort habe ich mit dem Originaltext verglichen (`python zeige_artikel.py "Artikel 99"` usw.).

| Nr. | Frage | Antwort in einem Satz | Genannte Quellen | Bewertung |
|-----|-------|-----------------------|------------------|-----------|
| 1 | Wie hoch können die Strafen sein, wenn ich verbotene KI einsetze? | Bis zu 35 000 000 EUR oder 7 % des weltweiten Jahresumsatzes, je nachdem, was höher ist. | Artikel 99, Artikel 5 | korrekt, aber unvollständig |
| 2 | Muss bei einer gefährlichen KI immer ein Mensch aufpassen und notfalls eingreifen können? | „Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort.“ | – | „weiß ich nicht“, obwohl die Antwort im Text steht |
| 3 | Darf mich eine Firma oder Behörde nach meinem Verhalten bewerten und mich dann schlechter behandeln? | Die Auszüge beantworten das nicht vollständig; genannt werden nur ANHANG III (Beschäftigung), eine Manipulations-Regel aus Artikel 5 und die Beschwerde nach Artikel 85. | Artikel 85, ANHANG III, Artikel 5 | korrekt, aber unvollständig |
| 4 | Ab wann gelten die Regeln, und gibt es mehr Zeit für KI, die schon auf dem Markt ist? | Ein allgemeiner Geltungsbeginn sei nicht im Kontext; für Übergangsfristen werden Daten aus Artikel 111 genannt, darunter „2. August 2027“ für Artikel 50 Absatz 2. | Artikel 111 | falsch |
| 5 | Wie heißt das deutsche Gesetz, das den AI Act umsetzt, und welche Behörde in Deutschland ist zuständig? | „Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort.“ | – | „weiß ich nicht“, berechtigt (Antwort nicht im Text) |

## Belege zu den Bewertungen

- **Frage 1:** Zahlen und Prozentsätze stimmen mit Artikel 99 Absatz 3 überein. Es fehlt Absatz 6: Für KMU gilt der jeweils niedrigere Betrag. Das ist für ein „ich“ in der Frage relevant.
- **Frage 2:** Artikel 14 („Menschliche Aufsicht“) steht im Text und beantwortet die Frage. In den 20 Treffern kommt Artikel 14 gar nicht vor.
- **Frage 3:** Das Verbot von Social Scoring steht in Artikel 5 Absatz 1 Buchstabe c. Dieser Teil war nicht im Kontext. Von Artikel 5 kam nur ein Stück mit Buchstabe a (Manipulation), auf Rang 15.
- **Frage 4:** Laut Artikel 113 gilt die Verordnung ab dem 2. August 2026; Artikel 113 war nicht unter den Treffern. Laut Artikel 111 Absatz 4 gilt für Artikel 50 Absatz 2 der **2. Dezember 2026**, nicht der 2. August 2027. Das gefundene Textstück endet mitten im Datum („bis zum 2. De“). Claude schrieb trotzdem ein Datum, vermutlich vom davor stehenden „2. August 2027“ (Absatz 3) übernommen.
- **Frage 5:** Der AI Act nennt kein deutsches Durchführungsgesetz und keine konkrete deutsche Behörde. Claude gibt hier ehrlich den festen Satz aus.

## Geltungsbeginn: zwei Fragen, zwei Ergebnisse

Die lange Frage „Ab wann gelten die Regeln, und gibt es mehr Zeit für KI, die schon auf dem Markt ist?“ ist Frage 4. Claude schrieb, ein allgemeiner Geltungsbeginn stehe nicht im Kontext, nannte aber für die Übergangsfrist zu Artikel 50 Absatz 2 ein falsches Datum (2. August 2027 statt 2. Dezember 2026). Auf die kurze Frage „Ab wann gilt der AI Act?“ (nicht Teil der fünf Fragen, Ausgabe in der README unter „Beispiel“) antwortete der Bot: „Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort.“ In beiden Fällen fehlte Artikel 113 unter den Treffern. Zur Abgrenzung: Artikel 113 regelt den allgemeinen Geltungsbeginn, Artikel 111 die Übergangsfristen für Systeme und Modelle, die vor einem Stichtag in Verkehr gebracht wurden. Das falsche Datum in Frage 4 stammt aus Artikel 111, nicht aus Artikel 113.

Für die Nutzung heißt das: Ein „weiß ich nicht“ heißt nicht immer, dass der Verordnungstext dazu nichts sagt. Bei Frage 2 (Artikel 14) und beim Geltungsbeginn (Artikel 113) steht die Antwort im Text, aber der Artikel war nicht unter den Treffern; bei Frage 5 war das „weiß ich nicht“ dagegen berechtigt. Ein genanntes Datum sollte man im Originaltext nachprüfen. Nicht ableiten lässt sich, dass kurze Fragen sicherer sind als lange oder wie oft solche Fehler vorkommen: Die beiden Fragen sind inhaltlich nicht gleich, und es ist eine Stichprobe, keine Quote.

## Formulierung der Frage

Die Evaluation hat 10 Gruppen, die dieselbe Frage in drei Formulierungen stellen (`-1`, `-2`, `-3`); ohne `geltung`, das in allen drei Formulierungen scheitert, und ohne die zwei unbeantwortbaren Gruppen bleiben 7 Gruppen, also 7 Abfragen je Formulierung. Bei diesen stand der erwartete Artikel bei der Fachsprache-Formulierung (`-3`) in 7 von 7 Fällen unter den ersten 20 Treffern, bei der Alltagssprache (`-1` und `-2`) in je 5 von 7. Das ist eine Tendenz bei je 7 Abfragen, kein Beleg. Das Paar aus der langen und der kurzen Geltungsfrage (oben) belegt für sich keinen Formulierungseffekt, weil die beiden Fragen inhaltlich nicht gleich sind.

## Einordnung

Die größte Grenze liegt bei der Suche: In den Fragen 2, 3 und 4 war der entscheidende Text (Artikel 14, Artikel 5 Buchstabe c, Artikel 113) nicht unter den 20 Treffern, und Claude kann nur aus dem antworten, was es bekommt. Dazu kommt das Chunking: Bei 400 Zeichen werden Absätze und sogar Datumsangaben mittendrin getrennt, wie das „2. De“ in Frage 4 zeigt. In der Evaluation (Lauf A, 45 Abfragen) habe ich keine Antwort als falsch bewertet, und bei den 7 unbeantwortbaren Abfragen war das „weiß ich nicht“ jedes Mal berechtigt. In dieser kleinen Stichprobe nannte Claude in Frage 4 trotzdem ein vollständiges Datum, obwohl der Chunk mitten im Datum endete. Die gefährlichste Fehlerart ist deshalb nicht das „weiß ich nicht“, sondern eine Antwort, die plausibel klingt und ein falsches Datum enthält.
