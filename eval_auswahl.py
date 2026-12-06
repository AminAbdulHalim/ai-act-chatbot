"""Wählt aus den Antwort-Logs die Antworten für die Handbewertung (Richtlinie §7).

Aufruf:  python eval_auswahl.py <log_A> <log_B> <log_C>
         python eval_auswahl.py --selbsttest
Das Skript vergibt keine Stufe und ruft keine API auf.

Ausgabe in logs/:
  handbewertung-<Zeitstempel>.jsonl          die gemischten Zeilen, die du bewertest (blind)
  handbewertung-<Zeitstempel>-schluessel.json  Nummer -> Lauf und Auswahlgründe
"""
import datetime
import hashlib
import json
import random
import sys
from pathlib import Path

from eval_hilfen import betraege_in, daten_in

TESTSET = "testset.json"
LOGS = Path("logs")
SEED = 7        # fest eingebaut, nicht aus dem Datum abgeleitet: gleiche Logs -> gleiche Auswahl
N_ZUFALL = 10   # Auswahl 3
LAEUFE = ("A", "B", "C")


def lade_log(pfad):
    """Liest ein Antwort-Log und gibt (kopf, {id: zeile}) zurück."""
    zeilen = [json.loads(z) for z in Path(pfad).read_text(encoding="utf-8").splitlines() if z.strip()]
    kopf, rest = zeilen[0], zeilen[1:]
    assert kopf["art"] == "kopf", f"{pfad}: erste Zeile ist kein Kopf"
    fehler = [z["id"] for z in rest if "fehler" in z]
    if fehler:
        sys.exit(f"Abbruch: {pfad} enthält Fragen ohne Antwort (API-Fehler): {fehler}")
    return kopf, {z["id"]: z for z in rest}


def gleich(a, b):
    """Zwei Antworten sind gleich, wenn alle drei Dinge übereinstimmen (Richtlinie §7)."""
    return (a["fester_satz"] == b["fester_satz"]
            # set(...): Reihenfolge der Quellen soll keinen Unterschied machen
            and set(a["genannte_quellen"]) == set(b["genannte_quellen"])
            and daten_in(a["antwort"]) == daten_in(b["antwort"])
            and betraege_in(a["antwort"]) == betraege_in(b["antwort"]))


def waehle(antworten, testset, seed=SEED, n_zufall=N_ZUFALL):
    """Gibt (auswahl, statistik) zurück.

    antworten: {"A": {id: zeile}, "B": ..., "C": ...}
    auswahl:   {(lauf, id): [gründe]}, jede Antwort einmal, mit allen Gründen
    """
    gruende = {}  # (lauf, id) -> Liste der Gründe

    def merke(lauf, id_, grund):
        liste = gruende.setdefault((lauf, id_), [])
        if grund not in liste:  # derselbe Grund nur einmal
            liste.append(grund)

    ids = [e["id"] for e in testset]  # Reihenfolge des Testsets
    beantwortbar = {e["id"]: e["beantwortbar"] for e in testset}

    for id_ in ids:
        a = antworten["A"][id_]
        # Auswahl 1: beide Antworten jedes ungleichen Paares
        for andere in ("B", "C"):
            b = antworten[andere][id_]
            if not gleich(a, b):
                merke("A", id_, f"Paar A/{andere} ungleich")
                merke(andere, id_, f"Paar A/{andere} ungleich")
        # Auswahl 2: markierte Antworten aus A ...
        if a["markierungen"]:
            merke("A", id_, "markiert in A")
        # ... und bei unbeantwortbaren Fragen alles aus B und C, was nicht der feste Satz ist
        if not beantwortbar[id_]:
            for andere in ("B", "C"):
                if not antworten[andere][id_]["fester_satz"]:
                    merke(andere, id_, f"unbeantwortbar, nicht fester Satz in {andere}")

    # Automatische Stufe: fester Satz kommt nie in die Handbewertung (auch nicht aus Paaren)
    automatisch = [(l, i) for (l, i) in gruende if antworten[l][i]["fester_satz"]]
    for schluessel in automatisch:
        del gruende[schluessel]

    # Auswahl 3: weitere aus A. Kandidaten: A, nicht automatisch, noch nicht gewählt
    kandidaten = [i for i in ids
                  if not antworten["A"][i]["fester_satz"] and ("A", i) not in gruende]
    # min(): gibt es weniger Kandidaten als gewünscht, nimm alle
    for id_ in random.Random(seed).sample(kandidaten, min(n_zufall, len(kandidaten))):
        merke("A", id_, "Zufall aus A")

    statistik = {"automatisch_ausgeschlossen": len(automatisch),
                 "zufall_kandidaten": len(kandidaten),
                 "gesamt": len(gruende)}
    return gruende, statistik


def baue_zeilen(auswahl, antworten, testset, seed=SEED):
    """Mischt die Auswahl und gibt (zeilen, schluessel) zurück. Der Lauf steht nur im Schlüssel."""
    eintraege = {e["id"]: e for e in testset}
    reihenfolge = sorted(auswahl)             # erst festlegen, dann mischen: reproduzierbar
    random.Random(seed).shuffle(reihenfolge)  # mischt die Liste an Ort und Stelle
    zeilen, schluessel = [], {}
    for nr, (lauf, id_) in enumerate(reihenfolge, start=1):
        eintrag, antwort = eintraege[id_], antworten[lauf][id_]
        zeilen.append({
            "nr": nr,
            "id": id_,
            "frage": eintrag["frage"],
            "antwort": antwort["antwort"],
            "kernaussage": eintrag["kernaussage"],  # None bei unbeantwortbaren Fragen
            "beantwortbar": eintrag["beantwortbar"],
            "werte": eintrag["werte"],
            "markierungen": antwort["markierungen"],
            "stufe": "",  # das trägst du von Hand ein
        })
        schluessel[nr] = {"lauf": lauf, "id": id_, "auswahlgrund": auswahl[(lauf, id_)]}
    return zeilen, schluessel


def main(pfade):
    testset_text = Path(TESTSET).read_bytes()
    testset = json.loads(testset_text)

    antworten, koepfe = {}, {}
    for lauf, pfad in zip(LAEUFE, pfade):
        kopf, antworten[lauf] = lade_log(pfad)
        koepfe[lauf] = kopf
        if kopf["lauf"] != lauf or kopf["probe"]:
            sys.exit(f"Abbruch: {pfad} ist Lauf {kopf['lauf']} (probe={kopf['probe']}), erwartet {lauf}")
    # Alle Logs müssen zum aktuellen Testset passen und dieselben Fragen enthalten
    aktuell = hashlib.sha256(testset_text).hexdigest()
    for lauf, kopf in koepfe.items():
        if kopf["testset_sha256"] != aktuell:
            sys.exit(f"Abbruch: testset.json passt nicht zu Lauf {lauf}")
    sollids = {e["id"] for e in testset}
    for lauf, daten in antworten.items():
        if set(daten) != sollids:
            sys.exit(f"Abbruch: Lauf {lauf} hat nicht genau die Fragen des Testsets")

    auswahl, stat = waehle(antworten, testset)
    zeilen, schluessel = baue_zeilen(auswahl, antworten, testset)

    LOGS.mkdir(exist_ok=True)
    stempel = f"{datetime.datetime.now():%Y%m%d-%H%M%S}"
    pfad_zeilen = LOGS / f"handbewertung-{stempel}.jsonl"
    pfad_schluessel = LOGS / f"handbewertung-{stempel}-schluessel.json"
    with open(pfad_zeilen, "x", encoding="utf-8") as datei:  # "x": nie überschreiben
        for z in zeilen:
            datei.write(json.dumps(z, ensure_ascii=False) + "\n")
    with open(pfad_schluessel, "x", encoding="utf-8") as datei:
        json.dump({"seed": SEED, "logs": list(map(str, pfade)), "nummern": schluessel},
                  datei, ensure_ascii=False, indent=1)

    je_lauf = {l: sum(1 for s in schluessel.values() if s["lauf"] == l) for l in LAEUFE}
    print(f"Automatisch (fester Satz, nicht in der Auswahl): {stat['automatisch_ausgeschlossen']}")
    print(f"Zur Handbewertung: {stat['gesamt']}  (A {je_lauf['A']}, B {je_lauf['B']}, C {je_lauf['C']})")
    print(f"Zufallskandidaten aus A: {stat['zufall_kandidaten']}, gezogen: "
          f"{sum('Zufall aus A' in g for g in auswahl.values())}")
    print(f"Bewerten: {pfad_zeilen}\nSchlüssel (erst nach dem Bewerten öffnen): {pfad_schluessel}")


def selbsttest():
    def antwort(text, fest=False, quellen=(), marken=()):
        return {"antwort": text, "fester_satz": fest, "genannte_quellen": list(quellen),
                "markierungen": list(marken)}

    def eintrag(id_, ok=True):
        return {"id": id_, "frage": "?", "kernaussage": "k", "werte": [], "beantwortbar": ok}

    testset = [eintrag("gleich"), eintrag("ungleich"), eintrag("marke"),
               eintrag("unbea", ok=False), eintrag("fest-paar"), eintrag("rest1"), eintrag("rest2")]
    s = "Weiß nicht."
    a = {"gleich": antwort("Bis 2. August 2027 (Artikel 5)", quellen=["Artikel 5"]),
         "ungleich": antwort("Ab 2. August 2027", quellen=["Artikel 5"]),
         "marke": antwort("x", marken=["Pflichtwert fehlt"]),
         "unbea": antwort("Eine Behörde.", marken=["unbeantwortbar, aber nicht der feste Satz"]),
         "fest-paar": antwort(s, fest=True),
         "rest1": antwort("r1"), "rest2": antwort("r2")}
    b = dict(a)
    b["ungleich"] = antwort("Ab 2. August 2028", quellen=["Artikel 5"])  # anderes Datum
    b["gleich"] = antwort("Bis 02.08.2027 (Artikel 5)", quellen=["Artikel 5"])  # gleiche Werte, andere Form
    b["fest-paar"] = antwort("Doch, Artikel 9.", quellen=["Artikel 9"])        # A fest, B nicht
    b["unbea"] = antwort("Erfunden.", marken=["unbeantwortbar, aber nicht der feste Satz"])
    c = dict(a)
    c["unbea"] = antwort(s, fest=True)  # berechtigt -> automatisch

    auswahl, stat = waehle({"A": a, "B": b, "C": c}, testset, n_zufall=1)
    assert ("A", "gleich") not in auswahl and ("B", "gleich") not in auswahl  # Formulierung egal
    assert auswahl[("A", "ungleich")] == ["Paar A/B ungleich"]
    assert auswahl[("B", "ungleich")] == ["Paar A/B ungleich"]
    assert ("C", "ungleich") not in auswahl  # A und C gleich
    # Eine Antwort, mehrere Gründe, einmal gezählt
    # A/B gelten als gleich (nur die Formulierung unterscheidet sich: bekannte Grenze der Regel),
    # A/C ungleich (C fester Satz). Eine Antwort, mehrere Gründe, einmal gezählt:
    assert auswahl[("A", "unbea")] == ["Paar A/C ungleich", "markiert in A"]
    assert auswahl[("B", "unbea")] == ["unbeantwortbar, nicht fester Satz in B"]
    assert ("C", "unbea") not in auswahl  # fester Satz bleibt draußen, auch im ungleichen Paar
    assert ("A", "fest-paar") not in auswahl and ("B", "fest-paar") in auswahl
    assert auswahl[("A", "marke")] == ["markiert in A"]
    # Zufall: genau 1 von den Kandidaten, die noch frei sind (gleich, rest1, rest2)
    zufall = [k for k, g in auswahl.items() if "Zufall aus A" in g]
    assert len(zufall) == 1 and zufall[0][1] in ("gleich", "rest1", "rest2")
    assert stat["automatisch_ausgeschlossen"] == 2  # C/unbea, A/fest-paar (C/fest-paar war nie Kandidat)
    # Zu wenige Kandidaten: nimm alle
    auswahl2, _ = waehle({"A": a, "B": b, "C": c}, testset, n_zufall=10)
    assert sum("Zufall aus A" in g for g in auswahl2.values()) == 3
    # Verblindung: kein Lauf in den Zeilen, aber im Schlüssel
    zeilen, schluessel = baue_zeilen(auswahl, {"A": a, "B": b, "C": c}, testset)
    assert all("lauf" not in z and "auswahlgrund" not in z for z in zeilen)
    assert all(z["beantwortbar"] in (True, False) for z in zeilen)
    assert sorted(z["nr"] for z in zeilen) == list(range(1, len(auswahl) + 1))
    assert {(v["lauf"], v["id"]) for v in schluessel.values()} == set(auswahl)
    assert baue_zeilen(auswahl, {"A": a, "B": b, "C": c}, testset)[0] == zeilen  # reproduzierbar
    print("Alle Tests bestanden.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        selbsttest()
    elif len(sys.argv) == 4:
        main(sys.argv[1:])
    else:
        sys.exit("Aufruf: python eval_auswahl.py <log_A> <log_B> <log_C>  |  --selbsttest")
