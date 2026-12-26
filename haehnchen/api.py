"""Alles, was die Oberfläche aufrufen kann. Jede Methode antwortet mit
{"ok": True, "wert": ...} oder {"ok": False, "fehler": Text}."""
import functools
import logging
import os
import re
import sqlite3
import threading
from datetime import datetime
from pathlib import Path

from . import VERSION, Hinweis, bon, excel, sicherung, v1_import
from .datenbank import DATEI, LOESCHBAR, Datenbank

log = logging.getLogger("haehnchen")


def aufruf(methode):
    @functools.wraps(methode)
    def innen(self, *args):
        with self._sperre:
            try:
                return {"ok": True, "wert": methode(self, *args)}
            except Hinweis as e:
                return {"ok": False, "fehler": str(e)}
            except (sqlite3.OperationalError, OSError):
                log.exception("Zugriff fehlgeschlagen: %s", methode.__name__)
                return {"ok": False, "fehler": "Speichern oder Lesen hat nicht geklappt. Steckt der USB-Stick noch?"}
            except Exception:
                log.exception("Fehler in %s", methode.__name__)
                return {"ok": False, "fehler": "Da ist etwas schiefgegangen. Einzelheiten stehen in daten\\fehler.log."}
    return innen


class Api:
    # Attribute mit Unterstrich, damit pywebview sie nicht nach außen gibt
    def __init__(self, daten: Path):
        self._sperre = threading.RLock()
        self._daten = Path(daten)
        self._db = Datenbank(self._daten / DATEI)
        self._db.raeume_auf()
        self._fenster = None
        self._letzte_datei = None

    # ---------- intern ----------
    @property
    def _sicherungen(self):
        return self._daten / "sicherungen"

    def _sichere(self):
        """Fehler beim Sichern dürfen das Arbeiten nie verhindern."""
        with self._sperre:
            ziele = [self._sicherungen]
            if self._db.einstellung("pc_sicherung") == "1":
                ziele.append(sicherung.pc_ordner())
            for ziel in ziele:
                try:
                    sicherung.sichere(self._db.pfad, ziel)
                except Exception:
                    log.exception("Sicherung nach %s fehlgeschlagen", ziel)

    def _aktuelle_periode(self):
        """Zuletzt geöffnete Periode, sonst die neueste."""
        try:
            p = self._db.periode(int(self._db.einstellung("periode", "0")))
        except ValueError:
            p = None
        if not p:
            alle = self._db.perioden()
            p = self._db.periode(alle[0]["id"]) if alle else None
        return p

    def _stand(self):
        return {"version": VERSION, "perioden": self._db.perioden(), "kunden": self._db.kunden(), "periode": self._aktuelle_periode()}

    # ---------- Start ----------
    @aufruf
    def stand(self):
        return self._stand()

    # ---------- Perioden ----------
    @aufruf
    def periode_oeffnen(self, id):
        self._db.setze_einstellung("periode", id)
        return self._stand()

    @aufruf
    def periode_anlegen(self, name, kilopreis_cent, tag1, tag2, mit_stamm):
        self._db.setze_einstellung("periode", self._db.neue_periode(name, kilopreis_cent, tag1, tag2, mit_stamm))
        return self._stand()

    # ---------- Löschen und Rückgängig ----------
    @aufruf
    def loeschen(self, tabelle, id):
        if tabelle not in LOESCHBAR:
            raise Hinweis("Das kann nicht gelöscht werden.")
        self._db.loesche(tabelle, id)

    @aufruf
    def zurueckholen(self, tabelle, id):
        if tabelle not in LOESCHBAR:
            raise Hinweis("Das kann nicht zurückgeholt werden.")
        self._db.hole_zurueck(tabelle, id)
        return self._stand()

    # ---------- Kundenstamm ----------
    @aufruf
    def kunde_anlegen(self, name, notiz):
        return self._db.neuer_kunde(name, notiz)

    @aufruf
    def kunde_speichern(self, id, name, notiz, telefon):
        self._db.speichere_kunde(id, name, notiz, telefon)

    # ---------- Bestellungen ----------
    @aufruf
    def bestellung_anlegen(self, periode_id, name):
        return self._db.neue_bestellung(periode_id, name)

    @aufruf
    def bestellung_speichern(self, bestellung):
        self._db.speichere_bestellung(bestellung)

    # ---------- Wiegen und Bon ----------
    @aufruf
    def wiegen(self, bestellung_id, gramm):
        return self._db.neue_wiegung(bestellung_id, gramm)

    @aufruf
    def bon_drucken(self, wiegung_id):
        w = self._db.wiegung(wiegung_id)
        text = bon.bon_text(w["name"], w["gramm"], w["kilopreis_cent"], datetime.now())
        drucker = bon.drucke(text, self._db.einstellung("drucker"))
        self._db.merke_bon(wiegung_id, text, drucker)
        return self._db.wiegung(wiegung_id)

    @aufruf
    def testbon(self, drucker):
        return bon.drucke(bon.bon_text("Testbon", 1000, 1000, datetime.now()), drucker)

    # ---------- Einstellungen ----------
    @aufruf
    def einstellungen(self):
        try:
            drucker, standard = bon.drucker_liste(), bon.standarddrucker()
        except Exception:
            log.exception("Drucker nicht lesbar")
            drucker, standard = [], ""
        kopien = []
        for p in sicherung.liste(self._sicherungen):
            tag, h, m, _ = sicherung.MUSTER.match(p.name).groups()
            kopien.append({"datei": p.name, "text": f"{datetime.fromisoformat(tag):%d.%m.%Y}, {h}:{m} Uhr"})
        return {"drucker": self._db.einstellung("drucker"), "alle_drucker": drucker, "standarddrucker": standard,
                "pc_sicherung": self._db.einstellung("pc_sicherung") == "1",
                "sicherungen": kopien}

    @aufruf
    def einstellungen_speichern(self, periode, drucker, pc_sicherung):
        if periode:
            self._db.speichere_periode(periode["id"], periode["name"], periode["kilopreis_cent"], *periode["tage"])
        self._db.setze_einstellung("drucker", drucker)
        neu_an = pc_sicherung and self._db.einstellung("pc_sicherung") != "1"
        self._db.setze_einstellung("pc_sicherung", "1" if pc_sicherung else "0")
        if neu_an:
            self._sichere()  # gleich die erste Kopie, damit der Ordner sofort zu sehen ist
        return self._stand()

    @aufruf
    def sicherung_zurueckholen(self, datei):
        quelle = self._sicherungen / datei
        if not sicherung.MUSTER.match(datei) or not quelle.is_file():
            raise Hinweis("Diese Sicherung gibt es nicht mehr.")
        inhalt = quelle.read_bytes()
        self._sichere()  # der jetzige Stand bleibt als eigene Sicherung erhalten
        self._db.schliessen()
        alt = self._db.pfad.read_bytes()
        try:
            self._db.pfad.write_bytes(inhalt)
            self._db.oeffnen()
        except Exception:
            self._db.pfad.write_bytes(alt)
            self._db.oeffnen()
            raise
        return self._stand()

    # ---------- Dateien ----------
    @aufruf
    def excel_speichern(self, periode_id):
        import webview
        p = self._db.periode(periode_id)
        name = re.sub(r'[\\/:*?"<>|]', "-", "Hähnchen " + p["name"]) + ".xlsx"
        ziel = self._fenster.create_file_dialog(webview.FileDialog.SAVE, directory=str(Path.home() / "Documents"),
                                                save_filename=name, file_types=("Excel Datei (*.xlsx)",))
        if not ziel:
            return None
        ziel = Path(ziel if isinstance(ziel, str) else ziel[0])
        if ziel.suffix.lower() != ".xlsx":
            ziel = ziel.with_name(ziel.name + ".xlsx")
        try:
            excel.schreibe(p, ziel)
        except Exception as e:
            log.exception("Excel")
            raise Hinweis("Die Excel-Datei konnte nicht gespeichert werden. Ist sie noch in Excel geöffnet?") from e
        self._letzte_datei = ziel
        return ziel.name

    @aufruf
    def excel_oeffnen(self):
        if self._letzte_datei:
            try:
                os.startfile(self._letzte_datei)
            except OSError as e:
                raise Hinweis("Zum Öffnen ist auf diesem PC kein Excel eingerichtet.") from e

    @aufruf
    def v1_einlesen(self):
        import webview
        dateien = self._fenster.create_file_dialog(webview.FileDialog.OPEN, allow_multiple=True,
                                                   file_types=("Alte Datenbank (*.db)",))
        return self._importiere(dateien or [])

    def _importiere(self, dateien):
        neu, fehler = [], []
        for d in sorted(dateien):
            try:
                neu.append(v1_import.importiere_periode(self._db, Path(d)))
            except Hinweis as e:
                fehler.append(str(e))
        return {"neu": neu, "fehler": fehler, "stand": self._stand()}
