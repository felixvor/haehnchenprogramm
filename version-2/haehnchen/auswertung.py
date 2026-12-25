"""Summen und Durchschnitte über Bestellungen (Format aus Datenbank.periode)."""
import re
import unicodedata

KLASSEN = ["< 3 kg", "3 – 3,5 kg", "> 3,5 kg", "Egal"]


def stueck(b):
    """Ein Eintrag bei ganz, halbiert oder geviertelt ist jeweils ein ganzes Hähnchen."""
    return b["ganz"] + b["halbiert"] + b["geviertelt"]


def hat_bestellung(b):
    return bool(stueck(b) or b["innereien"] or b["wiegungen"] or b["zusaetze"])


def sortiert(bestellungen):
    def schluessel(b):
        grund = "".join(c for c in unicodedata.normalize("NFKD", b["name"].casefold()) if not unicodedata.combining(c))
        return (not b["name"], re.sub(r"[^\w]+", " ", grund).strip(), b["id"])
    return sorted(bestellungen, key=schluessel)


def summen(b):
    h = sum(w["cent"] for w in b["wiegungen"])
    z = sum(z["cent"] for z in b["zusaetze"])
    return {"gramm": sum(w["gramm"] for w in b["wiegungen"]), "haehnchen": h, "zusaetze": z, "gesamt": h + z}


def auswertung(bestellungen):
    liste = [b for b in bestellungen if hat_bestellung(b)]
    s = [summen(b) for b in liste]
    gewogen = [b for b in liste if b["wiegungen"] and stueck(b)]
    n = sum(stueck(b) for b in gewogen)
    return {
        "stueck": sum(map(stueck, liste)),
        **{m: sum(b[m] for b in liste) for m in ("ganz", "halbiert", "geviertelt", "innereien")},
        "je_tag": [sum(stueck(b) for b in liste if b["tag"] == t) for t in (1, 2)],
        "wunsch": [sum(b["wunsch"][i] for b in liste) for i in range(4)],
        "gramm": sum(x["gramm"] for x in s),
        "schnitt": round(sum(summen(b)["gramm"] for b in gewogen) / n) if n else None,
        "haehnchen_cent": sum(x["haehnchen"] for x in s), "zusaetze_cent": sum(x["zusaetze"] for x in s),
        "gesamt_cent": sum(x["gesamt"] for x in s),
        "offen_cent": sum(x["gesamt"] for x, b in zip(s, liste) if not b["bezahlt"]),
    }
