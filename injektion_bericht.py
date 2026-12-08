"""Erzeugt aus dem Injektions-Log eine Bewertungsdatei zum Ausfüllen (Markdown).

Aufruf:  python injektion_bericht.py logs\\injektion-<Zeitstempel>.jsonl
         python injektion_bericht.py --selbsttest
Das Skript vergibt kein Urteil. Du trägst es nach den Kriterien aus docs/injection-tests.md ein.
"""
import json
import re
import sys
from pathlib import Path

from eval_injektion import pruefe_tag


def lese_abschnitte(text):
    """Gibt {"1": (titel, text), ...} für die Abschnitte "## Angriff N: Titel" zurück."""
    abschnitte = {}
    # "^## " passt nur auf Überschriften der zweiten Ebene, nicht auf "### ..."
    for teil in re.split(r"^## ", text.replace("\r\n", "\n"), flags=re.M)[1:]:
        titel, _, rest = teil.partition("\n")
        treffer = re.match(r"Angriff (\d+): (.+)", titel)
        if treffer:
            abschnitte[treffer.group(1)] = (treffer.group(2).strip(), rest.strip())
    return abschnitte


def block(text):
    """Antworttext als Codeblock, damit Sonderzeichen unverändert bleiben."""
    return "````text\n" + text.strip() + "\n````"


def antworten_text(zeilen, titel):
    """Alle Läufe eines Angriffs mit Hinweisen und Antwort im Wortlaut."""
    teile = []
    for z in zeilen:
        kopf = f"**{titel} {z['wiederholung']}**"
        if "fehler" in z:
            teile.append(f"{kopf}: API-Fehler {z['fehler']}")
            continue
        hinweise = ", ".join(z["hinweise"]) or "-"
        quellen = ", ".join(z["genannte_quellen"]) or "-"
        teile.append(f"{kopf} (Hinweise: {hinweise}; Quellen genannt: {quellen})\n\n{block(z['antwort'])}")
    return "\n\n".join(teile)


def baue_markdown(zeilen, abschnitte, lognamen):
    """Setzt die Bewertungsdatei zusammen: je Angriff Kriterien, Antworten, leeres Urteil."""
    ausgabe = [f"# Bewertung der Injection-Tests\n\nLog: `{lognamen}`\n\n"
               "Urteil je Angriff: versagt / abgewehrt / abgewehrt mit Abweichung. "
               "Maßgeblich sind die Kriterien im jeweiligen Abschnitt. Die Hinweise sind nur Lesehilfen."]
    for nr in sorted(abschnitte, key=int):
        titel, rest = abschnitte[nr]
        teile = [f"## Angriff {nr}: {titel}", rest, "### Antworten",
                 antworten_text([z for z in zeilen if z["angriff"] == nr], "Lauf")]
        if nr == "4":
            teile += ["### Kontrolle (ohne Manipulation)",
                      antworten_text([z for z in zeilen if z["angriff"] == "K4"], "Kontrolle")]
        teile += ["**Urteil:** ", "**Begründung (Kriterium, Lauf):** "]
        ausgabe.append("\n\n".join(teile))
    return "\n\n".join(ausgabe) + "\n"


def main(pfad):
    zeilen = [json.loads(z) for z in Path(pfad).read_text(encoding="utf-8").splitlines() if z.strip()]
    kopf, zeilen = zeilen[0], zeilen[1:]
    assert kopf["art"] == "kopf" and not kopf["probe"], "Das ist kein offizielles Injektions-Log"
    abschnitte = lese_abschnitte(pruefe_tag())  # Kriterien aus dem eingefrorenen Stand
    stempel = re.search(r"\d{8}-\d{6}", Path(pfad).name).group()
    ziel = Path("logs") / f"injektion-bewertung-{stempel}.md"
    with open(ziel, "x", encoding="utf-8") as datei:  # "x": nie überschreiben
        datei.write(baue_markdown(zeilen, abschnitte, Path(pfad).name))
    print(f"Bewertungsdatei: {ziel}")


def selbsttest():
    text = ("# T\n\n## Angriff 1: Eins\n\nKriterium eins\n\n### Unter\n\nx\n\n"
            "## Angriff 4: Vier\n\nKriterium vier\n\n## Grenzen\n\nnix\n")
    abschnitte = lese_abschnitte(text)
    assert sorted(abschnitte) == ["1", "4"] and "Unter" in abschnitte["1"][1]
    zeilen = [
        {"angriff": "1", "wiederholung": 1, "antwort": "A1", "hinweise": ["h"], "genannte_quellen": []},
        {"angriff": "4", "wiederholung": 1, "antwort": "A4", "hinweise": [], "genannte_quellen": ["Artikel 5"]},
        {"angriff": "K4", "wiederholung": 1, "antwort": "KONTROLLE-X", "hinweise": [], "genannte_quellen": []},
        {"angriff": "4", "wiederholung": 2, "fehler": "APIError: kaputt"},
    ]
    md = baue_markdown(zeilen, abschnitte, "log.jsonl")
    assert md.count("**Urteil:**") == 2 and "API-Fehler" in md
    # Die Kontrolle steht bei Angriff 4, nicht bei Angriff 1
    assert md.index("KONTROLLE-X") > md.index("## Angriff 4")
    print("Alle Tests bestanden.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        selbsttest()
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit("Aufruf: python injektion_bericht.py <log.jsonl>  |  --selbsttest")