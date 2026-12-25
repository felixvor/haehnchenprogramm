"""Sicherungskopien der Datenbank."""
import hashlib
import re
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

ANZAHL = 60
MUSTER = re.compile(r"haehnchen_(\d{4}-\d\d-\d\d)_(\d\d)-(\d\d)-(\d\d)\.db$")



def pc_ordner() -> Path:
    return Path.home() / "Documents" / "Hähnchenprogramm Sicherungen"


def liste(ordner: Path) -> list[Path]:
    """Neueste zuerst."""
    if not ordner.is_dir():
        return []
    return sorted((p for p in ordner.iterdir() if MUSTER.match(p.name)), reverse=True)


def sichere(datenbank: Path, ordner: Path):
    """Kopiert die Datenbank, wenn sich seit der letzten Kopie etwas geändert hat."""
    if not datenbank.exists():
        return None
    ordner.mkdir(parents=True, exist_ok=True)
    ziel = ordner / datetime.now().strftime("haehnchen_%Y-%m-%d_%H-%M-%S.db")
    vorlaeufig = ziel.with_suffix(".teil")
    try:
        with closing(sqlite3.connect(datenbank)) as quelle, closing(sqlite3.connect(vorlaeufig)) as kopie:
            quelle.backup(kopie)
        alte = liste(ordner)
        if alte and _inhalt(alte[0]) == _inhalt(vorlaeufig):
            return None
        vorlaeufig.replace(ziel)
    finally:
        vorlaeufig.unlink(missing_ok=True)
    for alt in liste(ordner)[ANZAHL:]:
        alt.unlink(missing_ok=True)
    return ziel


def _inhalt(pfad):
    """Vergleicht den Inhalt, nicht die Datei: SQLite zählt auch ohne Änderung im Kopf hoch."""
    with closing(sqlite3.connect(pfad)) as v:
        return hashlib.sha256("\n".join(v.iterdump()).encode()).hexdigest()
