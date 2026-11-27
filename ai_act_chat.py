"""Einfacher RAG-Chat: Chunks aus dem Index suchen und Claude damit antworten lassen."""
import os
import re

import anthropic
from dotenv import load_dotenv

from ai_act_index import oeffne_index, suche

load_dotenv()  # liest die .env im aktuellen Ordner in die Umgebungsvariablen

MODELL = "claude-haiku-5-5"
COLLECTION = "ai_act"
K = 20  # so viele Chunks bekommt Claude als Kontext
MAX_TOKENS = 3000  # großzügig, damit Antworten nicht abgeschnitten werden

# Fester Satz für den Fall, dass der Kontext die Antwort nicht enthält
WEISS_NICHT = "Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort."

SYSTEM_PROMPT = f"""Du bist ein Assistent, der Fragen zum EU AI Act (Verordnung (EU) 2024/1689) beantwortet.

Regeln:
1. Antworte ausschließlich anhand der Textstellen im <kontext>. Nutze kein eigenes Wissen, auch wenn du die Antwort zu kennen glaubst.
2. Nenne nach jeder Aussage die Quelle in Klammern, genau so, wie sie in der Kontext-Überschrift steht, zum Beispiel (Artikel 5) oder (ANHANG III). Lass den Zusatz "Teil ..." weg.
3. Steht die Antwort nicht im Kontext, antworte nur mit diesem Satz und rate nicht: "{WEISS_NICHT}"
4. Antworte auf Deutsch und knapp. Du gibst keine Rechtsberatung; weise bei Bedarf kurz darauf hin.
5. Schreibe reinen Text ohne Markdown: keine Sternchen, keine Überschriften.
"""


def baue_kontext(treffer):
    """Formatiert die Treffer als nummerierten Kontext für Claude."""
    bloecke = []
    # start=1: Die Nummerierung für Claude beginnt bei [1], nicht bei [0]
    for nr, t in enumerate(treffer, start=1):
        bloecke.append(f"[{nr}] Quelle: {t['quelle']}, Teil {t['chunk_nr']}\n{t['text']}")
    # Blöcke durch eine Leerzeile trennen; die Tags zeigen, wo die Texte enden
    return "<kontext>\n" + "\n\n".join(bloecke) + "\n</kontext>"


def frage_claude(client, frage, treffer):
    """Schickt Frage und Kontext an Claude und gibt die Antwort zurück."""
    nachricht = f"{baue_kontext(treffer)}\n\nFrage: {frage}"
    return client.messages.create(
        model=MODELL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,  # die Regeln stehen getrennt von der Nutzer-Nachricht
        messages=[{"role": "user", "content": nachricht}],
    )


def antwort_text(antwort):
    """Gibt nur den Text der Antwort zurück (ohne Denkblöcke)."""
    # antwort.content ist eine Liste von Blöcken; nur Blöcke vom Typ "text" tragen Text.
    # Andere Typen (z. B. Denkblöcke) haben kein .text und werden übersprungen.
    return "".join(b.text for b in antwort.content if b.type == "text")


def quellen_der_antwort(text, treffer):
    """Teilt die gefundenen Quellen in 'von Claude genannt' und 'weitere'.

    Gibt (genannt, weitere) zurück, beides Listen ohne Doppelte, in Trefferreihenfolge.
    """
    # dict.fromkeys entfernt Doppelte und behält die Reihenfolge (Dicts merken sie sich)
    quellen = list(dict.fromkeys(t["quelle"] for t in treffer))
    # Eine Quelle gilt als genannt, wenn ihr Name als eigenständiger Ausdruck im Text steht.
    # \b ist eine Wortgrenze: So passt "Artikel 1" nicht in "Artikel 113" und
    # "ANHANG I" nicht in "ANHANG III". re.escape schützt Sonderzeichen im Namen.
    genannt = [q for q in quellen if re.search(rf"\b{re.escape(q)}\b", text)]
    weitere = [q for q in quellen if q not in genannt]
    return genannt, weitere


def chat():
    """Interaktive Schleife: Frage eintippen, Antwort lesen, 'exit' beendet."""
    # Den Key geben wir nie aus, wir prüfen nur, OB er da ist
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY fehlt: .env prüfen")

    modell, sammlung = oeffne_index(COLLECTION)  # einmal vor der Schleife
    client = anthropic.Anthropic()  # ebenfalls nur einmal

    while True:
        frage = input("Frage: ").strip()  # strip() entfernt Leerzeichen am Rand
        if frage == "exit":
            break
        if not frage:  # leere Eingabe: überspringen, Claude nicht aufrufen
            continue

        treffer = suche(modell, sammlung, frage, K)
        antwort = frage_claude(client, frage, treffer)  # ganzes Antwortobjekt behalten
        text = antwort_text(antwort)
        genannt, weitere = quellen_der_antwort(text, treffer)

        print()
        print(text)
        print()
        print("Von Claude genannt:", ", ".join(genannt) or "-")
        print("Weitere gefundene Stellen:", ", ".join(weitere) or "-")
        # Kontrollzeile für uns: warum und nach wie vielen Tokens Claude aufgehört hat
        print(f"[stop_reason: {antwort.stop_reason}, Ausgabe-Tokens: {antwort.usage.output_tokens}]")
        if antwort.stop_reason == "max_tokens":
            print("!!! ACHTUNG: Die Antwort wurde abgeschnitten (MAX_TOKENS erreicht). !!!")
        print()


if __name__ == "__main__":
    chat()
