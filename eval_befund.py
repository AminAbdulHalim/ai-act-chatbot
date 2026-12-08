"""Beschreibt, warum der Bot in Lauf A bei beantwortbaren Fragen den festen Satz nennt.

Aufruf:  python eval_befund.py
         python eval_befund.py --selbsttest
Nur Beschreibung der vorhandenen Logs, keine API, keine Bewertung, keine Entscheidung.
"""
import json
import sys
from collections import Counter
from pathlib import Path

from eval_auswahl import lade_log

LOG_A = "logs/antworten-A-20261205-133926.jsonl"
LOG_RETRIEVAL = "logs/retrieval-20261205-131822.json"
K = 20  # Standard-Trefferzahl im Chatbot


def klassifiziere(rang, richtige_stelle_k, k=K):
    """Ordnet eine Frage ein: Was lag unter den ersten k Treffern im Kontext?

    rang: bester Rang des Soll-Artikels (None = nicht unter den 25 Treffern).
    richtige_stelle_k: True, False oder None (Maß gilt nicht, kein Pflichtwert).
    """
    artikel_da = rang is not None and rang <= k
    if richtige_stelle_k is True:
        return "Pflichtwert-Stelle im Kontext"
    if not artikel_da:
        return "Soll-Artikel fehlt im Kontext"
    if richtige_stelle_k is False:
        return "Artikel da, Pflichtwert-Chunk fehlt"
    return "Artikel da, kein Pflichtwert-Maß"


def main():
    _, antworten = lade_log(LOG_A)
    retrieval = {e["id"]: e for e in
                 json.loads(Path(LOG_RETRIEVAL).read_text(encoding="utf-8"))["ergebnisse"]}
    # beantwortbare Fragen, bei denen Lauf A den festen Satz nannte
    ids = [i for i, a in antworten.items() if a["fester_satz"] and retrieval[i]["beantwortbar"]]
    zaehler = Counter()
    print(f"Beantwortbare Fragen mit festem Satz in Lauf A: {len(ids)}\n")
    for id_ in ids:
        r = retrieval[id_]
        klasse = klassifiziere(r["rang"], r["richtige_stelle"][str(K)])
        zaehler[klasse] += 1
        print(f"{id_:<28} rang={str(r['rang']):<5} stelle@{K}={str(r['richtige_stelle'][str(K)]):<6} {klasse}")
    print()
    for klasse, n in zaehler.most_common():
        print(f"{n:>3}  {klasse}")


def selbsttest():
    assert klassifiziere(3, True) == "Pflichtwert-Stelle im Kontext"
    assert klassifiziere(None, None) == "Soll-Artikel fehlt im Kontext"
    assert klassifiziere(21, None) == "Soll-Artikel fehlt im Kontext"   # nur unter den 25, nicht unter den 20
    assert klassifiziere(5, False) == "Artikel da, Pflichtwert-Chunk fehlt"
    assert klassifiziere(20, None) == "Artikel da, kein Pflichtwert-Maß"
    assert klassifiziere(5, None) == "Artikel da, kein Pflichtwert-Maß"
    assert klassifiziere(None, False) == "Soll-Artikel fehlt im Kontext"
    print("Alle Tests bestanden.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        selbsttest()
    else:
        main()