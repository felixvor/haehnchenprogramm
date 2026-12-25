import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
V1 = Path(__file__).resolve().parent.parent.parent / "version-1"


class FalscherDrucker:
    """Ersetzt win32print. Kein Test druckt jemals wirklich."""
    PRINTER_ENUM_LOCAL, PRINTER_ENUM_CONNECTIONS = 2, 4

    def __init__(self):
        self.jobs, self.log, self.defekt = [], [], False

    def GetDefaultPrinter(self): return "Standard"
    def EnumPrinters(self, arten): return [(0, "", n, "") for n in ("Standard", "Bondrucker")]

    def OpenPrinter(self, name):
        if name not in ("Standard", "Bondrucker"):
            raise RuntimeError("ungültiger Drucker")
        self.log.append(("open", name)); return name

    def StartDocPrinter(self, g, ebene, info):
        if self.defekt: raise RuntimeError("aus")
        self.log.append(("doc", ebene, info))
    def StartPagePrinter(self, g): self.log.append(("page",))
    def WritePrinter(self, g, daten): self.log.append(("write", daten)); self.jobs.append(daten)
    def EndPagePrinter(self, g): self.log.append(("endpage",))
    def EndDocPrinter(self, g): self.log.append(("enddoc",))
    def ClosePrinter(self, g): self.log.append(("close",))


@pytest.fixture
def drucker(monkeypatch):
    d = FalscherDrucker()
    monkeypatch.setitem(sys.modules, "win32print", d)
    return d


@pytest.fixture
def api(tmp_path, drucker):
    from haehnchen.api import Api
    a = Api(tmp_path / "daten") if (tmp_path / "daten").mkdir() is None else None
    yield a
    a._db.schliessen()


def wert(antwort):
    assert antwort["ok"], antwort
    return antwort["wert"]
