"""Programmstart: ein Fenster, keine Konsole, kein Server."""
import ctypes
import logging
import sys
import threading
import time
import winreg
from logging.handlers import RotatingFileHandler

from . import Hinweis
from .api import Api
from .pfade import daten_ordner, oberflaeche

TITEL = "Hähnchenprogramm"
log = logging.getLogger("haehnchen")


def meldung(text):
    ctypes.windll.user32.MessageBoxW(None, text, TITEL, 0x10 | 0x10000)


def programmfenster():
    """Nur das eigene Fenster, nicht z.B. ein Explorer-Ordner mit demselben Namen."""
    import win32gui
    gefunden = []

    def pruefe(fenster, _):
        if win32gui.GetWindowText(fenster) == TITEL and win32gui.GetClassName(fenster).startswith("WindowsForms"):
            gefunden.append(fenster)
    win32gui.EnumWindows(pruefe, None)
    return gefunden[0] if gefunden else None


def laeuft_schon():
    """Beim zweiten Doppelklick kommt das offene Fenster nach vorn."""
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    laeuft_schon.griff = k.CreateMutexW(None, False, "Haehnchenprogramm_V2")
    if ctypes.get_last_error() != 183:  # ERROR_ALREADY_EXISTS
        return False
    fenster = programmfenster()
    if fenster:
        import win32gui
        if win32gui.IsIconic(fenster):
            win32gui.ShowWindow(fenster, 9)
        try:
            win32gui.SetForegroundWindow(fenster)
        except win32gui.error:
            pass  # Windows erlaubt das nicht immer, dann blinkt es nur
    return True


def webview2_da():
    schluessel = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
    for wurzel, pfad in ((winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\WOW6432Node\\"), (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\"),
                         (winreg.HKEY_CURRENT_USER, "Software\\")):
        try:
            with winreg.OpenKey(wurzel, pfad + schluessel) as s:
                if winreg.QueryValueEx(s, "pv")[0] not in ("", "0.0.0.0"):
                    return True
        except OSError:
            pass
    return False


def main():
    if laeuft_schon():
        return
    try:
        daten = daten_ordner()
        handler = RotatingFileHandler(daten / "fehler.log", maxBytes=500_000, backupCount=1, encoding="utf-8", delay=True)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        handler.setLevel(logging.WARNING)
        logging.getLogger().addHandler(handler)
        api = Api(daten)
    except Hinweis as e:
        return meldung(str(e))
    except Exception as e:
        log.exception("Start")
        return meldung(f"Die Daten konnten nicht geöffnet werden.\n\nIst der USB-Stick schreibgeschützt oder voll?\n\n{e}")
    if not webview2_da():
        return meldung("Auf diesem PC fehlt „Microsoft Edge WebView2“.\n\nBitte bei Microsoft herunterladen "
                       "(im Internet nach „WebView2 Runtime“ suchen), installieren und das Programm neu starten.")
    api._sichere()

    import webview
    fenster = webview.create_window(TITEL, url=oberflaeche().as_uri(), js_api=api, width=1320, height=860,
                                    min_size=(720, 560), maximized=True, background_color="#FFFFFF", text_select=True)
    api._fenster = fenster
    zustand = {"fertig": False}

    def schliessen():
        # Erst die letzten Eingaben speichern lassen, dann wirklich zumachen.
        if zustand["fertig"]:
            return True

        def ende():
            try:
                fenster.evaluate_js("window.vorEnde && window.vorEnde()")
                time.sleep(0.25)
            except Exception:
                log.exception("Schließen")
            zustand["fertig"] = True
            fenster.destroy()
        threading.Thread(target=ende, daemon=True).start()
        return False

    fenster.events.closing += schliessen
    webview.start(gui="edgechromium")
    api._sichere()
    with api._sperre:
        api._db.schliessen()


if __name__ == "__main__":
    sys.exit(main())
