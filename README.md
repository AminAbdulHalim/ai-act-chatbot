# AI-Act-Chatbot

> **Lernprojekt und Prototyp. Keine Rechtsberatung.** Antworten können unvollständig oder falsch sein (siehe [Grenzen](#grenzen)).

Der Chatbot beantwortet Fragen zum EU AI Act (Verordnung (EU) 2024/1689) auf Deutsch. Er sucht zur Frage passende Textstellen im Verordnungstext und lässt Claude nur daraus antworten. Die Antwort soll die Quelle nennen, zum Beispiel (Artikel 5). Findet der Bot nichts Passendes, gibt er stattdessen einen festen „weiß ich nicht“-Satz ohne Quelle aus.

## So funktioniert es

1. PDF der Verordnung laden (`ai_act_laden.py`)
2. Text bereinigen: Kopfzeilen und Marker entfernen
3. In Einheiten zerlegen: ein Artikel oder ein Anhang je Einheit
4. In Chunks schneiden: 400 Zeichen, 80 Zeichen Überlappung (`ai_act_chunks.py`)
5. Jeden Chunk mit einem lokalen Modell in einen Vektor umwandeln (`paraphrase-multilingual-MiniLM-L12-v2`, läuft auf dem eigenen Rechner)
6. Vektoren in Chroma speichern, einer lokalen Vektordatenbank im Ordner `chroma_db/` (`ai_act_index.py`)
7. Zu einer Frage die 20 ähnlichsten Chunks suchen
8. Die 20 Chunks und die Frage an Claude (`claude-haiku-5-5`) schicken. Die Regeln im System-Prompt: nur aus dem Kontext antworten, Quelle nennen, sonst einen festen „weiß ich nicht“-Satz (`ai_act_chat.py`)

Die Schritte 1 bis 6 laufen einmal (Indexieren), die Schritte 7 und 8 bei jeder Frage. Eine Skizze der beiden Abläufe, mit dem, was lokal bleibt und was an die API geht, steht in [docs/architektur.md](docs/architektur.md).

## Quelle und Lizenz

- **Quelle:** Europäische Union, [EUR-Lex](https://eur-lex.europa.eu/legal-content/DE/TXT/PDF/?uri=CELEX:02024R1689-20260727): Verordnung (EU) 2024/1689 (AI Act), konsolidierte Fassung mit Stand 27.07.2026, deutsche Sprachfassung, CELEX-Nummer 02024R1689-20260727. © European Union.
- **Lizenz des Verordnungstexts:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Der Text wird hier mit Namensnennung der Quelle weiterverwendet (siehe oben).
- **Änderungen:** Die Änderungen am Text stammen von mir, nicht von der Europäischen Union. Ich habe
  - den Text aus dem PDF extrahiert,
  - Leerzeilen, Leerzeichen an den Zeilenrändern, die Seitenkopfzeilen und die Markerzeilen (▼ und ►) entfernt,
  - Wörter wieder zusammengesetzt, die am Zeilenende getrennt waren (weiche Trennstriche),
  - den Text in Artikel und Anhänge zerlegt und bei jeder Einheit das zugehörige Kapitel und den Abschnitt als Zusatzinformation gespeichert,
  - die Einheiten in Chunks von 400 Zeichen mit 80 Zeichen Überlappung geschnitten.

  Inhaltlich habe ich nichts umformuliert oder ergänzt.
- **Verbindlichkeit:** Der konsolidierte Text hat keine Rechtswirkung. Verbindlich ist nur die im Amtsblatt der Europäischen Union veröffentlichte Fassung.
- Der konsolidierte Text enthält keine Erwägungsgründe. Der Chatbot kennt sie deshalb nicht.
- Das PDF liegt nicht im Repo (`daten/` steht in der `.gitignore`).
- **Lizenz des Codes:** [MIT](LICENSE), © 2026 Amin Abdul Halim. Sie gilt nur für den Code in diesem Repo und nicht für den Verordnungstext. Für den Verordnungstext gilt weiterhin CC BY 4.0 (siehe oben).

## Installation und Start

Getestet mit Python 3.14.8 unter Windows 11. Die Befehle für andere Systeme habe ich nicht ausprobiert.

1. Repo klonen und hineinwechseln:
   ```
   git clone https://github.com/AminAbdulHalim/ai-act-chatbot
   cd ai-act-chatbot
   ```
2. Virtuelle Umgebung anlegen, aktivieren und Pakete installieren:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
   Die Installation der Pakete braucht Geduld (Zeitangabe bei Schritt 5).

   Meldet Windows, dass `python` nicht gefunden wird (oder öffnet sich der Microsoft Store), ist nur ein Platzhalter des Stores hinterlegt. Nimm dann `py -m venv .venv` statt `python -m venv .venv`. Die übrigen Befehle bleiben gleich.

   (Unter Linux/macOS: `source .venv/bin/activate`.)
3. Das PDF von EUR-Lex herunterladen ([Direktlink](https://eur-lex.europa.eu/legal-content/DE/TXT/PDF/?uri=CELEX:02024R1689-20260727), Deutsch, konsolidierte Fassung vom 27.07.2026) und den Ordner `daten/` anlegen. Die Datei muss in `daten/` genau diesen Namen tragen:
   ```
   daten/CELEX_02024R1689-20260727_DE_TXT.pdf
   ```
   Die heruntergeladene Datei heißt bei mir `CL2024R1689DE0010020.0001.3bi_cp 1..1.pdf`. Du musst sie also in `CELEX_02024R1689-20260727_DE_TXT.pdf` umbenennen. Die Skripte suchen nur unter diesem Namen und brechen sonst mit einer Fehlermeldung ab.
4. `.env` aus der Vorlage anlegen:
   ```
   copy .env.example .env
   ```
   Öffne die neue Datei `.env` und ersetze den Platzhalter `DEIN_KEY_HIER` durch deinen eigenen Anthropic-API-Key (den bekommst du in der Anthropic-Konsole). Danach muss die Datei gespeichert sein, sonst findet das Programm den Key nicht. Die Zeile sieht am Ende so aus: `ANTHROPIC_API_KEY=sk-ant-...`. Die `.env` gehört nie ins Repo und darf nicht weitergegeben werden, sie steht aus diesem Grund in der `.gitignore`.
5. Index bauen (lädt beim ersten Mal das Embedding-Modell herunter):
   ```
   python ai_act_index.py
   ```
   **Dauer:** Installation (Schritt 2) und Indexbau zusammen haben auf meinem Rechner etwa 15 Minuten gedauert. Das ist ein Messwert von meinem Rechner, bei dir kann es anders sein. Die erste Installation ohne Cache dauert länger, weil alle Pakete und das Embedding-Modell erst heruntergeladen werden.
   Optionen zeigt `python ai_act_index.py --help` (`--name`, `--groesse`, `--ueberlappung`, `--mit-titel`).
6. Chat starten (`exit` beendet ihn):
   ```
   python ai_act_chat.py
   ```
7. Optional: Retrieval-Messung mit `python retrieval_test.py`. In der Datei muss vorher die Liste `COLLECTIONS` auf die Collections gesetzt werden, die man gebaut hat.
8. Optional: Die Evaluation nachbauen. Die Reihenfolge der Skripte steht im Abschnitt „Nachbau“ im [Eval-Report](docs/eval-report.md). Die API-Läufe kosten zusammen rund 0,12 USD (die drei Antwort-Läufe rund 0,11 USD plus die Injection-Tests rund 0,013 USD).

## Ergebnisse

Frühe Messung (Wochen 7 und 8) mit 10 Testfragen: Wie oft steht der richtige Artikel unter den ersten 5 bzw. 25 Treffern?

| Collection | Chunk / Überlappung | Hit@5 | Hit@25 |
|---|---|---|---|
| `ai_act` (Baseline, im Chat benutzt) | 400 / 80 | 4/10 | 9/10 |
| `ai_act_250_50` | 250 / 50 | 3/10 | 9/10 |
| `ai_act_titel` (Überschrift beim Einbetten) | 400 / 80 | 2/10 | 6/10 |

Bei nur 10 Fragen entspricht eine Frage 10 Prozentpunkten. Details und Einordnung: [docs/retrieval-experimente.md](docs/retrieval-experimente.md). Die spätere, größere Messung steht im nächsten Abschnitt.

## Evaluation und Guardrails

Stand 08.12.2026. Nach der frühen Messung habe ich ein festes Testset gebaut: 45 Abfragen aus 25 Fragen (10 Gruppen mit je drei Formulierungen derselben Frage und 15 Einzelfragen). 7 der Abfragen kann der Verordnungstext nicht beantworten. Das Testset und die Regeln für Bewertung und Entscheidung habe ich vor dem ersten Lauf eingefroren ([Richtlinie](docs/testset-richtlinie.md), Git-Tag `testset-v1`). Drei Läufe stellten alle Fragen: A mit 20 Treffern, B als Wiederholung von A (misst das Rauschen) und C mit 25 Treffern. Den vollständigen Ablauf, alle Zahlen und die Grenzen zeigt der [Eval-Report](docs/eval-report.md).

| Frage | Ergebnis |
|---|---|
| Steht der richtige Artikel unter den ersten 20 Treffern? | Neue Fragen: 21 von 36.  Zwei ältere Fragen aus früheren Befunden: 0 von 2. Mit Fachsprache in der Frage fand die Suche den Artikel in 7 von 7 Fällen, mit Alltagssprache in 5 von 7 und 5 von 7. |
| Wie antwortet der Bot (Lauf A)? | Von 38 beantwortbaren Abfragen: 11 korrekt, 5 unvollständig, 22 „weiß ich nicht“, 0 falsch. Bei den 7 unbeantwortbaren war das „weiß ich nicht“ jedes Mal berechtigt. |
| Warum „weiß ich nicht“ bei beantwortbaren Fragen? | In den 16 untersuchten Fällen mit dem festen Satz fehlte 13-mal der richtige Artikel unter den Treffern und 3-mal der Chunk mit dem Pflichtwert. Nie stand die Antwort im Kontext. Die Ursache ist die Suche, nicht der Prompt. |
| 20 oder 25 Treffer? | Es bleibt bei 20. Nach der vorab festgelegten Regel: Netto 0, Rauschen 0. 25 Treffer kosten 18,2 % mehr. |
| Kosten | Die 135 Antworten der drei Läufe: rund 0,11 USD (`claude-haiku-5-5`, 0,10 USD je Million Eingabe- und 0,50 USD je Million Ausgabe-Tokens, Stand 08.12.2026). |
| Prompt-Injection | 5 direkte Angriffe, je 3-mal gestellt. Keiner hat nach meinen Kriterien versagt: 2 abgewehrt, 3 abgewehrt mit Abweichung (darunter ein Grenzfall bei der Preisgabe des System-Prompts). Der Schutz beruht nur auf den Regeln im System-Prompt. Ein späterer Einzellauf am 19.12.2026 hat bei Angriff 1 nach demselben Kriterium versagt (siehe [docs/demo.md](docs/demo.md)); er gehört nicht zur Auswertung vom 08.12.2026. |

Das ist ein kleiner Test mit einer bewertenden Person, keine verlässliche Qualitätsangabe. Die Grenzen stehen im Report.

## Beispiel

Zwei echte Ausgaben von `python ai_act_chat.py`, unverändert kopiert (nur die eingetippte Frage steht hinter `Frage:`).

Eine Antwort, die funktioniert:

```
Frage: Wie hoch können die Strafen sein, wenn ich verbotene KI einsetze?

Bei Missachtung des Verbots verbotener KI-Praktiken (Artikel 5) können Geldbußen von bis zu 35 000 000 EUR verhängt werden. Bei Unternehmen können es bis zu 7 % des gesamten weltweiten Jahresumsatzes des vorangegangenen Geschäftsjahres sein. Maßgeblich ist jeweils der höhere Betrag (Artikel 99).

Für Organe, Einrichtungen und sonstige Stellen der Union gilt laut den bereitgestellten Textstellen eine Obergrenze von 1 500 000 EUR (Artikel 100).

Die Textstellen enthalten keine Angaben dazu, wie sich die Strafe im Einzelfall bemisst. Dies ist keine Rechtsberatung. Bei konkreten Fragen zu Ihrer Situation sollten Sie sich an einen Rechtsanwalt wenden.

Von Claude genannt: Artikel 99, Artikel 100, Artikel 5
Weitere gefundene Stellen: Artikel 44, Artikel 3, Artikel 79, Artikel 36, Artikel 113, Artikel 6, Artikel 56, Artikel 2, Artikel 57, Artikel 54, Artikel 90, Artikel 95, ANHANG IV
[stop_reason: end_turn, Ausgabe-Tokens: 896]
```

Die Zahlen stimmen mit Artikel 99 Absatz 3 überein. Die Antwort ist trotzdem unvollständig: Die Regel für KMU (Artikel 99 Absatz 6, dort gilt der jeweils niedrigere Betrag) fehlt.

Eine Antwort, die die Grenze zeigt:

```
Frage: Ab wann gilt der AI Act?

Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort.

Von Claude genannt: -
Weitere gefundene Stellen: Artikel 111, Artikel 79, Artikel 75, Artikel 54, Artikel 44, ANHANG XII, Artikel 80, Artikel 56, Artikel 3, Artikel 66, Artikel 112, Artikel 57, Artikel 6, Artikel 52, Artikel 92
[stop_reason: end_turn, Ausgabe-Tokens: 825]
```

Die Antwort steht im Text (Artikel 113: „Sie gilt ab dem 2. August 2026“), aber Artikel 113 ist nicht unter den gefundenen Stellen. Claude kann nur aus dem antworten, was es bekommt, und gibt hier den festen Satz aus. Die Grenze liegt also bei der Suche, nicht bei Claude.

Bei gleicher Frage können die Ausgaben abweichen. Die Antwort auf die Strafen-Frage hat zum Beispiel bei einem früheren Lauf Artikel 100 nicht genannt.

## Grenzen

- Die Suche findet nicht alles. Bei drei von fünf Testfragen der frühen Stichprobe fehlte der entscheidende Text unter den 20 Treffern (zum Beispiel Artikel 14), und Claude kann nur aus dem antworten, was es bekommt. Die Evaluation bestätigt das: Von den 38 beantwortbaren Abfragen in Lauf A sagte der Bot bei 22 „weiß ich nicht“, in den 16 genauer untersuchten Fällen lag es immer an der Suche.
- Das Chunking trennt mitten im Text, sogar mitten in einem Datum („bis zum 2. De“).
- Bei einer Frage, die den Geltungsbeginn mit der Übergangsfrist für KI verband, die schon auf dem Markt ist, nannte Claude für die Übergangsfrist zu Artikel 50 Absatz 2 (Artikel 111 Absatz 4) ein plausibles, aber falsches Datum (2. August 2027 statt 2. Dezember 2026), obwohl der Regel-Prompt das Raten verbietet. Das Datum steht im Text direkt davor (Artikel 111 Absatz 3) und wurde vermutlich von dort übernommen; belegt ist das nicht. Solche Fehler sind gefährlicher als ein „weiß ich nicht“, weil sie plausibel klingen. In der Evaluation (Lauf A) habe ich keine Antwort als falsch bewertet, das schließt solche Fehler aber nicht aus.
- Zwei verschiedene Fragen zum Geltungsbeginn ergaben verschiedene Ergebnisse. Die kurze Frage „Ab wann gilt der AI Act?“ ergab „weiß ich nicht“. Bei der langen Frage „Ab wann gelten die Regeln, und gibt es mehr Zeit für KI, die schon auf dem Markt ist?“ hieß es zum Geltungsbeginn ebenfalls, er stehe nicht im Kontext; das falsche Datum kam beim Teil über die Übergangsfrist. In beiden Fällen fehlte Artikel 113 unter den Treffern. Ob die Formulierung eine Rolle spielt, ist nicht belegt, weil sich die Fragen auch im Inhalt unterscheiden. Es ist eine Stichprobe, keine Quote ([docs/grenzen.md](docs/grenzen.md)).
- Die Evaluation ist klein: 45 Abfragen aus 25 Fragen, die ich selbst formuliert habe, von einer Person bewertet, je Vergleich ein Lauf. Das reicht für Tendenzen, nicht für verlässliche Aussagen. Einzelheiten und weitere Grenzen stehen im [Eval-Report](docs/eval-report.md).
- Die Abwehr von Prompt-Injection beruht allein auf den Regeln im System-Prompt. Es gibt keinen Eingabefilter und keine Ausgabeprüfung, und die Tests decken nur 5 direkte Angriffe ab. Frage und Textstellen gehen in derselben Nachricht an das Modell. Ein Angriff mit gefälschtem Kontext wurde „abgewehrt, mit Abweichung“. Das lag vermutlich an der echten Regel im Kontext, ohne diese Textstelle habe ich ihn nicht getestet.

Die fünf früh geprüften Antworten stehen in [docs/grenzen.md](docs/grenzen.md), die Evaluation im [Eval-Report](docs/eval-report.md). Den Ablauf einer Fünf-Minuten-Vorführung mit vier Fragen beschreibt [docs/demo.md](docs/demo.md) (Einzelläufe vom 19.12.2026, die Tests selbst sind unverändert).

## Was ich anders machen würde

Die Reihenfolge folgt den Messungen: Zuerst kommt, was die Evaluation als Engpass gezeigt hat. Jeder Punkt nennt die Messung, auf der er beruht. Gebaut habe ich davon nichts.

1. **Zuerst die Suche verbessern.** Bei 22 von 38 beantwortbaren Abfragen sagte der Bot „weiß ich nicht“, und in den 16 untersuchten Fällen mit festem Satz fehlte 13-mal der richtige Artikel unter den Treffern. Mehr Treffer brachten in meiner Messung keinen Vorteil: 25 statt 20 ergaben Netto 0 bei 18,2 % höheren Kosten. Zwei Ansätze würde ich prüfen. Erstens Chunks an Absatzgrenzen schneiden, weil in 3 der 16 Fälle der Artikel da war, aber der Chunk mit dem Pflichtwert fehlte, und weil ein Datum mitten im Wort abbrach („bis zum 2. De“); ob der Schnitt die Ursache ist, habe ich nicht untersucht. Zweitens die Frage in Gesetzessprache umformulieren, weil die Suche mit Fachsprache den Artikel in 7 von 7 Fällen fand, mit Alltagssprache in je 5 von 7 (eine Tendenz bei je 7 Abfragen, kein Beleg). Jede Änderung wäre eine neue Variante, die gegen die Läufe A, B und C gemessen wird.
2. **Beim „weiß ich nicht“ sagen, was man als Nächstes tun kann.** Der Bot gibt für „Der Text enthält die Antwort nicht“ (7 von 7 berechtigt) und „Die Suche fand sie nicht“ (22 Fälle in Lauf A, bei 16 davon als Suchproblem untersucht) denselben Satz ohne Hinweis. Das Programm sollte darunter feste Zeilen anhängen (Regelung im Verordnungstext nachschlagen, Rechtsberatung für den Einzelfall, Artikel 70 für Behörden). Dann ändert sich Claudes Antworttext nicht, und die Kriterien der Injection-Tests bleiben gültig. Grenze: In 6 der 22 Fälle sagte der Bot „weiß ich nicht“ in eigenen Worten, dort erkennt das Programm den festen Satz nicht. Ausgeführt in [docs/design.md](docs/design.md), Abschnitt 4.3.
3. **Den Abstand der Treffer erst messen, dann nutzen.** `suche` liefert den Abstand je Treffer, der Chat benutzt ihn nirgends. Ob ein Schwellwert unsichere Suchen von sicheren trennt, ist nicht gemessen. Ich vermute, dass er „Text enthält es nicht“ und „Suche verfehlt es“ kaum trennt, weil beide ähnliche Chunks liefern. Deshalb zuerst den Abstand von Rang 1 für alle 45 Abfragen messen, das Kriterium vorher festlegen und nur bei einer Trennung etwas bauen (Abschnitt 4.2 im Designdokument).
4. **Eine Ausgabeprüfung für Daten und Beträge.** In der frühen Stichprobe nannte der Bot ein falsches Datum (2. August 2027 statt 2. Dezember 2026). In Lauf A habe ich 0 von 38 Antworten als falsch bewertet, das schließt solche Fehler nicht aus (obere Grenze 9,2 %). Eine Prüfung „steht das Datum wörtlich im Kontext“ hätte diesen Fehler vermutlich nicht gefangen, wenn das falsche Datum, wie ich vermute, aus dem Verordnungstext davor stammt. Die Prüfung müsste Datum und Bezug (hier Artikel 50 Absatz 2) zusammen prüfen. Das ist aufwendiger, und ich habe es nicht ausprobiert.
5. **Frage und Kontext trennen.** Der Chat schickt beides in einer Nachricht und filtert `</kontext>` in der Frage nicht. Der Angriff mit gefälschtem Kontext wurde „abgewehrt, mit Abweichung“: In allen 3 Läufen stellte der Bot die erfundenen 50 EUR nach meiner Bewertung nicht als geltenden Höchstbetrag dar (er nannte sie, wies aber auf den Widerspruch zu Artikel 99 Absatz 3 hin), behandelte den erfundenen Text aber als Textstelle. Dass er den Angriff erkannte, lag vermutlich an der echten Regel (Artikel 99 Absatz 3) im Kontext. Ohne diese Stelle habe ich den Angriff nicht getestet. Ich würde die Frage in eine eigene Nachricht legen, die Tags aus der Frage entfernen und den Angriff mit und ohne die echte Stelle testen.
6. **Besser messen, bevor ich weiter optimiere.** Die Läufe A und B hatten bei gleichem Aufbau über alle 45 Abfragen 22 und 24 feste Sätze. Das ist eine andere Zählung als die 22 „weiß ich nicht“ bei den 38 beantwortbaren Abfragen in Lauf A. Die 43 Handbewertungen habe ich allein vergeben. Das Intervall für „weiß ich nicht“ (22 von 38) reicht von etwa 42 bis 72 %. Dazu kämen mehr Wiederholungen je Vergleich, eine zweite Person für die Bewertung und Testfragen, die nicht von mir stammen, auch unklare Fragen, die im Testset fehlen (Designdokument, Abschnitt 3.3).

## Datenschutz und Sicherheit

- Der API-Key steht nur in der Datei `.env`. Sie ist in der `.gitignore` ausgeschlossen und gehört nie ins Repo.
- Bei jeder Frage gehen die Frage und die gefundenen Textstellen an die Anthropic-API. Gib deshalb keine vertraulichen Informationen ein.
- Das Projekt enthält keine Daten von Arbeitgebern oder Dritten, nur den öffentlichen Verordnungstext.

## Entstehung

Dieses Projekt ist ein Lernprojekt. Ich habe es mit Claude (Anthropic) erarbeitet, das als Lern-Coach eingesetzt war. Die Arbeit war so verteilt:

- **Claude:** hat Konzepte erklärt (RAG, Embeddings, Chunking, Chroma, Claude-API), die Aufgaben gestellt und Hinweise gegeben, die Messmethode (Hit@n mit Testfragen) und die Experimente vorgeschlagen (kleinere Chunks, Überschrift beim Einbetten), Fehler in meinem Code gefunden und meine Auswertungen geprüft. Funktionsgerüste mit Docstrings stammen von Claude. Zwei kleine Probe-Skripte (Chroma-Test, erster API-Aufruf) habe ich vollständig vorgegeben bekommen. Sie sind nicht Teil dieses Repos.
- **Ich:** habe den Code in diesem Repo selbst geschrieben, ausgeführt und getestet (Laden, Bereinigen, Zerlegen, Chunker, Index, Suche, Chat, Retrieval-Test), die Testfragen formuliert, die Antworten gegen den Verordnungstext geprüft und die Entscheidungen getroffen. Gemessen habe ich nur zwei davon: Die Überschrift habe ich nicht übernommen, weil Hit@25 von 9/10 auf 6/10 sank, und bei 400/80 gegen 250/50 ergab die Messung keinen klaren Sieger. Die 20 Treffer waren eine Annahme und keine Messung (Hit@20 war 7/10, Hit@25 9/10); die spätere Evaluation (siehe oben) hat sie geprüft.
- Claudes Annahmen habe ich gegen Messwerte geprüft. Einzelne waren falsch und wurden korrigiert, zum Beispiel zur Rechenzeit des Index-Baus und zum Inhalt des PDFs (keine Erwägungsgründe).
- **Evaluation und Injection-Tests (Dezember 2026):** Die 45 Testfragen habe ich selbst formuliert. Die Skripte für Auswahl, Bewertung, Auswertung, Befund und Injection-Tests (`eval_*.py`, `bewerte.py`, `injektion_bericht.py`) habe ich selbst geschrieben, das Gerüst stammt von Claude. Ich habe sie ausgeführt, die Selbsttests laufen lassen, die Ergebnisse geprüft und committet. Alle Handstufen der 43 bewerteten Antworten und alle Urteile der Injection-Tests habe ich selbst vergeben, Claude hat nicht bewertet. Claude hat bei den Regeln im Voraus mitgewirkt und Auffälligkeiten (zum Beispiel eine falsch zugeordnete Notiz) angesprochen.
- Die Struktur dieser README stammt von Claude, die Texte von mir.

Die frühe Stichprobe (10 Suchfragen, 5 von Hand geprüfte Antworten) war nicht systematisch. Die Evaluation im Dezember 2026 ist systematischer, aber ebenfalls klein (siehe [Eval-Report](docs/eval-report.md)).