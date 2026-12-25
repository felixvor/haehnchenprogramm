"""Der Bon muss Zeichen für Zeichen dem von Version 1 entsprechen."""
import importlib.util
import random
import shutil
from datetime import datetime

import pytest
from conftest import V1

from haehnchen import Hinweis, bon


@pytest.fixture
def v1(tmp_path, drucker, monkeypatch):
    """Das echte server.py aus Version 1, in einem Wegwerfordner geladen."""
    if not (V1 / "server.py").exists():
        pytest.skip("Version 1 liegt nicht daneben")
    monkeypatch.chdir(tmp_path)
    shutil.copy(V1 / "server.py", tmp_path / "server_v1.py")
    spec = importlib.util.spec_from_file_location("server_v1", tmp_path / "server_v1.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul.app.test_client()


def test_feste_vorlage():
    assert bon.bon_text("Becker, Anna", 2950, 1150, datetime(2027, 1, 5)).encode("latin-1") == (
        b"\n\n\n\n\n\n\n\n Vielen Dank f\xfcr Ihren Einkauf :-) \n \n \n 5.1.2027 \n------------------\n \n \n Gewicht: \n"
        b"         2950 gramm \n Preis: \n \n         33.93 EUR \n----------------\n \n Becker, Anna \n \n")


def test_wie_version_1(v1, drucker):
    zufall = random.Random(1)
    namen = ["Becker, Anna", "Fichtner - Moosbach", "Tannert (Birkholz)", "Müller-Lüdenscheidt, Jürgen", "", "ß", "Genau15Zeichen!!",
             "Fünfzehn Zeich.", "Sechzehn Zeichen"]
    for i in range(3000):
        name, g = zufall.choice(namen), zufall.randint(1, 9999)
        cent = zufall.choice([750, 850, 900, 1000, 1150, zufall.randint(100, 3000)])
        d = datetime(zufall.randint(2024, 2030), zufall.randint(1, 12), zufall.randint(1, 28))
        # So rechnet und formatiert die alte Oberfläche (Huhn.js, customerZeilePrint)
        alt = {"date": f"{d.day}.{d.month}.{d.year}", "name": name, "gewicht": g, "preis": (g / 1000) * (cent / 100)}
        drucker.log.clear()
        assert v1.post("/print", json=alt).status_code == 200
        v1_weg = list(drucker.log)
        drucker.log.clear()
        bon.drucke(bon.bon_text(name, g, cent, d))
        assert drucker.log == v1_weg


def test_unbekannte_buchstaben(drucker):
    bon.drucke(bon.bon_text("Šimić, Łucja", 1000, 1000, datetime(2027, 1, 1)))
    assert b" Simic, Lucja " in drucker.jobs[0]
    bon.drucke(bon.bon_text("Herz 💕", 1000, 1000, datetime(2027, 1, 1)))
    assert len(drucker.jobs) == 2


def test_fehler_sind_verstaendlich(drucker):
    with pytest.raises(Hinweis, match="nicht gefunden"):
        bon.drucke("x", "Gibt es nicht")
    drucker.defekt = True
    with pytest.raises(Hinweis, match="eingeschaltet"):
        bon.drucke("x", "Bondrucker")
    assert drucker.log[-1] == ("close",)
