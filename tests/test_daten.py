import json
import sqlite3
import threading
from pathlib import Path

import openpyxl
import pytest
from conftest import wert

from haehnchen import Hinweis, excel, sicherung, v1_import
from haehnchen.api import Api
from haehnchen.auswertung import auswertung, sortiert


def periode(api, name="P1", preis=1150, stamm=True):
    return wert(api.periode_anlegen(name, preis, "Freitag", "Samstag", stamm))["periode"]


def test_ablauf_wiegen_drucken_loeschen(api, drucker):
    p = periode(api, stamm=False)
    b = wert(api.bestellung_anlegen(p["id"], "Becker, Anna"))
    b.update(ganz=2, halbiert=0.5, tag=2, notiz="ruft an", bezahlt=True, wunsch=[1, 0, 0, 1.5], zusaetze=[{"bezeichnung": "Honig", "cent": 650}, {"bezeichnung": "", "cent": 0}])
    wert(api.bestellung_speichern(b))
    w = wert(api.wiegen(b["id"], 2950))
    assert w["cent"] == 3393 and not w["gedruckt"] and not drucker.jobs
    assert wert(api.bon_drucken(w["id"]))["gedruckt"]
    assert b"33.93 EUR" in drucker.jobs[0] and b"Becker, Anna" in drucker.jobs[0]
    neu = wert(api.stand())["periode"]["bestellungen"][0]
    assert (neu["ganz"], neu["halbiert"], neu["tag"], neu["bezahlt"], neu["wunsch"]) == (2, 0.5, 2, True, [1, 0, 0, 1.5])
    assert neu["zusaetze"] == [{"bezeichnung": "Honig", "cent": 650}]
    wert(api.loeschen("wiegungen", w["id"]))
    assert not wert(api.stand())["periode"]["bestellungen"][0]["wiegungen"]
    assert wert(api.zurueckholen("wiegungen", w["id"]))["periode"]["bestellungen"][0]["wiegungen"][0]["gedruckt"]


def test_druckfehler_laesst_gewicht_stehen(api, drucker):
    p = periode(api, stamm=False)
    b = wert(api.bestellung_anlegen(p["id"], "X"))
    w = wert(api.wiegen(b["id"], 1000))
    drucker.defekt = True
    assert "eingeschaltet" in api.bon_drucken(w["id"])["fehler"]
    w2 = wert(api.stand())["periode"]["bestellungen"][0]["wiegungen"][0]
    assert w2["gramm"] == 1000 and w2["gedruckt"] is None


def test_kundenstamm_und_neue_periode(api):
    k = wert(api.kunde_anlegen("Vogt, Karin", "nach 17 Uhr"))
    wert(api.kunde_anlegen("", ""))
    p = periode(api)
    assert [(b["name"], b["notiz"]) for b in p["bestellungen"]] == [("Vogt, Karin", "nach 17 Uhr")]
    wert(api.kunde_speichern(k, "Anders", "", ""))
    assert wert(api.stand())["periode"]["bestellungen"][0]["name"] == "Vogt, Karin"
    assert wert(api.stand())["perioden"][0]["bestellungen"] == 0
    assert periode(api, "leer", stamm=False)["bestellungen"] == []


def test_telefon_bleibt_im_kundenstamm(api):
    k = wert(api.kunde_anlegen("Vogt, Karin", "nach 17 Uhr"))
    wert(api.kunde_speichern(k, "Vogt, Karin", "nach 17 Uhr", " 0171 2345678 "))
    p = periode(api)
    assert wert(api.stand())["kunden"][0]["telefon"] == "0171 2345678"
    assert p["bestellungen"][0]["notiz"] == "nach 17 Uhr"
    assert "2345678" not in str(p)


def test_alte_datenbank_bekommt_telefon(tmp_path):
    import sqlite3
    from haehnchen.datenbank import MIGRATIONEN, Datenbank
    v = sqlite3.connect(tmp_path / "alt.db")
    v.executescript(MIGRATIONEN[0] + "INSERT INTO kunden (name, notiz) VALUES ('Vogt, Karin', 'x'); PRAGMA user_version = 1;")
    v.close()
    d = Datenbank(tmp_path / "alt.db")
    assert d.kunden() == [{"id": 1, "name": "Vogt, Karin", "notiz": "x", "telefon": ""}]
    d.schliessen()


@pytest.mark.parametrize("args,text", [(("P1", 1150, "a", "b"), "gibt es schon"), ((" ", 1150, "a", "b"), "Namen"), (("x", 0, "a", "b"), "Kilopreis"),
                                       (("x", 100, "", "b"), "Tage"), (("x", 100, "a", "A"), "verschiedene")])
def test_pruefungen(api, args, text):
    periode(api)
    assert text in api.periode_anlegen(*args, False)["fehler"]


def test_name_der_in_anderem_steckt(api):  # in V1 wurde das abgelehnt
    periode(api, "11_2026")
    periode(api, "1_2026")


def test_preis_aendern(api):
    p = periode(api, stamm=False)
    b = wert(api.bestellung_anlegen(p["id"], "X"))
    wert(api.wiegen(b["id"], 2000))
    s = wert(api.einstellungen_speichern({"id": p["id"], "name": "Neu", "kilopreis_cent": 1200, "tage": ["Do", "Fr"]}, "Bondrucker", False))
    assert s["periode"]["bestellungen"][0]["wiegungen"][0]["cent"] == 2400 and s["periode"]["tage"] == ["Do", "Fr"] and s["perioden"][0]["name"] == "Neu"


def test_periode_loeschen_und_zurueck(api):
    a, b = periode(api, "A"), periode(api, "B")
    wert(api.loeschen("perioden", b["id"]))
    assert wert(api.stand())["periode"]["name"] == "A"
    periode(api, "B")
    assert "gibt es schon" in api.zurueckholen("perioden", b["id"])["fehler"]


def test_ungueltiges_wird_abgelehnt(api):
    p = periode(api, stamm=False)
    b = wert(api.bestellung_anlegen(p["id"], "X"))
    for g in (0, -5, 2.5, "3", 10**7):
        assert not api.wiegen(b["id"], g)["ok"]
    for m in (-1, None, float("nan"), "zwei"):
        assert not api.bestellung_speichern({**b, "ganz": m})["ok"]
    assert not api.loeschen("einstellungen", 1)["ok"]


def test_gleichzeitige_aufrufe(api):
    p = periode(api, stamm=False)
    b = wert(api.bestellung_anlegen(p["id"], "X"))
    t = [threading.Thread(target=api.wiegen, args=(b["id"], i + 1)) for i in range(20)]
    [x.start() for x in t]; [x.join() for x in t]
    assert len(wert(api.stand())["periode"]["bestellungen"][0]["wiegungen"]) == 20


def test_sicherung(api, monkeypatch):
    p = periode(api, "Alt", stamm=False)
    api._sichere(); api._sichere()
    kopien = wert(api.einstellungen())["sicherungen"]
    assert len(kopien) == 1
    alt = api._sicherungen / kopien[0]["datei"]
    alt.rename(alt.with_name("haehnchen_2026-01-01_10-00-00.db"))
    periode(api, "Neu")
    s = wert(api.sicherung_zurueckholen("haehnchen_2026-01-01_10-00-00.db"))
    assert [x["name"] for x in s["perioden"]] == ["Alt"]
    assert len(wert(api.einstellungen())["sicherungen"]) == 2  # Stand davor ist noch da
    (api._sicherungen / "haehnchen_2025-01-01_10-00-00.db").write_bytes(b"kaputt" * 100)
    assert not api.sicherung_zurueckholen("haehnchen_2025-01-01_10-00-00.db")["ok"]
    assert [x["name"] for x in wert(api.stand())["perioden"]] == ["Alt"]
    assert not api.sicherung_zurueckholen("..\\haehnchen.db")["ok"]


def test_sicherung_auf_dem_pc(api, tmp_path, monkeypatch):
    monkeypatch.setattr(sicherung, "pc_ordner", lambda: tmp_path / "pc")
    api._sichere(); assert not (tmp_path / "pc").exists()
    wert(api.einstellungen_speichern(None, "", True))
    assert wert(api.einstellungen())["pc_sicherung"] and len(sicherung.liste(tmp_path / "pc")) == 1
    api._sichere(); assert len(sicherung.liste(tmp_path / "pc")) == 1  # nichts geändert, keine neue Kopie


def test_daten_bleiben_nach_neustart(api, tmp_path):
    periode(api, "Bleibt")
    api._db.schliessen()
    b = Api(tmp_path / "daten")
    assert wert(b.stand())["periode"]["name"] == "Bleibt"
    b._db.schliessen()
    api._db.oeffnen()


def alte_db(pfad, kunden, preis=8.5):
    v = sqlite3.connect(pfad)
    v.execute("CREATE TABLE allgemein (kilopreis NUMERIC, ersterTag TEXT, zweiterTag TEXT)")
    v.execute("CREATE TABLE kunden (kundenid INTEGER PRIMARY KEY, jsonfile TEXT)")
    v.execute("INSERT INTO allgemein VALUES (?, 'Freitag', 'Samstag')", (preis,))
    v.executemany("INSERT INTO kunden (jsonfile) VALUES (?)", [(json.dumps(k),) for k in kunden])
    v.commit(); v.close()


def test_v1_einlesen(api, tmp_path):
    alte_db(tmp_path / "2021 Juni.db", [
        {"name": "Alt, A", "ganze": 1, "halbe": "2", "viertel": 0, "innereien": 1, "abholung": 0, "zeilen": [2500.0, 0, 3000], "zusatzBezeichnung": "Honig", "zusatzPreis": "6.5", "abos": 1},
        {"name": "Neu, B", "ganze": 0.5, "abholung": 2, "bezahlt": True, "zusaetze": [{"bezeichnung": "Rabatt", "preis": -2}], "gewichtswunsch": {"egal": 1}, "notiz": None}])
    (tmp_path / "quatsch.db").write_bytes(b"nein")
    r = wert(Api.v1_einlesen.__wrapped__ and {"ok": True, "wert": api._importiere([str(tmp_path / "2021 Juni.db"), str(tmp_path / "quatsch.db")])})
    assert r["neu"] == ["2021 Juni"] and "keine Datenbank" in r["fehler"][0]
    a, b = r["stand"]["periode"]["bestellungen"]
    assert (a["halbiert"], a["tag"], [w["gramm"] for w in a["wiegungen"]], a["zusaetze"]) == (2, 1, [2500, 3000], [{"bezeichnung": "Honig", "cent": 650}])
    assert (b["ganz"], b["tag"], b["bezahlt"], b["zusaetze"][0]["cent"], b["wunsch"]) == (0.5, 2, True, -200, [0, 0, 0, 1])
    with pytest.raises(Hinweis, match="gibt es schon"):
        v1_import.importiere_periode(api._db, tmp_path / "2021 Juni.db")


def test_excel(api, tmp_path):
    p = periode(api, stamm=False)
    for name, tag, g in (("Zett, Z", 1, [2000]), ("Äpfel, A", 2, [3000, 3100]), ("=1+1", 1, []), ("Leer", 1, None)):
        b = wert(api.bestellung_anlegen(p["id"], name))
        if g is None: continue
        b.update(ganz=len(g) or 1, tag=tag, zusaetze=[{"bezeichnung": "Honig", "cent": 500}] if tag == 2 else [])
        wert(api.bestellung_speichern(b))
        for x in g: wert(api.wiegen(b["id"], x))
    p = wert(api.stand())["periode"]
    excel.schreibe(p, tmp_path / "x.xlsx")
    s = openpyxl.load_workbook(tmp_path / "x.xlsx", data_only=True)["Bestellungen"]
    assert [s.cell(r, 1).value for r in range(5, 9)] == ["=1+1", "Äpfel, A", "Zett, Z", "Summe"]
    assert s["M8"].value == pytest.approx((3450 + 3565 + 2300 + 500) / 100)
    assert s.page_setup.orientation == "landscape" and s.print_title_rows == "$4:$4"
    a = auswertung(p["bestellungen"])
    assert a["schnitt"] == 2700 and a["stueck"] == 4 and a["je_tag"] == [2, 2]


def test_echte_alte_daten(api):
    """Alle Verkäufe aus V1: Summen müssen stimmen. Liest nur, schreibt nur in den Testordner."""
    ordner = Path.home() / "Desktop" / "Hähnchen" / "Hähnchen Bestellung und Verkauf"
    dateien = sorted(ordner.rglob("*.db")) if ordner.is_dir() else []
    if not dateien: pytest.skip("keine alten Daten auf diesem PC")
    r = api._importiere([str(d) for d in dateien])
    assert not r["fehler"] and len(r["neu"]) == len(dateien)
    for d in dateien:
        with sqlite3.connect(d.as_uri() + "?mode=ro", uri=True) as v:
            preis = v.execute("SELECT kilopreis FROM allgemein").fetchone()[0]
            alt = [json.loads(z[0]) for z in v.execute("SELECT jsonfile FROM kunden")]
        pid = next(p["id"] for p in r["stand"]["perioden"] if p["name"] == d.stem)
        a = auswertung(api._db.periode(pid)["bestellungen"])
        assert a["gramm"] == sum(sum(k["zeilen"]) for k in alt), d.name
        assert a["stueck"] == sum(float(k["ganze"] or 0) + float(k["halbe"] or 0) + float(k["viertel"] or 0) for k in alt)
        # jeder Bon ist auf Cent gerundet, V1 rundete erst die Gesamtsumme
        bons = sum(len(k["zeilen"]) for k in alt)
        assert abs(a["haehnchen_cent"] - a["gramm"] / 1000 * preis * 100) <= bons * 0.5 + 0.01
