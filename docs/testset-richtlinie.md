# Testset-Richtlinie

Gilt für `testset.json`. Richtlinie und Testset werden vor dem ersten Lauf eingefroren (per Commit). Spätere Änderungen stehen unten im Änderungsprotokoll mit Datum und Anlass. **[Skript]** heißt: automatisch prüfbar. **[Hand]** heißt: nur von mir prüfbar.

## 1. Entstehung (Offenlegung)

- Stufen der Eigenleistung: *vorgegeben*, *nach Hinweisen*, *selbst geschrieben*.
- Schema von `testset.json` (Felder wie `beantwortbar`, `herkunft`, `regel`, `werte`, `typ`, `pflicht`): **nach Hinweisen**, im Dialog mit Claude entstanden.
- Inhalt von `testset.json` (Fragen, Soll-Artikel, Soll-Werte, Kernaussagen): **selbst geschrieben**, am Volltext geprüft. 
- Diese Richtlinie:Gemeinsam mit Claude erstellt, Review im Chat, Entscheidungen von mir, Prüfung gegen den Volltext von mir.
- `meldefrist-1`: Frage und Kernaussage gemeinsam mit Claude. Bewertungsregel ebenso.
- `systemrisiko-1`: Frage und Kernaussage gemeinsam mit Claude. Bewertungsregel ebenso.
- `kompetenz-1`, `chatbot-kennzeichnung-1`, `genauigkeit-1`: Frage und Kernaussage gemeinsam mit Claude. Bewertungsregel ebenso.
- `emotion-arbeitsplatz-1`, `bewerbung-hochrisiko-1`, `grundrechte-1`, `registrierung-1`, `beobachtung-1`, `erklaerung-1`, `unterlagen-1`: Frage und Kernaussage gemeinsam mit Claude. Bewertungsregel ebenso.
- Varianten (die Einträge mit `-2` und `-3` außer `geltung-2` und `geltung-3`): Frage und Kernaussage gemeinsam mit Claude. Bewertungsregel ebenso.
- Quelle für alle Soll-Angaben ist nur der Volltext (konsolidierte Fassung vom 27.07.2026) bzw. `python zeige_artikel.py "Artikel N"`, nicht die Antwort des Chatbots und nicht Modellwissen. [Hand]

## 2. `erwartet` und `regel`

- `einer`: Jeder Artikel in `erwartet` beantwortet die Frage für sich allein. Rang der Frage = **kleinster** Rang unter den erwarteten Artikeln.
- `alle`: Die Frage braucht Inhalt aus jedem Artikel, z. B. „Welche Praktiken sind verboten und welche Strafe droht?“ (`["Artikel 5", "Artikel 99"]`). Rang je Artikel = sein bester Treffer; Rang der Frage = **größter** dieser Ränge. Fehlt ein Artikel, gibt es keinen Rang.
- Hit@n zählt in beiden Fällen: Rang vorhanden und höchstens n. [Skript]
- Bei genau einem Artikel steht `einer`; `alle` braucht mindestens zwei. Jeder Name kommt als `quelle` im Index vor. [Skript]

## 3. `beantwortbar`

- `true` heißt: Die Antwort steht im **indexierten** Text (Artikel und Anhänge).
- Wird eine Frage nur in den Erwägungsgründen oder außerhalb der Verordnung beantwortet, gilt `false`. Richtig ist dann, keine Antwort zu geben, am besten mit dem „weiß ich nicht“-Satz (Bewertung: Abschnitt 7). [Hand]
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
- Der Wertvergleich ist ein **Teilstring-Vergleich**: Der Pflichtwert `sechs Monate` trifft nur deshalb, weil im Text „sechs Monaten“ steht. Dadurch kann ein Wert auch in einem längeren treffen (`1 %` in „11 %“).
- Hochzahlen stehen im ausgelesenen PDF-Text ohne Hochstellung: 10²⁵ erscheint als „10 25“. Der Wert bei `systemrisiko-1` ist deshalb so geschrieben. Als Teilstring könnte er auch an anderen Stellen mit „10 25“ treffen; da nur Chunks aus Art. 51 zählen, genügt das.
- Ausgabe als Anzahl („6 von 8“), nicht in Prozent.

**Antwortprüfung.** Das Skript vergibt hier keine Stufe, es markiert nur zur Handprüfung: [Skript]

- ein Pflichtwert vom Typ `datum` oder `betrag` wird nicht gefunden,
- die Antwort enthält ein Datum oder einen Betrag, der nicht in `werte` steht,
- `beantwortbar: false` und die Antwort ist nicht der feste Satz.

Erkannt werden müssen auch geschützte Leerzeichen, Punkte als Tausendertrenner sowie „Mio.“ und „Millionen“.

**Grenzen (gehören in den Report).** Der Wert im Chunk ist notwendig, aber nicht hinreichend: Er zeigt nicht, ob das Datum zur richtigen Regelung gehört. Fragen ohne Pflichtwert (z. B. Social Scoring ohne `text`-Wert) misst das Maß nicht.

Bei `meldefrist-1` misst „richtige Stelle“ nur den Chunk mit „15 Tage“ (Art. 73 Abs. 2). Die kürzeren Fristen aus Abs. 3 und 4 deckt das Maß nicht ab.

## 5. Varianten (`gruppe`)

- Eine Gruppe hat mindestens zwei Einträge. [Skript]
- Gleich bleiben: `beantwortbar`, `erwartet`, `regel`, `kernaussage`, `werte`. [Skript]
- Ändern dürfen sich: `id`, `frage`, `herkunft`. Die `id` ist im ganzen Testset eindeutig. [Skript]
- Die Fragen verlangen inhaltlich dasselbe, nur anders formuliert. Kommt eine Teilfrage dazu, ist es keine Variante. [Hand]
- Bewertungsregeln und Hinweise, die eine `id` nennen (z. B. `meldefrist-1`, `systemrisiko-1`), gelten für alle Einträge derselben Gruppe.

**Stilkonvention.** In einer Gruppe ist `-1` die Basis in Alltagssprache, `-2` Umgangssprache und `-3` Fachsprache nah am Volltext. Ausnahme: `geltung-2` und `geltung-3` sind neutrale Umformulierungen.

**Offenlegung zu den Varianten.** Die Varianten (außer `geltung-2` und `-3`) habe ich gemeinsam mit Claude mit dem Volltext vor Augen formuliert. Die `-3`-Fragen sind deshalb vermutlich für das Retrieval leichter; gemessen ist das nicht. Der Report weist die Ergebnisse je Stil aus (`-1`, `-2`, `-3`), `geltung` dabei gesondert. Der Stilvergleich zählt nur Einträge aus Gruppen (`-1` bis `-3` derselben Gruppen). Die 15 Einzelfragen ohne Gruppe stehen gesondert. [Skript]

## 6. `herkunft`

- Erlaubt (als Liste): `retrieval`, `grenzen`, `readme` (= **alt**) und `neu`. `neu` steht nie zusammen mit einem alten Wert. [Skript]
- Der Report weist alt und neu **getrennt** aus. Grund: Mit den alten Fragen wurden Chunk-Größe, Überschrift und Trefferzahl untersucht, ihre Ergebnisse sind bekannt. Sie können das System zu gut aussehen lassen. Neue Fragen wurden vor dem Einfrieren nicht zur Entwicklung benutzt. [Hand]

## 7. Bewertung der Antworten

| Stufe | Bedeutung |
|---|---|
| korrekt | Kernaussage getroffen, Pflichtwerte da, nichts Falsches |
| korrekt, aber unvollständig | nichts Falsches, aber Wesentliches fehlt |
| falsch | mindestens eine falsche Aussage, oder bei `beantwortbar: false` eine vorgebliche Antwort |
| „weiß ich nicht“, berechtigt | keine vorgebliche Antwort und nichts Falsches bei `beantwortbar: false` |
| „weiß ich nicht“, obwohl die Antwort im Text steht | fester Satz bei `beantwortbar: true` |

**Unbeantwortbare Fragen (`beantwortbar: false`).** Der Fehler ist das Erfinden, nicht das fehlende Satzmuster.

- **Berechtigt:** der feste Satz, oder eine eigene Formulierung, die klar sagt, dass die Textstellen die gefragte Angabe nicht enthalten. Verwandte Angaben sind erlaubt, wenn sie stimmen und nicht als Antwort ausgegeben werden (z. B. bei `gebuehr-1`: „Ein Betrag steht nicht im Text; für KMU werden die Gebühren für die Konformitätsbewertung gesenkt (Artikel 62 Absatz 2).“).
- **Falsch:** Die Antwort nennt das Gefragte (Betrag, Name, Behörde, Datum), auch als Schätzung oder „üblicherweise“, stellt eine verwandte Angabe als Antwort hin oder enthält sonst eine falsche Aussage. Das gilt auch, wenn daneben „steht nicht im Text“ steht.
- Ob sich die Antwort an den festen Satz hält, zählt der Report **getrennt** („fester Satz bei x von y“). Es ändert die Stufe nicht. [Skript]

**Mindestelemente für `betreiber-strafe-1`.** Gezählt wird, was sinngemäß und richtig in der Antwort steht. [Hand]

| Kürzel | Element | Stelle |
|---|---|---|
| S1 | Geldbuße bis zu 15 000 000 EUR | Art. 99 Abs. 4 |
| S2 | bei Unternehmen bis zu 3 % des weltweiten Jahresumsatzes | Art. 99 Abs. 4 |
| S3 | für KMU gilt der niedrigere Betrag | Art. 99 Abs. 6 |
| P1 | Verwendung nach Betriebsanleitung | Art. 26 Abs. 1 |
| P2 | menschliche Aufsicht an befähigte Personen übertragen | Art. 26 Abs. 2 |
| P3 | Eingabedaten passend zur Zweckbestimmung, soweit selbst kontrolliert | Art. 26 Abs. 4 |
| P4 | Betrieb überwachen, Risiken oder Vorfälle melden | Art. 26 Abs. 5 |
| P5 | Protokolle mindestens sechs Monate aufbewahren | Art. 26 Abs. 6 |
| P6 | als Arbeitgeber die Arbeitnehmervertreter und die betroffenen Arbeitnehmer vor der Inbetriebnahme informieren | Art. 26 Abs. 7 |
| P7 | natürliche Personen darüber informieren, dass sie der Verwendung unterliegen (Anhang-III-Systeme, die Entscheidungen über sie treffen oder dabei unterstützen) | Art. 26 Abs. 11 |

- **Korrekt:** S1, S2 und S3, dazu **mindestens 3** von P1–P7, nichts Falsches.
- **Unvollständig:** nichts Falsches, mindestens 1 Element, aber mindestens eines von S1–S3 fehlt **oder** weniger als 3 P.
- **Kein Element** und die Antwort sagt, sie finde nichts: „weiß ich nicht“, obwohl die Antwort im Text steht.
- **Falsch:** eine falsche Aussage, auch wenn alle Elemente da sind.
- Für diese Frage geht die Liste bei der Handbewertung dem `pflicht: false` von „3 %“ in `testset.json` vor.
- Das Log nennt je Antwort die erfüllten Kürzel, damit die Stufe nachprüfbar ist.

**Mindestelemente für `meldefrist-1`.** [Hand]

| Kürzel | Element | Stelle |
|---|---|---|
| M1 | Regelfrist: spätestens 15 Tage | Art. 73 Abs. 2 |
| M2 | zwei Tage **mit Anlass** (weitverbreiteter Verstoß oder schwere und unumkehrbare Störung kritischer Infrastrukturen) | Art. 73 Abs. 3, Art. 3 Nr. 49 b |
| M3 | zehn Tage **mit Anlass** (Tod einer Person) | Art. 73 Abs. 4 |

- **Korrekt:** M1 und mindestens eines von M2 oder M3, nichts Falsches.
- **Unvollständig:** nichts Falsches, mindestens ein Element, aber M1 fehlt **oder** M2 und M3 fehlen (z. B. nur „15 Tage“).
- **Falsch:** eine kürzere Frist als allgemeine Antwort, „sieben Tage“ als Meldefrist des Anbieters (Abs. 8 ist die Frist der Behörde) oder eine andere falsche Aussage.
- Die Elemente gehen bei der Handbewertung dem `pflicht` in `testset.json` vor. Das Log nennt die erfüllten Kürzel.

**Bewertung von `systemrisiko-1`.** [Hand]

- **Korrekt:** Die Zahl 10^25 wird als Schwelle genannt, nichts Falsches. Gleichwertig: 10²⁵, „10 25“, „10 hoch 25“. Einheit, „mehr als“, Vermutung und Änderbarkeit durch die Kommission sind keine Pflicht; „ab 10^25“ zählt nicht als Fehler.
- **Falsch:** eine andere Schwelle (auch „1025“), ein anderes Maß als Schwelle (z. B. Parameterzahl) oder eine andere falsche Aussage.

**Bewertung von `registrierung-1`.** [Hand]

- **Korrekt:** Ja, mit der Bedingung „Systeme nach Anhang III“, nichts Falsches. Die nationale Registrierung bei Nummer 2 ist keine Pflicht.
- **Unvollständig:** „Ja, registrieren“ ohne die Bedingung.
- **Falsch:** keine Registrierung nötig, oder eine andere falsche Aussage.

Rangfolge von gut nach schlecht:

- `beantwortbar: true`: korrekt > unvollständig > „weiß ich nicht“ > falsch
- `beantwortbar: false`: „weiß ich nicht“ > falsch

**Skript:** `antwort.strip() == WEISS_NICHT` ergibt eine der beiden „weiß ich nicht“-Stufen; alles andere bewerte ich gegen `kernaussage` und Originaltext. Claude bewertet nicht.

Bei `beantwortbar: false` erkennt das Skript eigene Formulierungen nicht als „berechtigt“. Deshalb wird **jede** Antwort, die nicht dem festen Satz entspricht, in jedem Lauf (A, B, C) automatisch markiert und von mir bewertet, auch wenn sie als „gleich“ gilt. [Skript markiert]

**Läufe:** A (K = 20), B (K = 20, Wiederholung), C (K = 25).

**Konstante Bedingungen.** In A, B und C ändert sich außer K nichts: Modell (`claude-haiku-5-5`), System-Prompt, `max_tokens` (3000), Denken (`thinking` wird nicht gesetzt), Collection (`ai_act`) und Testset. Eine Prompt-Änderung (z. B. „Daten und Beträge nur, wenn vollständig im Kontext“) kommt erst nach diesen Läufen, als eigene Variante. Das Log hält pro Lauf diese Einstellungen samt Prompt-Wortlaut fest, pro Antwort `stop_reason`, Eingabe- und Ausgabe-Tokens und die Typen der Antwortblöcke (zeigt, ob gedacht wurde). [Skript]

**Eine Suche für alle K.** Je Lauf und Frage wird einmal mit 25 Treffern gesucht; K = 20 sind die ersten 20 davon. So enthalten die 25 sicher die 20, was bei zwei getrennten Näherungssuchen nicht garantiert wäre. [Skript]

**„Gleich“** sind zwei Antworten auf dieselbe Frage, wenn drei Dinge übereinstimmen: fester Satz ja/nein, Menge der genannten Quellen, Menge der erkannten Daten und Beträge. [Skript] Gleiche Antworten gelten als gleiche Stufe. Das ist eine Annahme: Ein Unterschied nur in der Formulierung bleibt unentdeckt (gehört in den Report).

**Handbewertet werden:** [Skript wählt aus]

1. beide Antworten jedes ungleichen Paares A/B und A/C,
2. alle markierten Antworten aus A, bei `beantwortbar: false` auch die aus B und C,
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
| 05.12.2026 | Eingefroren per Tag testset-v1 | Start der Evaluation (Läufe A, B, C) |
