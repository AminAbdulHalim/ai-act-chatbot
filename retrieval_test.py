from ai_act_index import oeffne_index, suche

K = 50  # so viele Treffer holen wir pro Frage

# Diese Collections treten gegeneinander an (Chunk-Größe / Überlappung)
COLLECTIONS = ["ai_act", "ai_act_250_50", "ai_act_titel"]

# Stufen n, für die Hit@n ausgegeben wird (muss <= K sein)
STUFEN = (1, 5, 10, 20, 25, 50)

# Jede Testfrage: der Fragetext und die Liste der Quellen, die als richtig gelten
TESTFRAGEN = [
    {
        "frage": "Muss bei einer gefährlichen KI immer ein Mensch aufpassen und notfalls eingreifen können?",
        "erwartet": ["Artikel 14"],
    },
    {
        "frage": "Was darf man mit KI auf keinen Fall machen, zum Beispiel Leute manipulieren oder bewerten?",
        "erwartet": ["Artikel 5"],
    },
    {
        "frage": "Ab wann gilt meine KI-Anwendung als besonders riskant?",
        "erwartet": ["Artikel 6"],
    },
    {
        "frage": "Wie muss ich als Firma mit den Risiken meiner KI umgehen und sie im Blick behalten?",
        "erwartet": ["Artikel 9"],
    },
    {
        "frage": "Welche Anforderungen gelten für die Daten, mit denen eine KI trainiert wird?",
        "erwartet": ["Artikel 10"],
    },
    {
        "frage": "Muss ich dazusagen, dass ich mit einem Chatbot schreibe oder ein Bild von einer KI stammt?",
        "erwartet": ["Artikel 50"],
    },
    {
        "frage": "Müssen meine Mitarbeiter etwas über KI wissen, bevor sie damit arbeiten?",
        "erwartet": ["Artikel 4"],
    },
    {
        "frage": "Was müssen Firmen beachten, die große KI-Modelle wie ChatGPT anbieten?",
        "erwartet": ["Artikel 53"],
    },
    {
        "frage": "Wie teuer wird es, wenn ich mich nicht an die KI-Regeln halte?",
        "erwartet": ["Artikel 99"],
    },
    {
        "frage": "Ab wann muss ich mich an diese Verordnung halten?",
        "erwartet": ["Artikel 113"],
    },
]


def bester_rang(treffer, erwartet):
    """Gibt den besten (kleinsten) Rang eines erwarteten Artikels zurück.

    Gibt None zurück, wenn kein erwarteter Artikel in den Treffern vorkommt.
    """
    for t in treffer:  # Treffer sind nach Rang sortiert, der erste passende ist der beste
        if t["quelle"] in erwartet:
            return t["rang"]
    return None


def hit_at(raenge, n):
    """Zählt, bei wie vielen Fragen der Rang <= n ist. None zählt nie als Treffer."""
    anzahl = 0
    for rang in raenge:
        if rang is not None and rang <= n:  # zuerst auf None prüfen!
            anzahl += 1
    return anzahl


def werte_aus(modell, sammlung):
    """Fährt alle Testfragen gegen eine Collection: Tabelle, dann Hit@n für alle STUFEN."""
    raenge = []
    print(f"{'Nr':>2} | {'erwartet':<12} | {'Rang':>4} | bester Treffer")
    for nr, eintrag in enumerate(TESTFRAGEN, start=1):
        treffer = suche(modell, sammlung, eintrag["frage"], K)
        rang = bester_rang(treffer, eintrag["erwartet"])
        raenge.append(rang)

        rang_text = str(rang) if rang is not None else "-"
        erwartet_text = ", ".join(eintrag["erwartet"])
        print(f"{nr:>2} | {erwartet_text:<12} | {rang_text:>4} | {treffer[0]['quelle']}")

    gesamt = len(TESTFRAGEN)
    print()
    for n in STUFEN:
        print(f"Hit@{n}: {hit_at(raenge, n)} von {gesamt}")


if __name__ == "__main__":
    modell = None  # wird beim ersten oeffne_index-Aufruf geladen und dann wiederverwendet
    for name in COLLECTIONS:
        modell, sammlung = oeffne_index(name, modell)
        print(f"\n=== {name} ===")
        werte_aus(modell, sammlung)
