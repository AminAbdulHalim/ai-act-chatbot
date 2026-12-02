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

## Ergebnisse

Gemessen mit 10 Testfragen: Wie oft steht der richtige Artikel unter den ersten 5 bzw. 25 Treffern?

| Collection | Chunk / Überlappung | Hit@5 | Hit@25 |
|---|---|---|---|
| `ai_act` (Baseline, im Chat benutzt) | 400 / 80 | 4/10 | 9/10 |
| `ai_act_250_50` | 250 / 50 | 3/10 | 9/10 |
| `ai_act_titel` (Überschrift beim Einbetten) | 400 / 80 | 2/10 | 6/10 |

Bei nur 10 Fragen entspricht eine Frage 10 Prozentpunkten. Details und Einordnung: [docs/retrieval-experimente.md](docs/retrieval-experimente.md).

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

- Die Suche findet nicht alles. Bei drei von fünf Testfragen fehlte der entscheidende Text unter den 20 Treffern (zum Beispiel Artikel 14), und Claude kann nur aus dem antworten, was es bekommt.
- Das Chunking trennt mitten im Text, sogar mitten in einem Datum („bis zum 2. De“).
- Bei der Frage zum Geltungsbeginn nannte Claude ein plausibles, aber falsches Datum (2. August 2027 statt 2. Dezember 2026), obwohl der Regel-Prompt das Raten verbietet. Das falsche Datum wurde vermutlich aus dem davor stehenden Absatz übernommen; belegt ist das nicht. Solche Fehler sind gefährlicher als ein „weiß ich nicht“, weil sie plausibel klingen.
- Zwei verschiedene Fragen zum Geltungsbeginn ergaben verschiedene Ergebnisse. Die kurze Frage „Ab wann gilt der AI Act?“ ergab „weiß ich nicht“. Bei der langen Frage „Ab wann gelten die Regeln, und gibt es mehr Zeit für KI, die schon auf dem Markt ist?“ hieß es zum Geltungsbeginn ebenfalls, er stehe nicht im Kontext; das falsche Datum kam beim Teil über die Übergangsfrist. In beiden Fällen fehlte Artikel 113 unter den Treffern. Ob die Formulierung eine Rolle spielt, ist nicht belegt, weil sich die Fragen auch im Inhalt unterscheiden. Es ist eine Stichprobe, keine Quote ([docs/grenzen.md](docs/grenzen.md)).
- Die Messung beruht auf 10 Testfragen und fünf von Hand geprüften Antworten. Das reicht für Tendenzen, nicht für verlässliche Aussagen.

Die fünf geprüften Antworten stehen in [docs/grenzen.md](docs/grenzen.md).

## Datenschutz und Sicherheit

- Der API-Key steht nur in der Datei `.env`. Sie ist in der `.gitignore` ausgeschlossen und gehört nie ins Repo.
- Bei jeder Frage gehen die Frage und die gefundenen Textstellen an die Anthropic-API. Gib deshalb keine vertraulichen Informationen ein.
- Das Projekt enthält keine Daten von Arbeitgebern oder Dritten, nur den öffentlichen Verordnungstext.

## Entstehung

Dieses Projekt ist ein Lernprojekt. Ich habe es mit Claude (Anthropic) erarbeitet, das als Lern-Coach eingesetzt war. Die Arbeit war so verteilt:

- **Claude:** hat Konzepte erklärt (RAG, Embeddings, Chunking, Chroma, Claude-API), die Aufgaben gestellt und Hinweise gegeben, die Messmethode (Hit@n mit Testfragen) und die Experimente vorgeschlagen (kleinere Chunks, Überschrift beim Einbetten), Fehler in meinem Code gefunden und meine Auswertungen geprüft. Funktionsgerüste mit Docstrings stammen von Claude. Zwei kleine Probe-Skripte (Chroma-Test, erster API-Aufruf) habe ich vollständig vorgegeben bekommen. Sie sind nicht Teil dieses Repos.
- **Ich:** habe den Code in diesem Repo selbst geschrieben, ausgeführt und getestet (Laden, Bereinigen, Zerlegen, Chunker, Index, Suche, Chat, Retrieval-Test), die Testfragen formuliert, die Antworten gegen den Verordnungstext geprüft und die Entscheidungen getroffen. Gemessen habe ich nur zwei davon: Die Überschrift habe ich nicht übernommen, weil Hit@25 von 9/10 auf 6/10 sank, und bei 400/80 gegen 250/50 ergab die Messung keinen klaren Sieger. Die 20 Treffer waren eine Annahme und keine Messung (Hit@20 war 7/10, Hit@25 9/10).
- Claudes Annahmen habe ich gegen Messwerte geprüft. Einzelne waren falsch und wurden korrigiert, zum Beispiel zur Rechenzeit des Index-Baus und zum Inhalt des PDFs (keine Erwägungsgründe).
- Die Struktur dieser README stammt von Claude, die Texte von mir. Dieser Abschnitt wurde von Claude formuliert und von mir übernommen.

Die Antwortqualität wurde nur an 10 Suchfragen und 5 von Hand geprüften Antworten bewertet, nicht systematisch.
