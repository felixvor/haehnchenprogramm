"""Bondruck. Text und Druckweg sind aus Version 1 (server.py, to_printer) übernommen.

NICHT "aufräumen": Leerzeichen und Leerzeilen gehören zum Bon. tests/test_bon.py
vergleicht die Bytes mit dem Original.
"""
import unicodedata

from . import Hinweis
from .preis import preis_text

# Buchstaben ohne Zerlegung in Grundbuchstabe + Akzent
ERSATZ = str.maketrans({"ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ı": "i", "œ": "oe", "Œ": "OE",
                        "ẞ": "ß", "€": "EUR", "–": "-", "—": "-", "‘": "'", "’": "'", "‚": ",",
                        "“": '"', "”": '"', "„": '"', "…": "..."})


def druckbar(text: str) -> str:
    """Ersetzt nur Zeichen, die der Drucker (latin-1) nicht kennt: š wird s, ł wird l.
    In Version 1 ist der Druck an solchen Namen gescheitert."""
    def zeichen(z):
        try:
            z.encode("latin-1")
            return z
        except UnicodeEncodeError:
            z = z.translate(ERSATZ)
            grund = "".join(c for c in unicodedata.normalize("NFKD", z) if not unicodedata.combining(c))
            return grund.encode("latin-1", "replace").decode("latin-1")
    return "".join(zeichen(z) for z in unicodedata.normalize("NFC", text))


def bon_text(name: str, gramm: int, kilopreis_cent: int, datum) -> str:
    if len(name) > 15:
        name = name.replace(" ", "\n")
    tag = "{}.{}.{}".format(datum.day, datum.month, datum.year)
    return "\n\n\n\n\n\n\n\n Vielen Dank für Ihren Einkauf :-) \n \n \n {} \n------------------\n \n \n Gewicht: \n         {} gramm \n Preis: \n \n         {} EUR \n----------------\n \n {} \n \n".format(
        tag, gramm, preis_text(gramm, kilopreis_cent), druckbar(name))


def drucker_liste() -> list[str]:
    import win32print
    arten = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    return sorted(d[2] for d in win32print.EnumPrinters(arten))


def standarddrucker() -> str:
    import win32print
    try:
        return win32print.GetDefaultPrinter()
    except Exception:
        return ""


def drucke(text: str, drucker: str = "") -> str:
    """Schickt den Text an den Drucker. Ohne Angabe an den Windows-Standarddrucker (wie V1)."""
    import win32print
    drucker = drucker or standarddrucker()
    if not drucker:
        raise Hinweis("In Windows ist kein Standarddrucker eingestellt.")
    daten = bytes(text, encoding="latin-1")
    try:
        griff = win32print.OpenPrinter(drucker)
    except Exception as e:
        raise Hinweis(f"Der Drucker „{drucker}“ wurde nicht gefunden. Ist er angeschlossen?") from e
    try:
        win32print.StartDocPrinter(griff, 1, ("Hähnchenprogramm", None, "TEXT"))
        try:
            win32print.StartPagePrinter(griff)
            win32print.WritePrinter(griff, daten)
            win32print.EndPagePrinter(griff)
        finally:
            win32print.EndDocPrinter(griff)
    except Exception as e:
        raise Hinweis(f"Der Drucker „{drucker}“ nimmt den Bon nicht an. Ist er eingeschaltet?") from e
    finally:
        win32print.ClosePrinter(griff)
    return drucker
