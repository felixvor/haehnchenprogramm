"""SQLite-Datenbank: Schema, Migrationen und alle Abfragen."""
import math
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from . import Hinweis
from .preis import preis_cent

DATEI = "haehnchen.db"

# Jeder Eintrag hebt PRAGMA user_version um eins. Bestehende Einträge nie ändern, nur anhängen.
MIGRATIONEN = [
    """
    CREATE TABLE einstellungen (schluessel TEXT PRIMARY KEY, wert TEXT NOT NULL);
    CREATE TABLE kunden (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL DEFAULT '', notiz TEXT NOT NULL DEFAULT '',
        geloescht_am TEXT);
    CREATE TABLE perioden (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL, kilopreis_cent INTEGER NOT NULL,
        tag1 TEXT NOT NULL, tag2 TEXT NOT NULL, erstellt_am TEXT NOT NULL, geloescht_am TEXT);
    CREATE TABLE bestellungen (
        id INTEGER PRIMARY KEY,
        periode_id INTEGER NOT NULL REFERENCES perioden(id) ON DELETE CASCADE,
        kunde_id INTEGER REFERENCES kunden(id) ON DELETE SET NULL,
        name TEXT NOT NULL DEFAULT '', tag INTEGER NOT NULL DEFAULT 1 CHECK (tag IN (1, 2)),
        ganz REAL NOT NULL DEFAULT 0, halbiert REAL NOT NULL DEFAULT 0,
        geviertelt REAL NOT NULL DEFAULT 0, innereien REAL NOT NULL DEFAULT 0,
        wunsch_unter3 REAL NOT NULL DEFAULT 0, wunsch_3bis35 REAL NOT NULL DEFAULT 0,
        wunsch_ueber35 REAL NOT NULL DEFAULT 0, wunsch_egal REAL NOT NULL DEFAULT 0,
        notiz TEXT NOT NULL DEFAULT '', bezahlt INTEGER NOT NULL DEFAULT 0, geloescht_am TEXT);
    CREATE INDEX bestellungen_periode ON bestellungen(periode_id);
    CREATE TABLE wiegungen (
        id INTEGER PRIMARY KEY,
        bestellung_id INTEGER NOT NULL REFERENCES bestellungen(id) ON DELETE CASCADE,
        gramm INTEGER NOT NULL CHECK (gramm > 0), gewogen_am TEXT, geloescht_am TEXT);
    CREATE INDEX wiegungen_bestellung ON wiegungen(bestellung_id);
    CREATE TABLE bons (
        id INTEGER PRIMARY KEY,
        wiegung_id INTEGER NOT NULL REFERENCES wiegungen(id) ON DELETE CASCADE,
        text TEXT NOT NULL, drucker TEXT NOT NULL, gedruckt_am TEXT NOT NULL);
    CREATE INDEX bons_wiegung ON bons(wiegung_id);
    CREATE TABLE zusaetze (
        id INTEGER PRIMARY KEY,
        bestellung_id INTEGER NOT NULL REFERENCES bestellungen(id) ON DELETE CASCADE,
        bezeichnung TEXT NOT NULL DEFAULT '', cent INTEGER NOT NULL DEFAULT 0);
    CREATE INDEX zusaetze_bestellung ON zusaetze(bestellung_id);
    """,
    "ALTER TABLE kunden ADD COLUMN telefon TEXT NOT NULL DEFAULT '';",
]

MENGEN = ("ganz", "halbiert", "geviertelt", "innereien")
WUNSCH = ("wunsch_unter3", "wunsch_3bis35", "wunsch_ueber35", "wunsch_egal")
LOESCHBAR = ("kunden", "perioden", "bestellungen", "wiegungen")


def jetzt() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _menge(wert) -> float:
    try:
        zahl = float(wert)
    except (TypeError, ValueError):
        zahl = math.nan
    if not math.isfinite(zahl) or zahl < 0:
        raise Hinweis("Bitte nur Zahlen eintragen.")
    return zahl


class Datenbank:
    def __init__(self, pfad: Path):
        self.pfad = Path(pfad)
        self.v = None
        self.oeffnen()

    def oeffnen(self):
        v = sqlite3.connect(self.pfad, check_same_thread=False, timeout=5)
        v.row_factory = sqlite3.Row
        try:
            # Kein WAL: auf dem Stick soll nach jedem Speichern alles in einer Datei stehen.
            v.execute("PRAGMA journal_mode = DELETE")
            v.execute("PRAGMA synchronous = FULL")
            v.execute("PRAGMA foreign_keys = ON")
            stand = v.execute("PRAGMA user_version").fetchone()[0]
            if stand > len(MIGRATIONEN):
                raise Hinweis("Diese Daten stammen aus einer neueren Version des Programms.")
            for nr in range(stand, len(MIGRATIONEN)):
                v.executescript(f"BEGIN; {MIGRATIONEN[nr]} PRAGMA user_version = {nr + 1}; COMMIT;")
        except BaseException:
            v.close()
            raise
        self.v = v

    def schliessen(self):
        if self.v:
            self.v.close()
            self.v = None

    # ---------- Einstellungen ----------
    def einstellung(self, schluessel, vorgabe=""):
        z = self.v.execute("SELECT wert FROM einstellungen WHERE schluessel = ?", (schluessel,)).fetchone()
        return z["wert"] if z else vorgabe

    def setze_einstellung(self, schluessel, wert):
        with self.v:
            self.v.execute("INSERT INTO einstellungen VALUES (?, ?) ON CONFLICT(schluessel) DO UPDATE SET wert = excluded.wert",
                           (schluessel, str(wert)))

    # ---------- Löschen mit Rückgängig ----------
    def loesche(self, tabelle, id):
        assert tabelle in LOESCHBAR
        with self.v:
            self.v.execute(f"UPDATE {tabelle} SET geloescht_am = ? WHERE id = ?", (jetzt(), id))

    def hole_zurueck(self, tabelle, id):
        assert tabelle in LOESCHBAR
        if tabelle == "perioden":
            z = self.v.execute("SELECT name FROM perioden WHERE id = ?", (id,)).fetchone()
            self._pruefe_periodenname(z["name"], id)
        with self.v:
            self.v.execute(f"UPDATE {tabelle} SET geloescht_am = NULL WHERE id = ?", (id,))

    def raeume_auf(self, tage=30):
        """Gelöschtes bleibt 30 Tage in der Datei und verschwindet dann endgültig."""
        grenze = (datetime.now() - timedelta(days=tage)).isoformat(timespec="seconds")
        with self.v:
            for t in LOESCHBAR:
                self.v.execute(f"DELETE FROM {t} WHERE geloescht_am < ?", (grenze,))

    # ---------- Kundenstamm ----------
    def kunden(self):
        return [dict(z) for z in self.v.execute("SELECT id, name, notiz, telefon FROM kunden WHERE geloescht_am IS NULL")]

    def neuer_kunde(self, name="", notiz=""):
        with self.v:
            return self.v.execute("INSERT INTO kunden (name, notiz) VALUES (?, ?)", (name.strip(), notiz)).lastrowid

    def speichere_kunde(self, id, name, notiz, telefon):
        with self.v:
            self.v.execute("UPDATE kunden SET name = ?, notiz = ?, telefon = ? WHERE id = ?", (name.strip(), notiz, telefon.strip(), id))

    # ---------- Perioden ----------
    def perioden(self):
        return [dict(z) for z in self.v.execute("""
            SELECT p.id, p.name, p.kilopreis_cent, p.tag1, p.tag2,
              (SELECT count(*) FROM bestellungen b WHERE b.periode_id = p.id AND b.geloescht_am IS NULL AND (
                 b.ganz + b.halbiert + b.geviertelt + b.innereien > 0
                 OR EXISTS (SELECT 1 FROM wiegungen w WHERE w.bestellung_id = b.id AND w.geloescht_am IS NULL)
                 OR EXISTS (SELECT 1 FROM zusaetze z WHERE z.bestellung_id = b.id))) AS bestellungen
            FROM perioden p WHERE p.geloescht_am IS NULL ORDER BY p.erstellt_am DESC, p.id DESC""")]

    def _pruefe_periodenname(self, name, ausser=None):
        for p in self.perioden():
            if p["name"].casefold() == name.casefold() and p["id"] != ausser:
                raise Hinweis(f"Eine Periode „{name}“ gibt es schon.")

    def _pruefe_periode(self, name, kilopreis_cent, tag1, tag2, ausser=None):
        name, tag1, tag2 = name.strip(), tag1.strip(), tag2.strip()
        if not name:
            raise Hinweis("Bitte einen Namen für die Periode eintragen.")
        if not isinstance(kilopreis_cent, int) or not 0 < kilopreis_cent < 100000:
            raise Hinweis("Bitte einen Kilopreis eintragen, zum Beispiel 11,50.")
        if not tag1 or not tag2:
            raise Hinweis("Bitte beide Tage benennen.")
        if tag1.casefold() == tag2.casefold():
            raise Hinweis("Die beiden Tage brauchen verschiedene Namen.")
        self._pruefe_periodenname(name, ausser)
        return name, kilopreis_cent, tag1, tag2

    def neue_periode(self, name, kilopreis_cent, tag1, tag2, mit_stamm=True):
        werte = self._pruefe_periode(name, kilopreis_cent, tag1, tag2)
        with self.v:
            id = self.v.execute("INSERT INTO perioden (name, kilopreis_cent, tag1, tag2, erstellt_am) VALUES (?,?,?,?,?)",
                                (*werte, jetzt())).lastrowid
            if mit_stamm:  # die Telefonnummer bleibt absichtlich nur im Kundenstamm
                self.v.execute("""INSERT INTO bestellungen (periode_id, kunde_id, name, notiz)
                    SELECT ?, id, name, notiz FROM kunden WHERE geloescht_am IS NULL AND name <> ''""", (id,))
        return id

    def speichere_periode(self, id, name, kilopreis_cent, tag1, tag2):
        werte = self._pruefe_periode(name, kilopreis_cent, tag1, tag2, id)
        with self.v:
            self.v.execute("UPDATE perioden SET name = ?, kilopreis_cent = ?, tag1 = ?, tag2 = ? WHERE id = ?", (*werte, id))

    def periode(self, id):
        """Eine Periode mit allen Bestellungen, so wie die Oberfläche sie braucht."""
        p = self.v.execute("SELECT * FROM perioden WHERE id = ? AND geloescht_am IS NULL", (id,)).fetchone()
        if not p:
            return None
        liste = {z["id"]: self._bestellung(z) for z in self.v.execute(
            "SELECT * FROM bestellungen WHERE periode_id = ? AND geloescht_am IS NULL", (id,))}
        for w in self.v.execute("""
                SELECT w.id, w.bestellung_id, w.gramm, (SELECT max(gedruckt_am) FROM bons WHERE wiegung_id = w.id) AS gedruckt
                FROM wiegungen w JOIN bestellungen b ON b.id = w.bestellung_id
                WHERE b.periode_id = ? AND w.geloescht_am IS NULL ORDER BY w.id""", (id,)):
            if w["bestellung_id"] in liste:
                liste[w["bestellung_id"]]["wiegungen"].append(self._wiegung(w, p["kilopreis_cent"]))
        for z in self.v.execute("""SELECT z.* FROM zusaetze z JOIN bestellungen b ON b.id = z.bestellung_id
                                   WHERE b.periode_id = ? ORDER BY z.id""", (id,)):
            if z["bestellung_id"] in liste:
                liste[z["bestellung_id"]]["zusaetze"].append({"bezeichnung": z["bezeichnung"], "cent": z["cent"]})
        return {"id": p["id"], "name": p["name"], "kilopreis_cent": p["kilopreis_cent"],
                "tage": [p["tag1"], p["tag2"]], "bestellungen": list(liste.values())}

    @staticmethod
    def _wiegung(w, kilopreis_cent):
        return {"id": w["id"], "gramm": w["gramm"], "cent": preis_cent(w["gramm"], kilopreis_cent), "gedruckt": w["gedruckt"]}

    @staticmethod
    def _bestellung(z):
        return {"id": z["id"], "name": z["name"], "tag": z["tag"], **{m: z[m] for m in MENGEN},
                "wunsch": [z[w] for w in WUNSCH], "notiz": z["notiz"], "bezahlt": bool(z["bezahlt"]),
                "wiegungen": [], "zusaetze": []}

    # ---------- Bestellungen ----------
    def neue_bestellung(self, periode_id, name=""):
        with self.v:
            id = self.v.execute("INSERT INTO bestellungen (periode_id, name) VALUES (?, ?)", (periode_id, name.strip())).lastrowid
        return self._bestellung(self.v.execute("SELECT * FROM bestellungen WHERE id = ?", (id,)).fetchone())

    def speichere_bestellung(self, b):
        """Speichert alle Eingabefelder einer Bestellung samt Zusätzen in einem Schritt."""
        if b["tag"] not in (1, 2):
            raise Hinweis("Bitte einen Abholtag wählen.")
        mengen = [_menge(b[m]) for m in MENGEN] + [_menge(w) for w in b["wunsch"]]
        zusaetze = [(b["id"], str(z["bezeichnung"]).strip(), int(z["cent"])) for z in b["zusaetze"]
                    if str(z["bezeichnung"]).strip() or z["cent"]]
        felder = ", ".join(f"{f} = ?" for f in (*MENGEN, *WUNSCH))
        with self.v:
            n = self.v.execute(f"UPDATE bestellungen SET name = ?, tag = ?, notiz = ?, bezahlt = ?, {felder} WHERE id = ?",
                               (b["name"].strip(), b["tag"], b["notiz"], int(bool(b["bezahlt"])), *mengen, b["id"])).rowcount
            if n != 1:
                raise Hinweis("Diese Bestellung gibt es nicht mehr.")
            self.v.execute("DELETE FROM zusaetze WHERE bestellung_id = ?", (b["id"],))
            self.v.executemany("INSERT INTO zusaetze (bestellung_id, bezeichnung, cent) VALUES (?, ?, ?)", zusaetze)

    # ---------- Wiegen ----------
    def neue_wiegung(self, bestellung_id, gramm):
        if not isinstance(gramm, int) or not 0 < gramm < 1_000_000:
            raise Hinweis("Bitte ein Gewicht in Gramm eintragen.")
        with self.v:
            id = self.v.execute("INSERT INTO wiegungen (bestellung_id, gramm, gewogen_am) VALUES (?, ?, ?)",
                                (bestellung_id, gramm, jetzt())).lastrowid
        return self.wiegung(id)

    def wiegung(self, id):
        w = self.v.execute("""SELECT w.id, w.gramm, p.kilopreis_cent, b.name,
                (SELECT max(gedruckt_am) FROM bons WHERE wiegung_id = w.id) AS gedruckt
            FROM wiegungen w JOIN bestellungen b ON b.id = w.bestellung_id JOIN perioden p ON p.id = b.periode_id
            WHERE w.id = ?""", (id,)).fetchone()
        return {**self._wiegung(w, w["kilopreis_cent"]), "name": w["name"], "kilopreis_cent": w["kilopreis_cent"]}

    def merke_bon(self, wiegung_id, text, drucker):
        with self.v:
            self.v.execute("INSERT INTO bons (wiegung_id, text, drucker, gedruckt_am) VALUES (?,?,?,?)",
                           (wiegung_id, text, drucker, jetzt()))
