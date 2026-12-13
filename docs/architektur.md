# Architektur

Der Bot hat zwei Abläufe: Das Indexieren läuft einmal und füllt `chroma_db`, das Beantworten läuft bei jeder Frage und liest daraus. PDF, Embedding-Modell und Datenbank bleiben lokal, an die Anthropic API gehen nur System-Prompt, die 20 gefundenen Chunks und die Frage.

```mermaid
flowchart TD
    PDF["PDF: AI Act<br/>(daten/CELEX_02024R1689...pdf)"]
    EM{{"Embedding-Modell, lokal<br/>(paraphrase-multilingual-MiniLM-L12-v2)"}}
    DB[("chroma_db<br/>Collection ai_act")]
    FRAGE(["Frage der Nutzerin"])
    API["Anthropic API<br/>(claude-haiku-5-5)"]

    subgraph IDX["Indexieren (einmal)"]
        I1["PDF lesen<br/>(lade_text)"]
        I2["Text bereinigen<br/>(bereinige)"]
        I3["In Artikel und Anhänge zerlegen<br/>(zerlege_in_einheiten)"]
        I4["In Chunks schneiden<br/>(zerlege_einheiten, Größe 400, Überlappung 80)"]
        I5["Chunks einbetten<br/>(modell.encode, batch_size=32)<br/>Überschrift davor nur mit --mit-titel (Standard: aus)"]
        I6["Speichern<br/>(sammlung.add, Abstandsmaß cosine)"]
        I1 --> I2 --> I3 --> I4 --> I5 --> I6
    end

    subgraph ANT["Beantworten (pro Frage)"]
        B1["Frage einbetten<br/>(modell.encode)"]
        B2["Ähnlichste Chunks suchen<br/>(sammlung.query, k=20)"]
        B3["Kontext und Frage zusammenbauen<br/>(baue_kontext)"]
        B4["Claude fragen<br/>(frage_claude, max_tokens=3000)<br/>pro Frage eine Nachricht, kein Gedächtnis"]
        B5["Antwort auswerten<br/>(antwort_text, quellen_der_antwort)<br/>Quellen per Textsuche (re.search), nicht von Claude"]
        B6["Ausgeben<br/>(print in chat)"]
        B1 --> B2 --> B3 --> B4 --> B5 --> B6
    end

    PDF --> I1
    FRAGE --> B1
    I6 -- schreibt --> DB
    DB -- liest --> B2
    EM -. dasselbe Modell .-> I5
    EM -. dasselbe Modell .-> B1
    B4 == "System-Prompt, 20 Chunks, Frage" ==> API
    API == Antwort ==> B4

    classDef lokal fill:#e3f2e1,stroke:#2e7d32,color:#000
    classDef extern fill:#ffe0b2,stroke:#e65100,stroke-width:3px,color:#000
    classDef modell fill:#e1d5f5,stroke:#5e35b1,stroke-width:3px,color:#000

    class PDF,DB,FRAGE,I1,I2,I3,I4,I5,I6,B1,B2,B3,B5,B6 lokal
    class B4,API extern
    class EM modell
```

Der Bot hat kein Gesprächsgedächtnis: Jede Frage geht als einzelne Nachricht an Claude, frühere Fragen und Antworten sind nicht dabei. Claude schreibt die Quellen in den Antworttext, aber die Aufteilung in „Von Claude genannt“ und „Weitere gefundene Stellen“ macht das Programm per Textsuche. Ob eine genannte Quelle die Aussage wirklich stützt, prüft es nicht.
