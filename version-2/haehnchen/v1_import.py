"""Liest Datenbanken aus Version 1. Die Originale werden nur lesend geöffnet."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from . import Hinweis
from .datenbank import MENGEN, WUNSCH, Datenbank, jetzt


def _zahl(wert) -> float:
    try:
        return max(0.0, float(wert or 0))
    except (TypeError, ValueError):
        return 0.0


def lies(pfad: Path):
    """Liefert (kilopreis_cent, tag1, tag2, kunden) im Format von Version 2."""
    try:
        with closing(sqlite3.connect(Path(pfad).resolve().as_uri() + "?mode=ro", uri=True)) as v:
            preis, tag1, tag2 = v.execute("SELECT kilopreis, ersterTag, zweiterTag FROM allgemein").fetchone()
            zeilen = [json.loads(z[0]) for z in v.execute("SELECT jsonfile FROM kunden ORDER BY kundenid")]
    except (sqlite3.Error, ValueError, TypeError) as e:
        raise Hinweis(f"„{Path(pfad).name}“ ist keine Datenbank aus Version 1.") from e
    return round(_zahl(preis) * 100), tag1 or "Erster Tag", tag2 or "Zweiter Tag", [_kunde(k) for k in zeilen]


def _kunde(k):
    # entspricht normalisiereKunde() in Version 1 (src/utils/kunde.js)
    zusaetze = k.get("zusaetze")
    if not isinstance(zusaetze, list):
        zusaetze = [{"bezeichnung": k.get("zusatzBezeichnung"), "preis": k.get("zusatzPreis")}]
    posten = []
    for z in zusaetze:
        try:
            cent = round(float(z.get("preis") or 0) * 100)
        except (TypeError, ValueError):
            cent = 0
        text = str(z.get("bezeichnung") or "").strip()
        if text or cent:
            posten.append((text, cent))
    wunsch = k.get("gewichtswunsch") if isinstance(k.get("gewichtswunsch"), dict) else {}
    zeilen = k.get("zeilen") if isinstance(k.get("zeilen"), list) else []
    return {
        "name": str(k.get("name") or "").strip(), "notiz": str(k.get("notiz") or ""),
        "tag": 2 if k.get("abholung") == 2 else 1, "bezahlt": int(bool(k.get("bezahlt"))),
        "mengen": [_zahl(k.get(m)) for m in ("ganze", "halbe", "viertel", "innereien")],
        "wunsch": [_zahl(wunsch.get(w)) for w in ("unter3", "3bis35", "ueber35", "egal")],
        "wiegungen": [g for g in (round(_zahl(z)) for z in zeilen) if g > 0], "zusaetze": posten,
    }


def importiere_periode(db: Datenbank, pfad: Path) -> str:
    name = Path(pfad).stem
    preis, tag1, tag2, kunden = lies(pfad)
    db._pruefe_periodenname(name)
    felder = ", ".join((*MENGEN, *WUNSCH))
    with db.v:
        p = db.v.execute("INSERT INTO perioden (name, kilopreis_cent, tag1, tag2, erstellt_am) VALUES (?,?,?,?,?)",
                         (name, preis, tag1, tag2, jetzt())).lastrowid
        for k in kunden:
            b = db.v.execute(
                f"INSERT INTO bestellungen (periode_id, name, tag, notiz, bezahlt, {felder}) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (p, k["name"], k["tag"], k["notiz"], k["bezahlt"], *k["mengen"], *k["wunsch"])).lastrowid
            db.v.executemany("INSERT INTO wiegungen (bestellung_id, gramm) VALUES (?, ?)", [(b, g) for g in k["wiegungen"]])
            db.v.executemany("INSERT INTO zusaetze (bestellung_id, bezeichnung, cent) VALUES (?, ?, ?)",
                             [(b, *z) for z in k["zusaetze"]])
    return name


def importiere_stamm(db: Datenbank, pfad: Path) -> int:
    """Übernimmt Namen und Notizen (z.B. aus AAA Blanco.db). Vorhandene Namen werden übersprungen."""
    vorhanden = {k["name"].casefold() for k in db.kunden()}
    neu = 0
    with db.v:
        for k in lies(pfad)[3]:
            if k["name"] and k["name"].casefold() not in vorhanden:
                vorhanden.add(k["name"].casefold())
                db.v.execute("INSERT INTO kunden (name, notiz) VALUES (?, ?)", (k["name"], k["notiz"]))
                neu += 1
    return neu
