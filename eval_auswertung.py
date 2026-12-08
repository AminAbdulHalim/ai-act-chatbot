"""Auswertung der Läufe A, B und C nach Richtlinie §7 und §8 (20 oder 25 Treffer).

Aufruf:  python eval_auswertung.py <schluessel.json> <bewertung.jsonl>
         python eval_auswertung.py --selbsttest
Das Skript ruft keine API auf und vergibt keine Stufe von Hand.
Es nimmt die Handstufen aus der Bewertungsdatei, ordnet sie über den Schlüssel
den Läufen zu und rechnet Netto, Rauschen R und die Entscheidung aus.
"""
import datetime
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

# Dieselben Funktionen wie bei der Auswahl: gleiche Paare, gleiche Logs, gleiches Testset
from eval_auswahl import LAEUFE, LOGS, TESTSET, gleich, lade_log

# Rangfolge aus Richtlinie §7 (größer = besser). Die Stufen hängen von beantwortbar ab.
STUFEN = {
    True:  {"korrekt": 4, "unvollständig": 3, "weiß ich nicht, obwohl im Text": 2, "falsch": 1},
    False: {"weiß ich nicht, berechtigt": 2, "falsch": 1},
}
# Stufe des festen Satzes (automatisch, §7)
AUTO = {True: "weiß ich nicht, obwohl im Text", False: "weiß ich nicht, berechtigt"}
NETTO_MIN = 3  # §8: Netto muss mindestens 3 sein


class Luecke(Exception):
    """Es fehlt eine Stufe oder die Handbewertung ist nicht fertig. Dann bleibt es bei 20 (§8)."""


def pruefe_stufe(stufe, beantwortbar):
    """Wirft ValueError, wenn die Stufe zu dieser Frage nicht erlaubt ist."""
    if stufe not in STUFEN[beantwortbar]:
        raise ValueError(f"Stufe {stufe!r} ist bei beantwortbar={beantwortbar} nicht erlaubt")


def lese_stufen(schluessel, zeilen, antworten, testset_nach_id):
    """Gibt ({(lauf, id): stufe}, [doppelte Nummern]) zurück.

    schluessel: Inhalt der Schlüsseldatei, zeilen: Zeilen der Bewertungsdatei.
    """
    letzte, doppelt = {}, []
    for z in zeilen:
        if z["nr"] in letzte:
            doppelt.append(z["nr"])
        letzte[z["nr"]] = z  # bei doppelter Nummer gilt die letzte (spätere) Bewertung
    fehlt = sorted(int(nr) for nr in schluessel["nummern"] if int(nr) not in letzte)
    if fehlt:
        raise Luecke(f"Handbewertung nicht fertig, es fehlen die Nummern {fehlt}")
    stufen = {}
    for nr_text, s in schluessel["nummern"].items():
        z = letzte[int(nr_text)]
        if z["id"] != s["id"]:
            raise ValueError(f"Nr. {nr_text}: Bewertung gehört zu {z['id']}, Schlüssel sagt {s['id']}")
        pruefe_stufe(z["stufe"], testset_nach_id[s["id"]]["beantwortbar"])
        if antworten[s["lauf"]][s["id"]]["fester_satz"]:
            raise ValueError(f"Nr. {nr_text}: fester Satz darf nicht von Hand bewertet sein")
        stufen[(s["lauf"], s["id"])] = z["stufe"]
    return stufen, doppelt


def stufe_von(lauf, id_, antworten, testset_nach_id, stufen):
    """Stufe einer Antwort: fester Satz automatisch, sonst Handstufe, sonst None."""
    if antworten[lauf][id_]["fester_satz"]:
        return AUTO[testset_nach_id[id_]["beantwortbar"]]
    return stufen.get((lauf, id_))


def vergleiche(antworten, stufen, testset, lauf_x):
    """Vergleicht Lauf x mit A, je Abfrage. delta: +1 besser, 0 gleich, -1 schlechter."""
    nach_id = {e["id"]: e for e in testset}
    abfragen, luecken = [], []
    for e in testset:
        id_ = e["id"]
        rang = STUFEN[e["beantwortbar"]]
        q = {"id": id_, "einheit": e["gruppe"] or id_, "delta": 0, "neu_falsch": False,
             "stufe_a": None, "stufe_x": None}
        # Gleiche Antworten gelten als gleiche Stufe und brauchen keine Stufe (§7)
        if not gleich(antworten["A"][id_], antworten[lauf_x][id_]):
            sa = stufe_von("A", id_, antworten, nach_id, stufen)
            sx = stufe_von(lauf_x, id_, antworten, nach_id, stufen)
            if sa is None or sx is None:
                luecken.append(id_)
            else:
                q["stufe_a"], q["stufe_x"] = sa, sx
                # (a > b) - (a < b) ergibt +1, 0 oder -1
                q["delta"] = (rang[sx] > rang[sa]) - (rang[sx] < rang[sa])
                q["neu_falsch"] = sx == "falsch" and sa != "falsch"
        abfragen.append(q)
    if luecken:
        raise Luecke(f"Lauf {lauf_x}: für ungleiche Paare fehlt eine Stufe bei {luecken}")
    return abfragen


def zaehle_einheiten(abfragen):
    """Zähleinheit = Gruppe oder Einzelfrage (§8). Gibt (besser, schlechter, anzahl_einheiten)."""
    gruppen = {}
    for q in abfragen:
        gruppen.setdefault(q["einheit"], []).append(q)
    besser, schlechter = [], []
    for name, qs in gruppen.items():
        n = len(qs)
        b = sum(q["delta"] > 0 for q in qs)
        w = sum(q["delta"] < 0 for q in qs)
        # mehr als die Hälfte besser und keine schlechter (und spiegelbildlich)
        if b * 2 > n and w == 0:
            besser.append(name)
        elif w * 2 > n and b == 0:
            schlechter.append(name)
    return besser, schlechter, len(gruppen)


def entscheide(netto, r, neu_falsch):
    """§8: 25 gilt nur als besser bei Netto >= 3 UND Netto > R UND keiner neuen falschen Abfrage."""
    return netto >= NETTO_MIN and netto > r and not neu_falsch


def lauf_statistik(antworten, lauf, stufen, testset):
    """Tokens, Latenz, fester Satz und Stufenverteilung (nur bekannte Stufen) eines Laufs."""
    nach_id = {e["id"]: e for e in testset}
    zeilen = antworten[lauf]
    unbeantwortbar = [i for i, e in nach_id.items() if not e["beantwortbar"]]
    verteilung = Counter()
    for id_ in zeilen:
        s = stufe_von(lauf, id_, antworten, nach_id, stufen)
        if s is not None:
            verteilung[s] += 1
    return {
        "eingabe_tokens": sum(z["eingabe_tokens"] for z in zeilen.values()),
        "ausgabe_tokens": sum(z["ausgabe_tokens"] for z in zeilen.values()),
        "latenz_mittel_s": round(sum(z["latenz_s"] for z in zeilen.values()) / len(zeilen), 2),
        "fester_satz_gesamt": sum(z["fester_satz"] for z in zeilen.values()),
        "fester_satz_unbeantwortbar": sum(zeilen[i]["fester_satz"] for i in unbeantwortbar),
        "unbeantwortbar": len(unbeantwortbar),
        "stufen_bekannt": sum(verteilung.values()),
        "verteilung": dict(verteilung),
    }


def werte_aus(antworten, stufen, testset):
    """Rechnet C gegen A (Netto) und B gegen A (Rauschen R) und gibt alles als Dict zurück."""
    ergebnis = {}
    for lauf in ("B", "C"):
        abfragen = vergleiche(antworten, stufen, testset, lauf)
        besser, schlechter, n = zaehle_einheiten(abfragen)
        # Wechsel einzelner Abfragen ohne Mehrheit zählen nicht, der Report nennt sie trotzdem
        in_urteil = set(besser) | set(schlechter)
        ohne_mehrheit = [{"id": q["id"], "von": q["stufe_a"], "nach": q["stufe_x"]}
                         for q in abfragen if q["delta"] != 0 and q["einheit"] not in in_urteil]
        ergebnis[lauf] = {"besser": besser, "schlechter": schlechter, "einheiten": n,
                          "wechsel_ohne_mehrheit": ohne_mehrheit,
                          "neu_falsch": [q["id"] for q in abfragen if q["neu_falsch"]],
                          "abfragen": abfragen}
    netto = len(ergebnis["C"]["besser"]) - len(ergebnis["C"]["schlechter"])
    r = len(ergebnis["B"]["besser"]) + len(ergebnis["B"]["schlechter"])
    neu_falsch = ergebnis["C"]["neu_falsch"]
    return {"netto": netto, "r": r, "neu_falsch_c": neu_falsch,
            "gilt_25": entscheide(netto, r, neu_falsch), "laeufe": ergebnis}


def drucke(res, stat):
    print("\n=== Eingabe, Kosten-Treiber und Latenz je Lauf ===")
    basis = stat["A"]["eingabe_tokens"]
    for lauf in LAEUFE:
        s = stat[lauf]
        diff = f"{(s['eingabe_tokens'] / basis - 1) * 100:+.1f} % gegen A"
        print(f"Lauf {lauf}: Eingabe {s['eingabe_tokens']} ({diff}), Ausgabe {s['ausgabe_tokens']}, "
              f"Latenz im Schnitt {s['latenz_mittel_s']} s, fester Satz {s['fester_satz_gesamt']} "
              f"(bei unbeantwortbar {s['fester_satz_unbeantwortbar']} von {s['unbeantwortbar']})")
        print(f"        Stufen bekannt: {s['stufen_bekannt']}  {s['verteilung']}")
    print("\n=== Vergleich gegen A, Zähleinheiten (Gruppe oder Einzelfrage) ===")
    for lauf, name in (("B", "B (Wiederholung, Rauschen)"), ("C", "C (25 Treffer)")):
        l = res["laeufe"][lauf]
        print(f"Lauf {name}: besser {len(l['besser'])}, schlechter {len(l['schlechter'])}, "
              f"von {l['einheiten']} Einheiten")
        print(f"   besser:    {l['besser']}")
        print(f"   schlechter: {l['schlechter']}")
        print(f"   Wechsel ohne Mehrheit: {len(l['wechsel_ohne_mehrheit'])}")
        for w in l["wechsel_ohne_mehrheit"]:
            print(f"      {w['id']}: {w['von']} -> {w['nach']}")
    print("\n=== Regel §8 ===")
    print(f"Netto (C gegen A)   = {res['netto']}   (Bedingung: >= {NETTO_MIN})")
    print(f"Rauschen R (B gegen A) = {res['r']}   (Bedingung: Netto > R)")
    print(f"Neu falsch in C     = {res['neu_falsch_c']}   (Bedingung: keine)")
    print("ENTSCHEIDUNG: " + ("25 gilt als besser." if res["gilt_25"] else "Es bleibt bei 20."))


def main(pfad_schluessel, pfad_bewertung):
    # Schlüssel und Bewertung müssen zur selben Auswahl gehören (gleicher Zeitstempel im Namen)
    stempel = [re.search(r"\d{8}-\d{6}", Path(p).name) for p in (pfad_schluessel, pfad_bewertung)]
    if not all(stempel) or stempel[0].group() != stempel[1].group():
        sys.exit("Abbruch: Schlüssel und Bewertung haben nicht denselben Zeitstempel im Dateinamen")
    testset_text = Path(TESTSET).read_bytes()
    testset = json.loads(testset_text)
    nach_id = {e["id"]: e for e in testset}
    schluessel = json.loads(Path(pfad_schluessel).read_text(encoding="utf-8"))
    antworten = {}
    for lauf, pfad in zip(LAEUFE, schluessel["logs"]):
        kopf, antworten[lauf] = lade_log(pfad)
        if kopf["lauf"] != lauf or kopf["probe"]:
            sys.exit(f"Abbruch: {pfad} ist nicht Lauf {lauf}")
        if kopf["testset_sha256"] != hashlib.sha256(testset_text).hexdigest():
            sys.exit(f"Abbruch: testset.json passt nicht zu Lauf {lauf}")
    zeilen = [json.loads(z) for z in Path(pfad_bewertung).read_text(encoding="utf-8").splitlines() if z.strip()]
    try:
        stufen, doppelt = lese_stufen(schluessel, zeilen, antworten, nach_id)
        res = werte_aus(antworten, stufen, testset)
    except Luecke as fehler:
        sys.exit(f"Keine Entscheidung möglich, es bleibt bei 20 (§8): {fehler}")
    except ValueError as fehler:
        sys.exit(f"Abbruch, Bewertung unstimmig: {fehler}")
    if doppelt:
        print(f"Hinweis: Nummern doppelt bewertet, die letzte gilt: {sorted(set(doppelt))}")
    stat = {lauf: lauf_statistik(antworten, lauf, stufen, testset) for lauf in LAEUFE}
    drucke(res, stat)

    LOGS.mkdir(exist_ok=True)
    pfad_aus = LOGS / f"auswertung-{datetime.datetime.now():%Y%m%d-%H%M%S}.json"
    dateien = {"skript": Path(__file__).read_bytes(), "schluessel": Path(pfad_schluessel).read_bytes(),
               "bewertung": Path(pfad_bewertung).read_bytes(), "testset": testset_text}
    with open(pfad_aus, "x", encoding="utf-8") as datei:  # "x": nie überschreiben
        json.dump({"sha256": {k: hashlib.sha256(v).hexdigest() for k, v in dateien.items()},
                   "regel": {"netto_min": NETTO_MIN}, "ergebnis": res, "statistik": stat},
                  datei, ensure_ascii=False, indent=1)
    print(f"\nGespeichert: {pfad_aus}")


def selbsttest():
    def antwort(quellen=(), fest=False):
        # text bleibt gleich, Unterschiede kommen über quellen oder fester_satz (wie bei gleich())
        return {"antwort": "x", "fester_satz": fest, "genannte_quellen": list(quellen)}

    def frage(id_, gruppe=None, ok=True):
        return {"id": id_, "gruppe": gruppe, "beantwortbar": ok}

    def wirft(ausnahme, funktion):
        try:
            funktion()
        except ausnahme:
            return True
        return False

    testset = [frage("v1", "g1"), frage("v2", "g1"), frage("v3", "g1"),
               frage("w1", "g2"), frage("w2", "g2"),
               frage("s1"), frage("s2"), frage("u", ok=False)]
    nach_id = {e["id"]: e for e in testset}
    a = {"v1": antwort(["A1"]), "v2": antwort(["A1"]), "v3": antwort(["A1"]),
         "w1": antwort(["A1"]), "w2": antwort(["A1"]),
         "s1": antwort(fest=True), "s2": antwort(["A1"]), "u": antwort(fest=True)}
    c = dict(a)
    for k in ("v1", "v2", "w1", "s2", "s1", "u"):
        c[k] = antwort(["A2"])  # ungleich zu A
    antworten = {"A": a, "B": dict(a), "C": c}
    stufen = {("A", "v1"): "unvollständig", ("A", "v2"): "unvollständig",
              ("A", "w1"): "unvollständig", ("A", "s2"): "korrekt",
              ("C", "v1"): "korrekt", ("C", "v2"): "korrekt", ("C", "w1"): "korrekt",
              ("C", "s2"): "unvollständig", ("C", "s1"): "korrekt", ("C", "u"): "falsch"}

    # Stufen: fester Satz automatisch, sonst Handstufe, sonst None
    assert stufe_von("A", "s1", antworten, nach_id, stufen) == "weiß ich nicht, obwohl im Text"
    assert stufe_von("A", "u", antworten, nach_id, stufen) == "weiß ich nicht, berechtigt"
    assert stufe_von("A", "v3", antworten, nach_id, stufen) is None
    # Erlaubte Stufen je nach beantwortbar
    pruefe_stufe("korrekt", True)
    pruefe_stufe("weiß ich nicht, berechtigt", False)
    assert wirft(ValueError, lambda: pruefe_stufe("weiß ich nicht, berechtigt", True))
    assert wirft(ValueError, lambda: pruefe_stufe("korrekt", False))

    # Vergleich C gegen A: Richtung stimmt, gleiche Paare brauchen keine Stufe
    abfragen = vergleiche(antworten, stufen, testset, "C")
    delta = {q["id"]: q["delta"] for q in abfragen}
    assert delta == {"v1": 1, "v2": 1, "v3": 0, "w1": 1, "w2": 0, "s1": 1, "s2": -1, "u": -1}
    assert [q["id"] for q in abfragen if q["neu_falsch"]] == ["u"]
    # Einheiten: g1 (2 von 3) zählt, g2 (1 von 2) nicht, s1 besser, s2 und u schlechter
    assert zaehle_einheiten(abfragen) == (["g1", "s1"], ["s2", "u"], 5)
    # Beispiele aus §8
    def einheit(*deltas):
        return zaehle_einheiten([{"einheit": "x", "delta": d} for d in deltas])
    assert einheit(1, 0, 0) == ([], [], 1)          # 1 von 3 zählt nicht
    assert einheit(1, 1, 0) == (["x"], [], 1)       # 2 von 3 zählt
    assert einheit(1, 0) == ([], [], 1)             # bei 2 Varianten müssen beide wechseln
    assert einheit(1, 1) == (["x"], [], 1)
    assert einheit(1, 1, -1) == ([], [], 1)         # eine schlechtere hebt die Verbesserung auf
    assert einheit(-1, -1, 0) == ([], ["x"], 1)     # spiegelbildlich
    # Entscheidung
    assert entscheide(3, 2, []) is True
    assert entscheide(3, 3, []) is False            # Netto muss größer als R sein
    assert entscheide(2, 0, []) is False            # Netto mindestens 3
    assert entscheide(5, 1, ["u"]) is False         # neu falsch verhindert 25
    assert entscheide(-1, 0, []) is False
    # Gesamtrechnung: Netto = 2 - 2 = 0, B gleich A ergibt R = 0, also bleibt es bei 20
    res = werte_aus(antworten, stufen, testset)
    assert (res["netto"], res["r"], res["gilt_25"]) == (0, 0, False)
    assert res["laeufe"]["C"]["wechsel_ohne_mehrheit"] == [
        {"id": "w1", "von": "unvollständig", "nach": "korrekt"}]
    # Fehlt eine Stufe bei einem ungleichen Paar, gibt es keine Entscheidung
    ohne = {k: v for k, v in stufen.items() if k != ("C", "v1")}
    assert wirft(Luecke, lambda: vergleiche(antworten, ohne, testset, "C"))

    # Bewertungsdatei und Schlüssel
    schluessel = {"nummern": {"1": {"lauf": "A", "id": "v1"}, "2": {"lauf": "C", "id": "v1"}}}
    zeilen = [{"nr": 1, "id": "v1", "stufe": "unvollständig"}, {"nr": 2, "id": "v1", "stufe": "korrekt"}]
    s, doppelt = lese_stufen(schluessel, zeilen, antworten, nach_id)
    assert s == {("A", "v1"): "unvollständig", ("C", "v1"): "korrekt"} and doppelt == []
    s, doppelt = lese_stufen(schluessel, zeilen + [{"nr": 2, "id": "v1", "stufe": "falsch"}], antworten, nach_id)
    assert s[("C", "v1")] == "falsch" and doppelt == [2]    # die letzte Bewertung gilt
    assert wirft(Luecke, lambda: lese_stufen(schluessel, zeilen[:1], antworten, nach_id))
    assert wirft(ValueError, lambda: lese_stufen(schluessel, [zeilen[0], {**zeilen[1], "id": "v2"}],
                                                 antworten, nach_id))
    fest = {"nummern": {"1": {"lauf": "A", "id": "s1"}}}  # A/s1 ist fester Satz
    assert wirft(ValueError, lambda: lese_stufen(fest, [{"nr": 1, "id": "s1", "stufe": "korrekt"}],
                                                 antworten, nach_id))
    print("Alle Tests bestanden.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        selbsttest()
    elif len(sys.argv) == 3:
        main(sys.argv[1], sys.argv[2])
    else:
        sys.exit("Aufruf: python eval_auswertung.py <schluessel.json> <bewertung.jsonl>  |  --selbsttest")