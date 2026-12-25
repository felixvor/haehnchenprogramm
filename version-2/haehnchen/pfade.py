"""Wo Programm, Oberfläche und Daten liegen."""
import os
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent


def daten_ordner() -> Path:
    """Neben der exe (USB-Stick) bzw. im Projektordner während der Entwicklung."""
    if os.environ.get("HAEHNCHEN_DATEN"):
        ordner = Path(os.environ["HAEHNCHEN_DATEN"])
    elif getattr(sys, "frozen", False):
        ordner = Path(sys.executable).resolve().parent / "daten"
    else:
        ordner = WURZEL / "daten"
    ordner.mkdir(parents=True, exist_ok=True)
    return ordner


def oberflaeche() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "ui" / "index.html"
    return WURZEL / "ui" / "dist" / "index.html"
