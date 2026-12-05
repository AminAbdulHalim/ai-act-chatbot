"""Lässt Claude alle Testfragen beantworten (Regeln: docs/testset-richtlinie.md, §7).

Aufruf:  python eval_antworten.py A|B|C           offizieller Lauf, Log in logs/
         python eval_antworten.py A|B|C --probe   drei Fragen, Log in logs/probe/
Jeder Aufruf ruft die API auf und kostet Geld.
"""
import datetime
import json
import os
import sys
import time
from pathlib import Path

import anthropic

from ai_act_chat import (MAX_TOKENS, MODELL, SYSTEM_PROMPT, WEISS_NICHT, antwort_text,
                         frage_claude, quellen_der_antwort)
from ai_act_index import MODELL as EINBETTUNGSMODELL
from ai_act_index import oeffne_index, suche
from eval_hilfen import markierungen
from eval_retrieval import COLLECTION, K_MAX, TESTSET, git, sha256, stand

LAUF_K = {"A": 20, "B": 20, "C": 25}  # B wiederholt A, um das Rauschen zu messen
PROBE_IDS = ("geltung-1", "gebuehr-1", "bussgeld-1")
MUSS_COMMITTET_SEIN = ("ai_act_chat.py", "ai_act_index.py", "eval_*.py")
LOGS = Path("logs")
# Diese Fehler liegen an Key oder Berechtigung und träfen jede weitere Frage genauso
KONFIGURATIONSFEHLER = (anthropic.AuthenticationError, anthropic.PermissionDeniedError)


def pruefe_committet():
    """Bricht ab, wenn eine der Code-Dateien geändert oder noch nie committet ist."""
    # status statt diff: diff übersieht Dateien, die git noch gar nicht kennt ("??")
    offen = git("status", "--porcelain", "--", *MUSS_COMMITTET_SEIN)
    if offen:
        sys.exit(f"Abbruch: erst committen.\n{offen}")


def befrage(client, eintrag, treffer, k):
    """Stellt eine Frage mit den ersten k Treffern und gibt die Logzeile als Dict zurück."""
    kontext = treffer[:k]
    zeile = {
        "art": "antwort",
        "id": eintrag["id"],
        # Welche Chunks Claude gesehen hat (ohne Text)
        "kontext": [[t["quelle"], t["chunk_nr"]] for t in kontext],
    }
    start = time.perf_counter()  # genaue Stoppuhr, nur für Zeitdifferenzen
    try:
        antwort = frage_claude(client, eintrag["frage"], kontext)
    except KONFIGURATIONSFEHLER:
        raise  # weiterreichen: main() bricht den Lauf ab
    # Reihenfolge zählt: Beide Typen oben sind auch APIError
    except anthropic.APIError as fehler:
        # Festhalten und zurückgeben, damit die übrigen Fragen noch laufen
        zeile["latenz_s"] = round(time.perf_counter() - start, 3)
        zeile["fehler"] = f"{type(fehler).__name__}: {fehler}"
        return zeile
    latenz = time.perf_counter() - start

    text = antwort_text(antwort)
    zeile.update(
        antwort=text,
        stop_reason=antwort.stop_reason,
        eingabe_tokens=antwort.usage.input_tokens,
        ausgabe_tokens=antwort.usage.output_tokens,
        blocktypen=[b.type for b in antwort.content],
        latenz_s=round(latenz, 3),
        genannte_quellen=quellen_der_antwort(text, kontext)[0],  # [0] = "genannt"
        markierungen=markierungen(eintrag, text, WEISS_NICHT),
        fester_satz=text.strip() == WEISS_NICHT,
    )
    return zeile


def schreibe(datei, zeile):
    """Ein Dict als eine JSON-Zeile anhängen und sofort auf die Festplatte geben."""
    # json.dumps maskiert Zeilenumbrüche im Text, darum bleibt es genau eine Zeile
    datei.write(json.dumps(zeile, ensure_ascii=False) + "\n")
    datei.flush()  # nicht puffern: Bei einem Absturz bleibt das Bisherige erhalten


def main(lauf, probe):
    pruefe_committet()
    kopf = stand()  # bricht ab, wenn testset.json vom Tag abweicht
    # Den Key geben wir nie aus, wir prüfen nur, OB er da ist
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY fehlt: .env prüfen")

    eintraege = json.loads(Path(TESTSET).read_text(encoding="utf-8"))
    if probe:
        eintraege = [e for e in eintraege if e["id"] in PROBE_IDS]
        assert len(eintraege) == len(PROBE_IDS), "Probe-id fehlt im Testset"

    k = LAUF_K[lauf]
    modell, sammlung = oeffne_index(COLLECTION)
    client = anthropic.Anthropic()
    kopf["skripte_sha256"].update(
        {p: sha256(p) for p in ("ai_act_chat.py", "eval_antworten.py")})
    kopf = {
        "art": "kopf", "lauf": lauf, "probe": probe, "k": k,
        "modell": MODELL, "system_prompt": SYSTEM_PROMPT, "max_tokens": MAX_TOKENS,
        "thinking": "nicht gesetzt", "temperature": "nicht gesetzt",
        "anthropic_version": anthropic.__version__,
        # So oft wiederholt der Client selbst; latenz_s kann also mehrere Versuche enthalten
        "max_retries": client.max_retries,
        "einbettungsmodell": EINBETTUNGSMODELL, "collection": COLLECTION,
        "chunks_in_collection": sammlung.count(), "treffer_je_suche": K_MAX,
        "anzahl_fragen": len(eintraege),
        **kopf,  # ** fügt alle Schlüssel aus stand() mit ein
    }

    ordner = LOGS / "probe" if probe else LOGS
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / f"antworten-{lauf}-{datetime.datetime.now():%Y%m%d-%H%M%S}.jsonl"
    fehlerzahl = 0
    with open(pfad, "x", encoding="utf-8") as datei:  # "x": nie überschreiben
        schreibe(datei, kopf)
        for nr, eintrag in enumerate(eintraege, start=1):
            treffer = suche(modell, sammlung, eintrag["frage"], K_MAX)
            try:
                zeile = befrage(client, eintrag, treffer, k)
            except KONFIGURATIONSFEHLER as fehler:
                # Zwei print-Zeilen statt Zeilenumbruch im String; exit-Code bleibt 1
                print(f"Unvollständiges Log: {pfad}")
                sys.exit(f"Abbruch bei {eintrag['id']}: {type(fehler).__name__}: {fehler}")
            schreibe(datei, zeile)
            if "fehler" in zeile:
                fehlerzahl += 1
                info = zeile["fehler"]
            else:
                info = (f"{zeile['stop_reason']}, {zeile['eingabe_tokens']} ein, "
                        f"{zeile['ausgabe_tokens']} aus")
            print(f"{nr:>2}/{len(eintraege)} {eintrag['id']:<28} {info}")

    print(f"\nLog: {pfad}")
    print(f"Fehler: {fehlerzahl} von {len(eintraege)}")


if __name__ == "__main__":
    argumente = sys.argv[1:]
    probe = "--probe" in argumente
    rest = [a for a in argumente if a != "--probe"]
    if len(rest) != 1 or rest[0] not in LAUF_K:
        sys.exit("Aufruf: python eval_antworten.py A|B|C [--probe]")
    main(rest[0], probe)
