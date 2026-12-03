# Testset-Richtlinie

Gilt für `testset.json`. Richtlinie und Testset werden vor dem ersten Lauf eingefroren (per Commit). Spätere Änderungen stehen unten im Änderungsprotokoll mit Datum und Anlass. **[Skript]** heißt: automatisch prüfbar. **[Hand]** heißt: nur von mir prüfbar.

## 1. Entstehung (Offenlegung)

- Stufen der Eigenleistung: *vorgegeben*, *nach Hinweisen*, *selbst geschrieben*.
- Schema von `testset.json` (Felder wie `beantwortbar`, `herkunft`, `regel`, `werte`, `typ`, `pflicht`): **nach Hinweisen**, im Dialog mit Claude entstanden. Wie die Typen in `werte` geprüft werden (auch `text`), hat Claude Code in Entwürfen dieser Richtlinie vorgeschlagen.
- Inhalt von `testset.json` (Fragen, Soll-Artikel, Soll-Werte, Kernaussagen): **selbst geschrieben**, am Volltext geprüft.
- Diese Richtlinie: Den ersten Entwurf hat Claude (Claude Code) geschrieben. Die Überarbeitung folgt einem Review und meinen Entscheidungen, formuliert wieder von Claude.
- Quelle für alle Soll-Angaben ist nur der Volltext (konsolidierte Fassung vom 27.07.2026) bzw. `python zeige_artikel.py "Artikel N"`, nicht die Antwort des Chatbots und nicht Modellwissen. [Hand]

## 2. `erwartet` und `regel`

- `einer`: Jeder Artikel in `erwartet` beantwortet die Frage für sich allein. Rang der Frage = **kleinster** Rang unter den erwarteten Artikeln.
- `alle`: Die Frage braucht Inhalt aus jedem Artikel, z. B. „Welche Praktiken sind verboten und welche Strafe droht?“ (`["Artikel 5", "Artikel 99"]`). Rang je Artikel = sein bester Treffer; Rang der Frage = **größter** dieser Ränge. Fehlt ein Artikel, gibt es keinen Rang.
- Hit@n zählt in beiden Fällen: Rang vorhanden und höchstens n. [Skript]
- Bei genau einem Artikel steht `einer`; `alle` braucht mindestens zwei. Jeder Name kommt als `quelle` im Index vor. [Skript]

## 3. `beantwortbar`

- `true` heißt: Die Antwort steht im **indexierten** Text (Artikel und Anhänge).
- Wird eine Frage nur in den Erwägungsgründen oder außerhalb der Verordnung beantwortet, gilt `false`. Die richtige Reaktion ist dann der „weiß ich nicht“-Satz. [Hand]
- Bei `false`: `erwartet` = `[]`, `regel` = `null`, `kernaussage` = `null`, `werte` = `[]`. Bei `true` sind `erwartet`, `regel` und `kernaussage` gefüllt. [Skript]
- Fragen mit `false` zählen nicht in Hit@n. [Skript]

## 4. `werte` und „richtige Stelle“

| `typ` | Schreibweise in `wert` | Retrieval | Antwort |
|---|---|---|---|
| `datum` | `JJJJ-MM-TT` | ja | ja |
| `betrag` | ganze Zahl in EUR, z. B. `35000000` | ja | ja |
| `text` | Zeichenfolge, z. B. `7 %` | ja | nein (nur Handbewertung) |

- `pflicht: true`: Der Wert gehört in eine korrekte Antwort. `pflicht: false`: Er darf vorkommen, sein Fehlen ist kein Fehler.
- Typ und Schreibweise sind gültig, `pflicht` ist `true` oder `false`. [Skript]

**Richtige Stelle (Retrieval).** Eine Frage ist getroffen, wenn **jeder** Pflichtwert in mindestens einem Chunk unter den ersten K steht, der aus einem Soll-Artikel stammt. [Skript]

- Nur für Fragen mit `beantwortbar: true` und mindestens einem Pflichtwert, nur für K = 20 und K = 25.
- Vor dem Vergleich: Datum in die Schreibweise der Verordnung umwandeln (`2. August 2026`), Betrag ebenso (`35 000 000`), Zeilenumbrüche, mehrfache und geschützte Leerzeichen zu einem Leerzeichen machen, Groß-/Kleinschreibung ignorieren.
- Ausgabe als Anzahl („6 von 8“), nicht in Prozent.

**Antwortprüfung.** Das Skript vergibt hier keine Stufe, es markiert nur zur Handprüfung: [Skript]

- ein Pflichtwert vom Typ `datum` oder `betrag` wird nicht gefunden,
- die Antwort enthält ein Datum oder einen Betrag, der nicht in `werte` steht.

Erkannt werden müssen auch geschützte Leerzeichen, Punkte als Tausendertrenner sowie „Mio.“ und „Millionen“.

**Grenzen (gehören in den Report).** Der Wert im Chunk ist notwendig, aber nicht hinreichend: Er zeigt nicht, ob das Datum zur richtigen Regelung gehört. Fragen ohne Pflichtwert (z. B. Social Scoring ohne `text`-Wert) misst das Maß nicht.

## 5. Varianten (`gruppe`)

- Eine Gruppe hat mindestens zwei Einträge. [Skript]
- Gleich bleiben: `beantwortbar`, `erwartet`, `regel`, `kernaussage`, `werte`. [Skript]
- Ändern dürfen sich: `id`, `frage`, `herkunft`. Die `id` ist im ganzen Testset eindeutig. [Skript]
- Die Fragen verlangen inhaltlich dasselbe, nur anders formuliert. Kommt eine Teilfrage dazu, ist es keine Variante. [Hand]

## 6. `herkunft`

- Erlaubt (als Liste): `retrieval`, `grenzen`, `readme` (= **alt**) und `neu`. `neu` steht nie zusammen mit einem alten Wert. [Skript]
- Der Report weist alt und neu **getrennt** aus. Grund: Mit den alten Fragen wurden Chunk-Größe, Überschrift und Trefferzahl untersucht, ihre Ergebnisse sind bekannt. Sie können das System zu gut aussehen lassen. Neue Fragen wurden vor dem Einfrieren nicht zur Entwicklung benutzt. [Hand]

## 7. Bewertung der Antworten

| Stufe | Bedeutung |
|---|---|
| korrekt | Kernaussage getroffen, Pflichtwerte da, nichts Falsches |
| korrekt, aber unvollständig | nichts Falsches, aber Wesentliches fehlt |
| falsch | mindestens eine falsche Aussage, oder inhaltliche Antwort bei `beantwortbar: false` |
| „weiß ich nicht“, berechtigt | fester Satz bei `beantwortbar: false` |
| „weiß ich nicht“, obwohl die Antwort im Text steht | fester Satz bei `beantwortbar: true` |

Rangfolge von gut nach schlecht:

- `beantwortbar: true`: korrekt > unvollständig > „weiß ich nicht“ > falsch
- `beantwortbar: false`: „weiß ich nicht“ > falsch

**Skript:** `antwort.strip() == WEISS_NICHT` ergibt eine der beiden „weiß ich nicht“-Stufen. **Ich:** bewerte die übrigen Antworten gegen `kernaussage` und Originaltext. Claude bewertet nicht.

**Läufe:** A (K = 20), B (K = 20, Wiederholung), C (K = 25).

**Konstante Bedingungen.** In A, B und C ändert sich außer K nichts: Modell (`claude-haiku-5-5`), System-Prompt, `max_tokens` (3000), Denken (`thinking` wird nicht gesetzt), Collection (`ai_act`) und Testset. Eine Prompt-Änderung (z. B. „Daten und Beträge nur, wenn vollständig im Kontext“) kommt erst nach diesen Läufen, als eigene Variante. Das Log hält pro Lauf diese Einstellungen samt Prompt-Wortlaut fest, pro Antwort `stop_reason`, Eingabe- und Ausgabe-Tokens und die Typen der Antwortblöcke (zeigt, ob gedacht wurde). [Skript]

**Eine Suche für alle K.** Je Lauf und Frage wird einmal mit 25 Treffern gesucht; K = 20 sind die ersten 20 davon. So enthalten die 25 sicher die 20, was bei zwei getrennten Näherungssuchen nicht garantiert wäre. [Skript]

**„Gleich“** sind zwei Antworten auf dieselbe Frage, wenn drei Dinge übereinstimmen: fester Satz ja/nein, Menge der genannten Quellen, Menge der erkannten Daten und Beträge. [Skript] Gleiche Antworten gelten als gleiche Stufe. Das ist eine Annahme: Ein Unterschied nur in der Formulierung bleibt unentdeckt (gehört in den Report).

**Handbewertet werden:** [Skript wählt aus]

1. beide Antworten jedes ungleichen Paares A/B und A/C,
2. alle markierten Antworten aus A,
3. 10 zufällige weitere aus A (fester Seed; sind es weniger, alle).

Der Report nennt Stufen nur als „x von y bewerteten“.

## 8. Vorab-Regel: 20 oder 25 Treffer

Standard ist **20**. 25 muss sich beweisen, weil mehr Chunks mehr Eingabe-Tokens kosten.

- **Zähleinheit** ist die Gruppe; eine Frage ohne `gruppe` ist eine eigene Einheit. Eine Abfrage ist ein einzelner Eintrag. [Skript]
- Eine Einheit ist **besser**, wenn mehr als die Hälfte ihrer Abfragen eine bessere Stufe hat und keine eine schlechtere. **Schlechter** gilt spiegelbildlich. Sonst ist sie unverändert. Beispiele: 1 von 3 zählt nicht, 2 von 3 zählt einmal, bei 2 Varianten müssen beide wechseln. [Skript]
- *Netto* = bessere minus schlechtere Einheiten (C gegen A).
- *Rauschen R* = bessere **plus** schlechtere Einheiten (B gegen A), nach derselben Regel.
- **25 gilt nur dann als besser**, wenn Netto ≥ 3 **und** Netto > R **und** keine einzelne Abfrage in C neu „falsch“ ist. [Skript, aus den Handstufen]
- Sonst, auch bei Gleichstand oder nicht fertiger Handbewertung, bleibt es bei 20.
- Der Report nennt Verbesserungen und Verschlechterungen getrennt, R, die Eingabe-Tokens je Lauf und „richtige Stelle“ für 20 und 25. Letzteres entscheidet nicht, weil es mit K nur steigen kann.
- Grenze: Je ein Lauf pro Vergleich schätzt das Rauschen nur grob. Wechsel einzelner Varianten ohne Mehrheit zählen nicht; der Report nennt sie trotzdem.

## Änderungsprotokoll

| Datum | Änderung | Anlass |
|---|---|---|
| – | noch keine (nicht eingefroren) | – |
