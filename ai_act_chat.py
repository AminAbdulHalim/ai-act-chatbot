"""Einfacher RAG-Chat: Chunks aus dem Index suchen und Claude damit antworten lassen."""
import os

import anthropic
from dotenv import load_dotenv

from ai_act_index import oeffne_index, suche

load_dotenv()  # liest die .env im aktuellen Ordner in die Umgebungsvariablen

MODELL = "claude-haiku-5-5"
COLLECTION = "ai_act"
K = 20  # so viele Chunks bekommt Claude als Kontext
MAX_TOKENS = 1000  # großzügig, damit Antworten nicht abgeschnitten werden

# Fester Satz für den Fall, dass der Kontext die Antwort nicht enthält
WEISS_NICHT = "Dazu finde ich in den bereitgestellten Textstellen des EU AI Act keine Antwort."

SYSTEM_PROMPT = f"""Du bist ein Assistent, der Fragen zum EU AI Act (Verordnung (EU) 2024/1689) beantwortet.

Regeln:
1. Antworte ausschließlich anhand der Textstellen im <kontext>. Nutze kein eigenes Wissen, auch wenn du die Antwort zu kennen glaubst.
2. Nenne nach jeder Aussage die Quelle in Klammern, genau so, wie sie in der Kontext-Überschrift steht, zum Beispiel (Artikel 5) oder (ANHANG III). Lass den Zusatz "Teil ..." weg.
3. Steht die Antwort nicht im Kontext, antworte nur mit diesem Satz und rate nicht: "{WEISS_NICHT}"
4. Antworte auf Deutsch und knapp. Du gibst keine Rechtsberatung; weise bei Bedarf kurz darauf hin.
"""

# Drei Testfragen: gut gefunden, schwer zu finden (Artikel 14), unpassend
FRAGEN = [
    "Was darf man mit KI auf keinen Fall machen, zum Beispiel Leute manipulieren oder bewerten?",
    "Muss bei einer gefährlichen KI immer ein Mensch aufpassen und notfalls eingreifen können?",
    "Wie wird das Wetter morgen in Berlin?",
]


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


if __name__ == "__main__":
    # Den Key geben wir nie aus, wir prüfen nur, OB er da ist
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY fehlt: .env prüfen")

    modell, sammlung = oeffne_index(COLLECTION)  # einmal vor allen Fragen
    client = anthropic.Anthropic()  # ebenfalls nur einmal

    for frage in FRAGEN:
        treffer = suche(modell, sammlung, frage, K)
        antwort = frage_claude(client, frage, treffer)

        print("=" * 60)
        print("Frage:", frage)
        print("Blocktypen:", [b.type for b in antwort.content])
        print("Antwort:", antwort_text(antwort))
        print("Quellen (erste 5):", [t["quelle"] for t in treffer[:5]])
        print("stop_reason:", antwort.stop_reason)
        print("Tokens Eingabe:", antwort.usage.input_tokens)
