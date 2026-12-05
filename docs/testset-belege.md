# Belege zum Testset

Zusammen entworfen und am Volltext belegt (konsolidierte Fassung vom 27.07.2026). Der Bot und die Suche wurden dafür nicht benutzt.

**Stand** `belegt (Datum)`: mit dem genannten Befehl am Volltext nachvollzogen. `offen`: hier noch nicht belegt.
**Eigene Prüfung**: `x` heißt, ich habe den Eintrag selbst geprüft. Das ersetzt keinen Beleg in der Spalte „Stand“.

Befehle laufen im Projektordner mit aktivierter `.venv`.

## Je Testfrage

| id | Soll (Artikel/Absatz) | Wert | Befehl | Stand | Eigene Prüfung |
|---|---|---|---|---|---|
| aufsicht-1 | Art. 14 | – | `python zeige_artikel.py "Artikel 14"` | belegt (05.12.2026) | x |
| geltung-1, -2, -3 | Art. 113 | 2026-08-02 (Pflicht) und sechs weitere Daten | `python zeige_artikel.py "Artikel 113"` | belegt (05.12.2026) | x |
| gesetz-de-1 | ohne Antwort im Text (Art. 70: Mitgliedstaaten benennen die Behörden selbst) | kein Gesetz, keine deutsche Behörde | Schleife über alle Einheiten, siehe unten | belegt (05.12.2026) | x |
| bussgeld-1 | Art. 99 Abs. 5 | 7 500 000 EUR; 1 % | `python zeige_artikel.py "Artikel 99"` | belegt (03.12.2026) | x |
| bussgeld-1 | Art. 99 Abs. 6 (KMU) | niedrigerer Betrag | `python zeige_artikel.py "Artikel 99"` | belegt (05.12.2026) | x |
| rollen-1 | Art. 3 Nr. 3 und 4 | – | `python zeige_artikel.py "Artikel 3"` | belegt (05.12.2026) | x |
| arbeitsplatz-1 | Art. 26 Abs. 7 | – | `python zeige_artikel.py "Artikel 26"` | belegt (05.12.2026) | x |
| beschwerde-1 | Art. 85 | – | `python zeige_artikel.py "Artikel 85"` | belegt (05.12.2026) | x |
| reallabor-1 | Art. 57 Abs. 1 | 2027-08-02 | `python zeige_artikel.py "Artikel 57"` | belegt (03.12.2026) | x |
| gpai-vertreter-1 | Art. 54 Abs. 1; Ausnahme Abs. 6 | – | `python zeige_artikel.py "Artikel 54"` | belegt (05.12.2026) | x |
| protokolle-1 | Art. 19 Abs. 1 | sechs Monate | `python zeige_artikel.py "Artikel 19"` | belegt (03.12.2026) | x |
| protokolle-1 | Art. 26 Abs. 6 | sechs Monate | `python zeige_artikel.py "Artikel 26"` | belegt (03.12.2026) | x |
| gpai-frist-1 | Art. 111 Abs. 3 | 2027-08-02; 2025-08-02 | `python zeige_artikel.py "Artikel 111"` | belegt (03.12.2026) | x |
| betreiber-strafe-1 | Art. 99 Abs. 4 | 15 000 000 EUR; 3 % | `python zeige_artikel.py "Artikel 99"` | belegt (03.12.2026) | x |
| betreiber-strafe-1 | Art. 99 Abs. 6 (S3) | niedrigerer Betrag | `python zeige_artikel.py "Artikel 99"` | belegt (05.12.2026) | x |
| betreiber-strafe-1 | Art. 26 Abs. 1, 2, 4, 5, 7, 11 (P1–P4, P6, P7) | – | `python zeige_artikel.py "Artikel 26"` | belegt (05.12.2026) | x |
| betreiber-strafe-1 | Art. 26 Abs. 6 (P5) | sechs Monate | `python zeige_artikel.py "Artikel 26"` | belegt (03.12.2026) | x |
| gebuehr-1 | ohne Antwort im Text (Art. 62 Abs. 2 nennt Gebühren ohne Betrag) | kein Betrag | Schleife über alle Einheiten, siehe unten | belegt (05.12.2026) | x |
| meldefrist-1 | Art. 73 Abs. 2, 3 und 4; Art. 3 Nr. 49 b | 15 Tage (Pflicht); zehn Tage; zwei Tage | `python zeige_artikel.py "Artikel 73"` und `"Artikel 3"` | belegt (05.12.2026) | x |
| systemrisiko-1 | Art. 51 Abs. 2 (Schwelle, verweist auf Abs. 1 a), Abs. 1 a und b (Einstufung; b: Entscheidung der Kommission nach Anhang XIII), Abs. 3 (Änderbarkeit) | „10 25“ (Pflicht) | `python zeige_artikel.py "Artikel 51"` | belegt (05.12.2026) | x |
| kompetenz-1 | Art. 4 Abs. 1 und 2 | – | `python zeige_artikel.py "Artikel 4"` | belegt (05.12.2026) | x |
| chatbot-kennzeichnung-1 | Art. 50 Abs. 1 und 5 | – | `python zeige_artikel.py "Artikel 50"` | belegt (05.12.2026) | x |
| genauigkeit-1 | ohne Antwort im Text (Art. 15 Abs. 1 und 3: angemessenes Maß, Angabe in der Betriebsanleitung) | keine Fehlergrenze | `python zeige_artikel.py "Artikel 15"` und Schleife, siehe unten | belegt (05.12.2026) | x |
| emotion-arbeitsplatz-1 | Art. 5 Abs. 1 Buchst. f | – | `python zeige_artikel.py "Artikel 5"` | belegt (05.12.2026) | x |
| bewerbung-hochrisiko-1 | Art. 6 Abs. 2 und 3; Anhang III Nr. 4 a | – | `python zeige_artikel.py "Artikel 6"` und `"ANHANG III"` | belegt (05.12.2026) | x |
| grundrechte-1 | Art. 27 Abs. 1 und 3 | – | `python zeige_artikel.py "Artikel 27"` | belegt (05.12.2026) | x |
| registrierung-1 | Art. 49 Abs. 1 und 5 | – | `python zeige_artikel.py "Artikel 49"` | belegt (05.12.2026) | x |
| beobachtung-1 | Art. 72 Abs. 1 | – | `python zeige_artikel.py "Artikel 72"` | belegt (05.12.2026) | x |
| erklaerung-1 | Art. 86 Abs. 1 bis 3 | – | `python zeige_artikel.py "Artikel 86"` | belegt (05.12.2026) | x |
| unterlagen-1 | Art. 18 Abs. 1 Buchst. a (technische Dokumentation) | zehn Jahre (Pflicht) | `python zeige_artikel.py "Artikel 18"` | belegt (05.12.2026) | x |

## Gegenproben

- **`gebuehr-1` (05.12.2026):** PowerShell-Schleife, die `zeige_artikel.py` für Artikel 1–113 und Anhang I–XIV aufruft (127 gelesen, keiner fehlt, keiner ohne Text).
  - Gesucht: `Gebühr|Kosten|Entgelt|Vergütung` (ohne „gebührend“, „kostenlos“, „(un)entgeltlich“), auch mit zusammengezogenen Trennstrichen.
  - Fundstellen: Artikel 34, 50, 58, 62, 69, 75 und Anhang XIII.
  - Kein solches Wort steht höchstens 150 Zeichen von „EUR“, „Euro“ oder „€“ entfernt.
  - Gegentests: „7 500 000“ wird in Artikel 99 gefunden, Artikel 62 steht in der Fundliste, die Nähesuche findet in künstlichen Sätzen den Betrag davor und danach, den weit entfernten nicht.
  - Grenzen: nur Artikel und Anhänge, nur diese Wortstämme und Währungsangaben.
- **`bussgeld-1`:** „7 500 000“ steht nur in Artikel 99.
- **`betreiber-strafe-1`:** „15 000 000“ steht auch in Artikel 101 (anderer Adressat).
- **`protokolle-1`:** Die Frist steht in Artikel 19 (Anbieter) und 26 (Betreiber), deshalb `einer`.
- **`gesetz-de-1` (05.12.2026):** Schleife mit `zeige_artikel.py` über Artikel 1–113 und Anhang I–XIV (127 gelesen, keiner fehlt oder leer). Gesucht ohne Groß-/Kleinschreibung, Trennstriche zusammengezogen: `deutsch|Bundes(netzagentur|amt|ministerium|anstalt|beauftragt|republik|gesetz)|Durchführungsgesetz|KI-Marktüberwachungsgesetz|KI-MIG`. **0 Treffer.** Gegentests: Das Muster trifft in einem künstlichen Satz, und der gelesene Text von Artikel 70 enthält „Marktüberwachungsbehörde“. Grenzen: nur Artikel und Anhänge, nur diese Wörter; ob es außerhalb der Verordnung ein deutsches Gesetz gibt, ist damit nicht geprüft.
- **`genauigkeit-1` (05.12.2026):** Schleife über alle 127 Einheiten. `Genauigkeit|Fehler|fehlerhaft` höchstens 150 Zeichen von `%`, „Prozent“ oder „v. H.“: **0 Treffer**. Kontrolle mit derselben Logik und dem Muster `Geldbuß`: Treffer in Artikel 99 (7) und 101 (1). Grenzen: nur Artikel und Anhänge; eine Grenze ohne diese Zeichen oder Wörter würde nicht gefunden.
- **`kompetenz-1`:** Dass kein Zertifikat genannt wird, gilt für Artikel 4; andere Artikel wurden dafür nicht durchsucht. Die Einheit „Artikel 4“ im Index enthält auch Artikel 4a.
- **Thema schon früher benutzt:** Zu Artikel 4 und 50 gibt es Fragen in `retrieval_test.py`. `kompetenz-1` und `chatbot-kennzeichnung-1` sind neu formuliert und als `neu` geführt, thematisch aber nicht unbekannt.
- **Thema schon früher benutzt:** Auch zu Artikel 5 und 6 gibt es Fragen in `retrieval_test.py`. `emotion-arbeitsplatz-1` und `bewerbung-hochrisiko-1` haben neue Blickwinkel, die Themen sind nicht unbekannt.
- **Varianten:** Einträge derselben `gruppe` haben dasselbe Soll. Die Belegzeile der Basisfrage gilt für die ganze Gruppe.
- **`unterlagen-1` (05.12.2026):** Suche nach „zehn Jahre“ und „10 Jahre“ in allen 127 Einheiten: Artikel 18, 22, 23, 47 und 54. Nur Artikel 18 beantwortet, wie lange der **Anbieter** eines Hochrisiko-KI-Systems die technische Dokumentation bereithält. Artikel 22 betrifft den Bevollmächtigten, Artikel 23 den Einführer (andere Unterlagen), Artikel 47 die EU-Konformitätserklärung („10 Jahren“), Artikel 54 KI-Modelle. `erwartet` bleibt deshalb bei Artikel 18. Volltext: „zehn Jahren“, der Teilstring „zehn Jahre“ trifft.
