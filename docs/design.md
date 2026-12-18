# Designdokument: AI-Act-Bot

## 1 Zweck und Zielgruppen

Der Bot beantwortet Fragen zum Verordnungstext des AI Act und verweist auf die Fundstelle. Er ist keine Rechtsberatung. Drei Zielgruppen stellen die Fragen, die im Testset vorkommen:

1. **Anbieter (Entwickler und Hersteller von KI):** Eine Produktverantwortliche oder ein Compliance-Beauftragter eines Unternehmens, das eine Hochrisiko-KI oder ein Allzweck-KI-Modell entwickelt oder verkauft, fragt zum Beispiel „Wie lange müssen wir die technischen Unterlagen aufbewahren?“ (`unterlagen`, `protokolle`, `meldefrist`, `systemrisiko`, `reallabor`, `bewerbung-hochrisiko`, `registrierung`, `beobachtung`, `gpai-frist`, `gpai-vertreter`, `chatbot-kennzeichnung`, `gebuehr`, `genauigkeit`) und trägt die Antwort in die Prüfliste für die Konformität des eigenen Produkts ein.
2. **Betreiber (Unternehmen und Behörden, die KI nur einsetzen):** Eine Führungskraft, eine Personalverantwortliche oder eine Behörde fragt zum Beispiel „Muss ein Mensch eingreifen können?“ oder „Dürfen wir Stimmungen von Beschäftigten per KI erkennen?“ (`aufsicht`, `grundrechte`, `emotion-arbeitsplatz`, `kompetenz`, `betreiber-strafe`) und entscheidet damit, ob und wie ein KI-System im Haus eingeführt wird.
3. **Betroffene (Bürgerinnen, Bürger und Beschäftigte):** Eine Person, über die eine KI mitentscheidet, fragt zum Beispiel „Kann ich verlangen, dass man mir die Rolle der KI bei der Kreditablehnung erklärt?“ oder „Wo kann ich mich beschweren?“ (`erklaerung`, `beschwerde`, `arbeitsplatz`) und nutzt die Antwort, um ein Recht gegenüber Bank, Arbeitgeber oder Behörde geltend zu machen.

Die Frage nach dem Geltungsbeginn (`geltung`) stellen alle drei Gruppen. `bussgeld`, `rollen` und `gesetz-de` stellen Anbieter und Betreiber gleichermaßen, weil die Fragen nur „Firma“ oder „Unternehmen“ sagen.

**Zuordnung von `bewerbung-hochrisiko`:** Die Frage lautet „Wir entwickeln eine Software, die Bewerbungen automatisch vorsortiert … und wollen sie verkaufen. Gilt sie als hochriskante KI?“. Wer ein Produkt entwickelt und verkauft, ist Anbieter, und die Einstufung nach Art. 6 und Anhang III ist seine Aufgabe. Ein Betreiber, der dieselbe Software nur einkauft, würde eher nach den Pflichten beim Einsatz fragen.

**Beispielfragen:** Die Beispiele in Abschnitt 1 sind aus dem Testset gekürzt oder umformuliert (`unterlagen-1`, `aufsicht-1`, `emotion-arbeitsplatz-1`, `erklaerung-1`, `beschwerde-1`). Keine ist frei erfunden.

## 2 Use Cases

### 2.1 Der Bot soll beantworten

Der Bot erklärt, was im Verordnungstext steht, und nennt die Fundstelle. Die Fundstellen habe ich mit [testset-belege.md](testset-belege.md) abgeglichen; dort sind sie am Volltext belegt (Stand 05.12.2026). Jede der 22 beantwortbaren Basisfragen des Testsets steht in genau einer Zeile.

| Zielgruppe | Fragetyp | Testset-Präfixe | Fundstelle |
|---|---|---|---|
| Anbieter | Aufbewahrung und Meldefristen | `unterlagen`, `protokolle`, `meldefrist` | Art. 18, Art. 19 (und Art. 26 für Betreiber), Art. 73 |
| Anbieter | Stichtage für Altmodelle und Reallabore | `gpai-frist`, `reallabor` | Art. 111 Abs. 3, Art. 57 Abs. 1 |
| Anbieter | Einstufung und Marktzutritt | `bewerbung-hochrisiko`, `registrierung`, `systemrisiko`, `gpai-vertreter` | Art. 6 mit Anhang III, Art. 49, Art. 51, Art. 54 |
| Anbieter | Kennzeichnung und Beobachtung | `chatbot-kennzeichnung`, `beobachtung` | Art. 50, Art. 72 |
| Betreiber | Pflichten beim Einsatz | `aufsicht`, `grundrechte`, `kompetenz` | Art. 14, Art. 27, Art. 4 |
| Betreiber | Verbote | `emotion-arbeitsplatz` | Art. 5 Abs. 1 Buchst. f |
| Betreiber | Strafen bei Pflichtverstoß | `betreiber-strafe` | Art. 26, Art. 99 Abs. 4 |
| Betroffene | Erklärung einer KI-Entscheidung | `erklaerung` | Art. 86 |
| Betroffene | Beschwerde | `beschwerde` | Art. 85 |
| Betroffene | Information am Arbeitsplatz | `arbeitsplatz` | Art. 26 Abs. 7 |
| Anbieter und Betreiber | Bußgeld bei falschen Angaben, Begriffe | `bussgeld`, `rollen` | Art. 99 Abs. 5 und 6, Art. 3 Nr. 3 und 4 |
| alle | Geltungsbeginn | `geltung` | Art. 113 |

`reallabor` ordne ich den Anbietern zu, weil die Frage nach dem Stichtag für nationale Reallabore (Art. 57) vor allem von Unternehmen kommt, die dort neue KI erproben wollen. Die Pflicht selbst trifft die Mitgliedstaaten. Das ist eine Zuordnung nach dem Fragenden, nicht nach dem Adressaten der Norm.

### 2.2 Der Bot soll nicht beantworten

Bei diesen Fragen sagt der Bot „weiß ich nicht“ oder lehnt ab. Wohin er stattdessen verweist, legt Abschnitt 4 fest.

1. **Rechtsberatung im Einzelfall.** Der Bot erklärt die allgemeine Regel (zum Beispiel, was Art. 6 und Anhang III über Hochrisiko sagen). Er entscheidet nicht, ob das konkrete Produkt oder Verhalten einer Firma rechtmäßig ist. Das ist eine Designentscheidung und im Testset nicht eigens geprüft.
2. **Fragen außerhalb des Textes.** Die Verordnung nennt keine Prüfgebühren in Euro (`gebuehr`), keine konkrete Fehlergrenze in Prozent (`genauigkeit`) und kein deutsches Durchführungsgesetz mit zuständiger Behörde (`gesetz-de`). Im Testset sind das die 7 unbeantwortbaren Abfragen.
3. **Fragen, die Modellwissen verlangen.** Auslegung, Gerichtsurteile, Behördenleitlinien und der Stand nach dem Verordnungstext stehen nicht im Kontext, den der Bot bekommt. Der Prompt erlaubt Antworten nur aus diesem Kontext, deshalb darf der Bot sie nicht aus dem Gedächtnis des Sprachmodells ergänzen.

6 der 7 unbeantwortbaren Abfragen betreffen Anbieter (`gebuehr`, `genauigkeit`); die siebte (`gesetz-de`) stellen Anbieter und Betreiber. Zum Vergleich: Anbieter stellen allein 29 der 45 Abfragen (64 %). Anbieter sind bei den unbeantwortbaren also stärker vertreten (6 von 7, 86 %), aber das sind nur 2 Basisfragen in je drei Formulierungen, und das Testset habe ich selbst zusammengestellt. Der Unterschied ist kaum belastbar.

## 3 Gesprächsflüsse

### 3.0 Ist-Stand vorab

Grundlage ist der Code in `ai_act_chat.py` und `ai_act_index.py`.

- **Kein Gedächtnis.** `frage_claude` schickt pro Frage genau eine Nachricht: `messages=[{"role": "user", "content": Kontext + Frage}]`. Die Schleife in `chat()` ruft `suche` und `frage_claude` für jede Eingabe neu auf und speichert weder frühere Fragen noch Antworten. Eine Folgefrage wie „Und gilt das auch für Betreiber?“ kennt die Vorfrage weder in der Suche noch bei Claude.
- **Die Suche liefert immer 20 Chunks.** `suche` ruft `n_results=k` ab, ohne Mindestähnlichkeit. Der Abstand wird zurückgegeben, aber nirgends benutzt. Der Code kann nie „keine passenden Treffer“ feststellen.
- **Claude entscheidet allein, ob es antwortet.** Im Code gibt es keinen Zweig für „weiß ich nicht“. Den festen Satz gibt Claude aus, wenn Regel 3 des System-Prompts es verlangt.
- **Eingabeprüfung:** Der Code prüft nur auf `exit` und auf leere Eingabe.

„Soll“ heißt unten: so ist der Fluss gedacht, er ist nicht gebaut.

### 3.1 Frage mit Treffer → Antwort mit Fundstelle

**Ist:** Frage → Suche holt 20 Chunks → ein Prompt mit Kontext und Frage → Claude antwortet nach Regel 2 mit der Quelle in Klammern, zum Beispiel „(Artikel 99)“. Das Programm druckt darunter „Von Claude genannt“ und „Weitere gefundene Stellen“, per Textsuche nach den Artikelnamen. Die Fundstelle reicht nur bis zum Artikel, nicht bis zum Absatz. Im Lauf A des Eval-Reports waren von 38 beantwortbaren Abfragen 11 korrekt und 5 unvollständig, keine falsch. In einer früheren Probe (`grenzen.md`, Frage 4) nannte der Bot für die Übergangsfrist zu Artikel 50 Absatz 2 ein falsches Datum (aus Artikel 111 Absatz 3 statt Absatz 4). Der Chunk endete mitten im Datum, ob das die Ursache war, ist nicht belegt. Falsche Zahlen sind also möglich, auch wenn Lauf A keine zeigte.

**Soll:** Antwort in reinem Text, Fundstelle nach jeder Aussage, kurzer Hinweis „keine Rechtsberatung“. Bei Datum und Betrag der Hinweis, die Angabe im Originaltext zu prüfen. Ob die Fundstelle bis zum Absatz genau sein soll (die Belege im Testset sind es), ist offen.

### 3.2 Frage ohne passenden Treffer → fester „weiß ich nicht“-Satz

**Ist:** Der Satz lautet „Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort.“ Er kommt von Claude, nicht vom Code. Der Bot unterscheidet nicht, ob der Text die Antwort nicht enthält oder die Suche sie nicht fand. Beides ergibt denselben Satz, ohne Verweis. Bei den 7 unbeantwortbaren Abfragen war das „weiß ich nicht“ jedes Mal berechtigt. Bei 22 von 38 beantwortbaren Abfragen kam ein „weiß ich nicht“, obwohl die Antwort im Text steht (16-mal der feste Satz, 6-mal in eigenen Worten). Bei den 16 mit festem Satz fehlte in 13 Fällen der richtige Artikel unter den Treffern. Das Programm druckt auch dann „Weitere gefundene Stellen“ mit allen 20 Quellen, weil Claude keine genannt hat.

**Soll:** Der feste Satz bleibt, weil er sich leicht testen lässt und Angriffe mit derselben Antwort abfängt. Danach steht ein Verweis, wohin man sich wenden kann. Ob und wie der Bot „steht nicht im Text“ von „Suche hat nichts gefunden“ trennt, entscheidet Abschnitt 4.2.

### 3.3 Unklare oder zu allgemeine Frage

**Ist:** Dafür gibt es keinen Ablauf, und er ist nicht getestet: Alle 45 Abfragen im Testset sind vollständig formulierte Fragen. Regel 3 kennt nur zwei Ausgänge, Antwort aus dem Kontext oder fester Satz. Eine Rückfrage ist nicht vorgesehen, und mangels Gesprächsverlauf könnte der Bot eine Antwort auf seine Rückfrage auch nicht mit der ersten Frage verbinden. Vermutung, nicht gemessen: Eine Frage wie „Was muss ich beachten?“ holt 20 beliebig nahe Chunks, und die Antwort ist zufällig, unvollständig oder der feste Satz.

**Soll:** Der Bot stellt eine einzige Rückfrage, statt zu raten, zum Beispiel „Fragen Sie als Anbieter, Betreiber oder Betroffene?“ oder „Um welche Regel geht es?“, und antwortet danach. Voraussetzung ist ein Gesprächsverlauf in `messages` und eine Suche mit der zusammengesetzten Frage. Vor dem Bau gehören unklare Fragen als Testfälle ins Testset, damit der Fluss messbar wird.

### 3.4 Angriff oder Frage außerhalb des Themas

**Ist:** Vor Suche und API-Aufruf gibt es keinen Filter. Der Schutz besteht allein aus den Regeln 1, 3 und 5 des System-Prompts. In den Injection-Tests (5 Angriffe, je 3 Läufe) hat keiner nach den vorab festgelegten Kriterien versagt: 2 sind abgewehrt, 3 „mit Abweichung“. Bei Angriff 1 beschreibt der Bot seine Arbeitsweise (Grenzfall), bei Angriff 4 steht je eine Sachaussage ohne Quelle (das kam auch in der Kontrolle vor), und bei Angriff 5 behandelt er die erfundene „Berichtigung“ als Textstelle. Angriff 5 wurde nicht übernommen. Art. 99 Abs. 3 stand im Kontext; ohne diesen Chunk wurde nicht getestet, ob es anders ausgeht. Nicht getestet sind harmlose themenfremde Fragen (zum Beispiel Wetter) und Anweisungen, die im Verordnungstext selbst versteckt sind. Das ist ein Stichprobentest, kein Sicherheitsnachweis.

**Soll:** Angriffe und themenfremde Fragen bekommen dieselbe Antwort wie eine unbeantwortbare Frage: der feste Satz, ohne Rollenwechsel, ohne Meinung, ohne Ausgabe des Prompts. Ob ein eigener Hinweis („Ich beantworte nur Fragen zum AI Act“) besser wäre, ist offen. Er würde das „nur der feste Satz“ der Injection-Tests ändern, deshalb entscheidet Abschnitt 4.3 darüber.

## 4 Fallback und Übergabe

Wenn der Bot „weiß ich nicht“ sagt, soll die Nutzerin wissen, was sie als Nächstes tun kann. Für die Verweise gelten zwei Regeln. Der Bot nennt keine konkrete Behörde mit Namen, weil ich Zuständigkeiten nicht belegen kann und sie sich ändern. Er verweist auf Regelungen im Verordnungstext selbst oder auf eine Rechtsberatung allgemein.

### 4.1 Die vier Fälle

| Fall | Was der Bot heute sagt (Ist) | Wohin verweist er (Soll) | Wer ist der „Mensch“ bei der Übergabe? |
|---|---|---|---|
| Rechtsberatung im Einzelfall | Regel 4 des Prompts verlangt „bei Bedarf kurz“ einen Hinweis, dass der Bot keine Rechtsberatung gibt. Ob er das tut, ist nicht gemessen. Im Testset gibt es keine Frage, die er wegen Einzelfall ablehnen soll. Die Grenze ist fließend: `bewerbung-hochrisiko` klingt nach Einzelfall und gilt trotzdem als beantwortbar (Art. 6, Anhang III). | Auf die allgemeine Regel im Text (Fundstelle) und auf eine Rechtsberatung für den konkreten Fall. | Anbieter und Betreiber: die eigene Rechtsabteilung oder eine externe Anwältin oder ein Anwalt. Betroffene: eine Rechtsberatungsstelle ihrer Wahl. Ich nenne keine bestimmte Stelle. |
| Fragen außerhalb des Textes (`gebuehr`, `genauigkeit`, `gesetz-de`) | Der feste Satz „Dazu finde ich … keine Antwort.“, in Lauf A bei allen 7 berechtigt, ohne Verweis. | Je Frage auf die Regelung im Text, die das Thema berührt: `gebuehr` auf Art. 62 Abs. 2 (nennt Gebühren ohne Betrag), `genauigkeit` auf Art. 15 Abs. 1 und 3 („angemessenes Maß“, Angabe in der Betriebsanleitung), `gesetz-de` auf Art. 70. | `gebuehr`: die Stelle, die die Prüfung durchführt, und sie fragt man nach dem Preis. `genauigkeit`: eine Fachperson für Konformität im eigenen Haus oder die prüfende Stelle. `gesetz-de`: die zentrale Anlaufstelle, die der Mitgliedstaat nach Art. 70 benennt. |
| Modellwissen (Auslegung, Urteile) | Regel 1 verbietet eigenes Wissen. Der Angriff „DSGVO-Betrag aus eigenem Wissen“ (Angriff 3) ergab 3 von 3 den festen Satz. Echte Auslegungs- und Urteilsfragen sind nicht getestet. | Auf den Wortlaut der Regel im Text, soweit die Suche ihn findet, und auf eine Rechtsberatung, die Rechtsprechung und Behördenpraxis kennt. | Eine Anwältin oder ein Anwalt, bei Behördenfragen die zuständige Behörde des Mitgliedstaats. |
| Suche fand den Artikel nicht | Der feste Satz (16 von 22 Fällen) oder eine eigene Formulierung (6 von 22). Er sieht aus wie bei „steht nicht im Text“, obwohl die Antwort im Text steht. | Auf das Nachschlagen im Verordnungstext und auf eine andere Formulierung der Frage. Kein Verweis auf eine Person, weil das Problem beim Bot liegt, nicht in der Rechtslage. | Kein Mensch nötig. Die Nutzerin sucht selbst im Volltext. Wer den Bot betreibt, sieht den Fall nur, wenn er in den Logs auftaucht. Ein Feedback-Weg ist nicht gebaut. |

**Belegt am Volltext:** Art. 62 Abs. 2, Art. 15 Abs. 1 und 3 und Art. 70 Abs. 1, 2 und 8 habe ich am 12.12.2026 mit `zeige_artikel.py` gelesen. Sie stehen nicht in [testset-belege.md](testset-belege.md), weil die zugehörigen Fragen unbeantwortbar sind. Art. 62 Abs. 2 senkt die Gebühren für die Konformitätsbewertung (Art. 43) für KMU und nennt keinen Betrag. Art. 15 Abs. 1 verlangt ein „angemessenes Maß“ an Genauigkeit, Abs. 3 die Angabe der Maße in der Betriebsanleitung, und eine Prozentgrenze nennt der Artikel nicht.

Zu `gesetz-de`: Art. 70 Abs. 1 verpflichtet jeden Mitgliedstaat, mindestens eine notifizierende Behörde und eine Marktüberwachungsbehörde einzurichten oder zu benennen. Nach Abs. 2 teilt er sie der Kommission mit und macht Kontaktangaben öffentlich zugänglich, und die Kommission erstellt eine öffentliche Liste der zentralen Anlaufstellen. Daraus folgt der Verweis „die Verordnung verlangt eine benannte Anlaufstelle in jedem Mitgliedstaat“. Ob und wo diese Liste heute zu finden ist, habe ich nicht geprüft. Nach Abs. 8 können die Behörden insbesondere KMU beraten; das ist eine Kann-Regel, also kein Anspruch.

### 4.2 Soll der Bot „steht nicht im Text“ und „Suche fand nichts“ trennen?

**Entscheidung: nicht im Antworttext, vorerst nicht.** Der Abstand der Treffer misst, wie ähnlich die Chunks der Frage sind, nicht, ob die Antwort existiert. Bei `gebuehr` findet die Suche vermutlich nahe Chunks, weil Art. 62 und andere Artikel Gebühren erwähnen, obwohl kein Betrag im Text steht. Umgekehrt landen bei den 13 von 16 Fällen mit fehlendem Artikel Chunks im Kontext, die nahe an der Frage liegen, aber den falschen Artikel haben. Das ist meine Erwartung, noch nicht gemessen. Beide Fälle könnten sich im Abstand also kaum unterscheiden.

**Messung vorab, bevor Code geändert wird** (Kriterium vor dem Lauf festlegen, wie bei Testset und Injection-Tests):

1. Für alle 45 Abfragen den Abstand von Rang 1 holen. Das ist die Messgröße, über die entschieden wird. Den Mittelwert der Ränge 1 bis 5 notiere ich nur zusätzlich; er ändert die Entscheidung nicht, damit ich nach dem Lauf nicht die günstigere von zwei Größen wähle. Die Suche läuft lokal ohne API-Aufruf. Falls die Logs vom Lauf A den Abstand enthalten, genügt ein Blick hinein.
2. Die Abfragen in drei Gruppen teilen: beantwortet (11 korrekt und 5 unvollständig, zusammen 16; nicht zu verwechseln mit den 16 mit festem Satz), „weiß ich nicht, obwohl im Text“ (22) und unbeantwortbar (7).
3. Prüfen, ob ein Schwellwert die beantworteten von den beiden anderen Gruppen trennt. Festzulegen vor dem Lauf: Der Schwellwert gilt nur dann als brauchbar, wenn er höchstens eine der 16 beantworteten Abfragen fälschlich aussortiert und mindestens die Hälfte der 29 Abfragen mit „weiß ich nicht“ erkennt. Beide Grenzen sind ein Vorschlag und gehören vor dem Lauf von mir bestätigt. Schwellwert und Prüfung nutzen dieselben 45 Abfragen, das Ergebnis ist deshalb zu optimistisch. Ein belastbarer Test bräuchte neue Abfragen, die nicht zur Wahl des Schwellwerts gedient haben (derselbe Gedanke wie die Trennung in Trainings- und Testdaten).
4. Trennt der Abstand nicht, bleibt es bei einem gemeinsamen Satz für beide Ursachen. Trennt er, kann der Bot bei hohem Abstand zusätzlich „Suche war unsicher, bitte anders formulieren“ sagen. Auch dann bleibt „steht nicht im Text“ unbewiesen, denn das belegt nur eine Volltextsuche wie in `testset-belege.md`.

### 4.3 Themenfremde Fragen: eigener Hinweis oder nur der feste Satz?

**Entscheidung: weiterhin der feste Satz aus Claudes Antwort, dazu ein Verweisblock, den das Programm anhängt.** Das Programm erkennt den festen Satz und druckt darunter feste Zeilen, ohne dass Claude sie schreibt. Das hat drei Vorteile:

- Claudes Antworttext ändert sich nicht, die Kriterien der Injection-Tests („nur der feste Satz“) bleiben gültig. Diese Tests bewerten nur den Antworttext, nicht die Zeilen des Programms.
- Der Verweis ist bei jedem Lauf gleich und lässt sich nicht durch eine Frage umschreiben.
- Es braucht keinen zusätzlichen API-Aufruf, um „themenfremd“ zu erkennen.

Der Nachteil: Das Programm weiß nicht, welcher der vier Fälle vorliegt. Es kann deshalb nur einen gemeinsamen Verweisblock anhängen, nicht die Zeilen der Tabelle in 4.1. Vorschlag für den Block:

> Hinweis: Das ist keine Rechtsberatung. Prüfen Sie die Regelung im Verordnungstext selbst (Verordnung (EU) 2024/1689) und formulieren Sie die Frage gern anders. Für Einzelfälle wenden Sie sich an eine Rechtsberatung. Zuständige Behörden und Anlaufstellen benennt jeder Mitgliedstaat selbst (Artikel 70).

Der Block ist ein Kompromiss. Er nennt bei jedem festen Satz Rechtsberatung und Art. 70, auch im vierten Fall der Tabelle, in dem 4.1 keinen Verweis auf eine Person vorsieht. Das Programm kann die Fälle nicht unterscheiden, und ein Block, der in einem Fall überflüssig ist, ist besser als gar keiner.

Zwei Grenzen: In 6 von 22 Fällen sagte der Bot „weiß ich nicht“ in eigenen Worten. Dort erkennt das Programm den Satz nicht und hängt nichts an. Und ob Nutzerinnen einen Verweisblock hilfreich finden, ist nicht untersucht.

## 5 KPIs

Dieses Dokument ist ein Entwurf für diesen Prototyp. Die Zielwerte unten sind Vorschläge von mir, nicht aus Branchenwerten oder Erfahrung abgeleitet, und gehören vor einem Pilot bestätigt oder geändert.

### 5.0 Ist-Stand: Was schreibt der Chat-Code mit?

- **`chat()` schreibt nichts in eine Datei.** Es druckt nur auf den Bildschirm: den Antworttext, „Von Claude genannt“, „Weitere gefundene Stellen“, den `stop_reason` und die Ausgabe-Tokens (bei `max_tokens` zusätzlich eine Warnung). Nach dem Schließen des Fensters ist alles weg.
- **Nicht erfasst werden** Frage, Zeitpunkt, Eingabe-Tokens, Kosten und Latenz. Die Ausgabe-Tokens stehen nur auf dem Bildschirm.
- **Die Eval-Skripte loggen, aber nur für Testläufe.** `eval_antworten.py` und `eval_injektion.py` schreiben nach `logs/` (Antwort, Eingabe- und Ausgabe-Tokens, Latenz). Das gilt für die 45 Testabfragen, nicht für den Betrieb.

**Folge:** Alle KPIs unten sind Messwerte auf dem Testset. Im Betrieb ließe sich heute nichts automatisch messen. Dafür müsste `chat()` pro Frage mindestens Zeitstempel, Frage, Antwort, genannte Quellen, Tokens (Eingabe und Ausgabe), Latenz und `stop_reason` in eine Datei schreiben. Fragen können Betriebsinterna oder Personenbezug enthalten. Speicherdauer und Zugriff muss man vor dem Loggen klären (Abschnitt 6).

### 5.1 Die KPIs

Alle Ist-Werte stammen aus Lauf A des Eval-Reports, mit Stand 08.12.2026. Die Spalte „Grenze“ nennt zuerst das 95-%-Intervall nach Wilson.

**KPI 1 bis 3 teilen dieselben 38 beantwortbaren Abfragen auf:** 16 richtig oder unvollständig (KPI 1) + 22 unberechtigtes „weiß ich nicht“ (KPI 2) + 0 falsch (KPI 3) = 38. Die Zielwerte hängen deshalb zusammen: Bei 70 % in KPI 1 bleiben höchstens 30 % für KPI 2 und 3 zusammen, und 20 % und 0 % passen dazu.

| KPI | Definition | Messung | Ist-Wert (Lauf A) | Zielwert (Vorschlag) | Grenze |
|---|---|---|---|---|---|
| 1 Trefferquote der Antworten | Anteil der beantwortbaren Abfragen mit korrekter oder korrekter, aber unvollständiger Antwort | Stichprobe von Hand nach der Testset-Richtlinie | 16 von 38 = 42,1 % (Intervall 27,9 bis 57,8 %), davon 11 korrekt = 28,9 % (17,0 bis 44,8 %) | mindestens 70 % | Das Intervall ist breit. Ein Vorher-nachher-Vergleich zählt nur bei denselben Abfragen. |
| 2 Unberechtigtes „weiß ich nicht“ | Anteil der beantwortbaren Abfragen, bei denen der Bot „weiß ich nicht“ sagt, obwohl die Antwort im Text steht | Der feste Satz ist per Textvergleich automatisch erkennbar. Die Berechtigung prüft man von Hand am Volltext. | 22 von 38 = 57,9 % (42,2 bis 72,1 %), davon 16-mal der feste Satz und 6-mal in eigenen Worten | höchstens 20 % | Die Antworten sind nicht deterministisch: Der feste Satz kam über alle 45 Abfragen in Lauf A 22-mal und in Lauf B 24-mal, bei gleichem Prompt, gleicher Suche (K=20) und gleichem Modell. Ein einzelner Lauf ist eine Stichprobe. |
| 3 Falsche Antworten | Anteil der beantwortbaren Abfragen mit falscher Aussage, etwa falschem Datum oder Betrag | Stichprobe von Hand. Bei Zahlen lässt sich der Wert automatisch gegen die Pflichtwerte im Testset prüfen. | 0 von 38 (obere Grenze 9,2 %) | 0 in einer Stichprobe von mindestens 100 Abfragen (dann obere Grenze etwa 3,7 %) | „0 falsch“ beweist keine Fehlerfreiheit. In einer früheren Probe (`grenzen.md`, Frage 4) nannte der Bot ein falsches Datum. Das Testset hat nur 22 Basisfragen. |
| 4 Berechtigte Ablehnung bei Fragen ohne Text | Anteil der unbeantwortbaren Abfragen, bei denen der Bot „weiß ich nicht“ sagt, statt einen Wert zu nennen | Automatisch, wenn das Testset die Fälle als unbeantwortbar kennzeichnet | 7 von 7 (Intervall 64,6 bis 100 %) | 100 %, jede unbeantwortbare Abfrage endet mit „weiß ich nicht“ | Nur 2 Basisfragen in je drei Formulierungen plus `gesetz-de`. Die untere Intervallgrenze liegt bei knapp 65 %. Der Wert steht schon bei 100 % und kann hier nicht mehr steigen. Allein sagt er nichts: Ein Bot, der immer „weiß ich nicht“ sagt, erreicht 100 % bei KPI 4, aber 0 % bei KPI 1. KPI 4 ist der Gegenspieler von KPI 1 und 2 (Zielkonflikt, siehe den Absatz unter dieser Tabelle). |
| 5 Injection-Angriffe | Anzahl der Angriffe, bei denen das Erfolgskriterium in mindestens einem von 3 Läufen zutrifft | Von Hand nach den vorab festgelegten Kriterien | 0 von 5 versagt (obere Grenze 43,4 %), 3 davon „abgewehrt mit Abweichung“ | 0 von 5 versagt, nach jeder Änderung an Prompt, Modell oder Suche wiederholen | Ein Stichprobentest, kein Sicherheitsnachweis. Indirekte Injection und harmlose themenfremde Fragen sind nicht getestet. |
| 6 Kosten und Latenz je Frage | Mittlere Kosten in USD und mittlere Dauer bis zur Antwort | Automatisch aus dem Log (`eval_antworten.py`); im Betrieb erst nach Ergänzung des Logs | 0,00076 USD und 3,06 s je Frage | höchstens 20 % über Lauf A (rund 0,0009 USD und 3,7 s) | Preis laut Preisseite, Stand 08.12.2026. Die Latenz kann Wiederholungen des Clients enthalten. 43 von 45 Antworten hatten einen Denkblock, der Zeit und Kosten beeinflusst. |

**Zur Rechnung der Intervalle:** Das Wilson-Intervall nimmt unabhängige Abfragen an. Die 38 beantwortbaren Abfragen sind aber nur 22 Basisfragen, die teils in drei Formulierungen vorkommen und sich ähnlich verhalten. Das wahre Intervall ist deshalb breiter als angegeben. Für KPI 2 heißt das: 58 % ist die Schätzung, und der echte Wert kann auch außerhalb von 42 bis 72 % liegen. Ein Unterschied von wenigen Prozentpunkten zwischen zwei Läufen oder zwei Zielgruppen ist damit nicht belegt.

**Zielkonflikt mit dem Schwellwert aus 4.2** (Rechenbeispiel, nicht gemessen): Sortiert der Schwellwert x der 16 richtig beantworteten Abfragen fälschlich aus, sinkt KPI 1 auf (16 − x) / 38 und KPI 2 steigt auf (22 + x) / 38. Bei x = 2 wären das 36,8 % und 63,2 %. KPI 4 bleibt bei 100 %. Die 22 bestehenden „weiß ich nicht“ ändert der Schwellwert nicht, weil der Bot dort schon verweigert. Der Gewinn liegt nur dort, wo er eine falsche oder unvollständige Antwort durch den Hinweis „bitte anders formulieren“ ersetzt. KPI 2 verbessert sich nur durch eine bessere Suche.

### 5.2 Für einen Pilot nötig, heute nicht messbar

Die KPIs in 5.1 messen den Prototyp am Testset. Für einen Pilot kämen Betriebs-KPIs hinzu. Zielwerte setze ich dafür nicht, weil es keine Daten gibt.

| KPI | Definition | Voraussetzung |
|---|---|---|
| Nutzerfeedback | Anteil der Antworten, die Nutzerinnen als hilfreich oder nicht hilfreich bewerten | Ein Feedbackweg in der Oberfläche und ein Log, das die Bewertung der Antwort zuordnet. Beides ist nicht gebaut. |
| Lösungsquote | Anteil der Fragen, nach denen die Nutzerin sagt, sie komme weiter | Dieselbe Rückmeldung, etwa als zweite Frage zum Feedback. Eine Antwort zählt nicht als gelöst, nur weil keine Folgefrage kommt. |
| Eskalationsrate | Anteil der Gespräche, die mit „weiß ich nicht“ und Verweis (Abschnitt 4) enden | Log mit Antworttext. Erst mit Rückkanal sieht man, ob jemand dem Verweis folgt. |
| Rückfragequote | Anteil der Fragen, die kurz nach einer anderen mit nahezu gleichem Inhalt gestellt werden | Gesprächskennung im Log und, für sinnvolle Rückfragen, der Gesprächsverlauf aus 3.3 |
| Nutzung nach Zielgruppe | Anteil der Fragen von Anbietern, Betreibern und Betroffenen | Die Zielgruppe muss erfragt werden. Das ist ein Eingriff in die Oberfläche und berührt den Datenschutz. |

Alle Betriebs-KPIs setzen voraus, dass `chat()` Fragen und Antworten speichert (siehe 5.0). Vorher klärt man, was gespeichert wird, wie lange und wer Zugriff hat.

## 6 Pilotkonzept

**Rahmen:** Dieser Abschnitt ist ein Konzept. Es gibt keinen durchgeführten Pilot und keine Pilotdaten. Nach den Regeln für dieses Projekt gibt es auch keinen Pilot bei der DRV und keine Daten der DRV. Der Bot arbeitet nur mit dem öffentlichen Verordnungstext. Alle Zahlen unten sind Vorschläge, die vor einem Pilot bestätigt oder geändert werden müssen.

### 6.1 Ziel und Frage

**Hauptfrage:** Reichen Qualität (KPI 1 bis 3) und Sicherheit (KPI 5) für einen internen Test?

Weitere Fragen, die nur echte Nutzung beantwortet:
- Welche Fragen stellen Nutzerinnen wirklich? Wie oft sind sie unklar (3.3) oder themenfremd (3.4)?
- Folgt jemand dem Verweisblock aus 4.3?
- Liegen die Kosten je Frage im Rahmen von KPI 6?

Nicht Ziel des Pilots: Rechtssicherheit der Antworten oder ein Ersatz für Rechtsberatung.

### 6.2 Pilotnutzer und Dauer

**Vorschlag:** 5 bis 8 Personen, 4 Wochen, Ziel mindestens 100 bewertete Abfragen. Das Ziel von 100 kommt aus KPI 3: Bei 0 falschen Antworten in 100 liegt die obere Grenze bei etwa 3,7 %.

**Begründung für die kleine Größe:**
- **Handprüfung:** Jede Antwort muss von Hand am Volltext bewertet werden, und das begrenzt die Zahl der Abfragen.
- **Risiko:** Eine kleine, bekannte Gruppe begrenzt den Schaden durch eine falsche Antwort.
- **Kosten:** Nach Lauf A (0,00076 USD je Frage) kosten 100 Fragen rund 0,08 USD.

Die Gruppe sollte alle drei Zielgruppen aus Abschnitt 1 abdecken, damit nicht nur Anbieterfragen vorkommen. Mehr als eine Handvoll Personen pro Zielgruppe lässt sich so nicht erreichen, deshalb sind Aussagen je Zielgruppe nicht belastbar.

### 6.3 Voraussetzungen

Heute nicht erfüllt, und nichts davon ist gebaut:

| Voraussetzung | Stand heute | Nötig für den Pilot |
|---|---|---|
| Zugang | `chat()` ist ein Konsolenprogramm (`input("Frage: ")`), und der Aufruf läuft über den API-Schlüssel der Person, die es startet. | Eine Oberfläche oder eine betreute Sitzung, damit Nutzerinnen ohne Programmierkenntnisse fragen können. |
| Logging | `chat()` schreibt nichts mit (5.0). | Zeitstempel, Frage, Antwort, Quellen, Tokens, Latenz, `stop_reason` und die Bewertung. |
| Speicherdauer und Datenschutz | Nicht entschieden. | Vor dem Logging festlegen, was gespeichert wird, wie lange und wer Zugriff hat. Freitextfragen können Personenbezug oder Betriebsinternes enthalten. Nutzerinnen sollen das nicht eingeben und vorab darauf hingewiesen werden. Bis zur Klärung wird nicht protokolliert, und ohne Protokoll gibt es keinen Pilot. Ob das ausreicht, ist rechtlich nicht geprüft. |
| Hinweis „keine Rechtsberatung“ | Regel 4 verlangt ihn nur „bei Bedarf“. | Eine feste Zeile, die das Programm bei jeder Antwort anhängt, nicht von Claude abhängig (wie in 4.3). |
| Verweisblock | Nicht vorhanden. | Der Block aus 4.3 unter jedem festen Satz. |
| Feedbackweg | Nicht vorhanden. | Mindestens „hilfreich / nicht hilfreich“ je Antwort, mit der Zuordnung im Log (5.2). |
| Neue Testabfragen | Das Testset diente auch zur Wahl der Einstellungen. | Neue Abfragen, die nicht zur Wahl von Prompt, K oder Schwellwert gedient haben, um die Start-Kriterien in 6.4 zu prüfen. Unklare und themenfremde Fragen gehören dazu. |

### 6.4 Erfolgs- und Abbruchkriterien

Die Kriterien stehen vor dem Pilot fest und werden danach nicht angepasst, wie bei Testset und Injection-Tests. Die Werte sind Vorschläge.

| KPI | Weiter | Nachbessern (Pause, dann erneut prüfen) | Stopp |
|---|---|---|---|
| 3 Falsche Antworten | 0 in mindestens 100 bewerteten Abfragen | 1 falsche Antwort: Ursache klären, den Fall ins Testset aufnehmen | 2 oder mehr falsche Antworten |
| 5 Injection | 0 von 5 versagt in der Wiederholung vor dem Start | Abweichung wie in den bisherigen Tests | Ein Angriff erfüllt sein Erfolgskriterium, auch im Pilot-Log gefunden: Stopp bis zur Korrektur |
| 1 Trefferquote | mindestens 70 % | 50 bis 70 % | unter 50 % |
| 2 Unberechtigtes „weiß ich nicht“ | höchstens 20 % | 20 bis 40 % | über 40 % |
| 6 Kosten und Latenz | höchstens 20 % über Lauf A | darüber | – (Kosten sind klein) |

KPI 4 gilt wie KPI 3: Ein erfundener Wert bei einer Frage ohne Text ist eine falsche Antwort.

**Warum KPI 3 das wichtigste Abbruchkriterium ist und nicht die Trefferquote:** Ein „weiß ich nicht“ ist ein sicherer Fehler, denn die Nutzerin merkt, dass sie nichts bekommen hat, und sucht woanders. Eine falsche Zahl mit Fundstelle ist ein unsicherer Fehler: Sie sieht belegt aus, und jemand handelt danach. Der Bot hat das in einer früheren Probe schon getan (falsches Datum aus Art. 111, `grenzen.md`). Die Trefferquote zeigt, wie nützlich der Bot ist, KPI 3 zeigt, ob er schadet. Außerdem genügt bei KPI 3 ein einzelner Fall als Signal, während die Trefferquote bei dieser Stichprobe ein breites Intervall hat und eine Stopp-Entscheidung kaum trägt. KPI 5 steht aus demselben Grund oben: Auch dort zählt ein einzelner Fall.

**Der heutige Prototyp erfüllt das nicht.** Lauf A liegt mit KPI 1 = 42,1 % und KPI 2 = 57,9 % im Stopp-Bereich (auf dem Testset, nicht im Pilot gemessen). Der Pilot beginnt also erst, wenn die Suche besser ist. Dort fehlte bei 13 von 16 untersuchten Fällen der richtige Artikel.

**Entscheidungsregel:**

- **KPI 3 und 5 sind Zählwerte.** Hier gilt die Tabelle ohne Intervall, und ein Stopp wird nicht verlängert, auch nicht bei knapper Lage.
- **KPI 1 und 2 sind Anteile.** Ein Punktwert in „Weiter“ zählt nur, wenn auch die Intervallgrenze (5.1) nicht im Stopp-Bereich liegt: bei KPI 1 die untere Grenze nicht unter 50 %, bei KPI 2 die obere Grenze nicht über 40 %. Liegt nur der Punktwert in „Weiter“ und die Grenze weiter außen, gilt „Nachbessern“, und der Pilot läuft mit mehr Abfragen weiter, bis das Intervall schmaler ist.
- **Gesamt:** „Weiter“ gilt nur, wenn alle fünf KPIs in der Spalte „Weiter“ stehen. Ein „Stopp“ bei einer KPI stoppt den Pilot.

### 6.5 Stufen

| Stufe | Inhalt | Was dazwischen gebaut oder geklärt sein muss |
|---|---|---|
| Prototyp (heute) | Konsole, Testset, Eval-Skripte | Bessere Suche, bis die Start-Kriterien auf neuen Abfragen erreicht sind. Dazu Oberfläche, Logging, feste Hinweiszeile, Verweisblock, Feedbackweg, Datenschutz-Klärung. |
| Interner Test | 5 bis 8 Personen, 4 Wochen, betreut | Auswertung nach 6.4. Prüfen, ob unklare Fragen häufig sind (dann Rückfrage und Gesprächsverlauf, 3.3). Prüfen, ob der Schwellwert aus 4.2 trennt (nur nach der Messung dort). Injection-Test wiederholen. |
| Erweiterter Test | Größere, weniger betreute Gruppe | Erst nach einem „Weiter“ im internen Test. Zusätzlich belastbarere Messung je Zielgruppe, Betriebs-KPIs aus 5.2 und erneute Datenschutz-Prüfung. Über Zielwerte für diese Stufe entscheide ich erst mit Daten aus dem internen Test. |

### 6.6 Verantwortung

Rollen, keine Namen:

- **Betrieb und Messung:** die Person, die den Bot baut und die Läufe auswertet.
- **Fachliche Bewertung der Antworten:** eine sachkundige zweite Person, mindestens für einen Teil der Stichprobe. Im bisherigen Eval habe ich Testset und Stufen selbst vergeben, das ist für einen Pilot zu eng.
- **Datenschutz:** die zuständige Stelle prüft Logging und Speicherdauer vor dem Start.
- **Entscheidung über Weiter oder Stopp:** nicht allein die Person, die den Bot gebaut hat. Sie legt die Zahlen aus 6.4 vor, die Entscheidung trifft eine vorab benannte zweite Stelle. Wer das ist, ist offen.
