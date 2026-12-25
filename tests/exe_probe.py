"""Startet die fertige exe in einem Wegwerfordner und bedient sie wirklich.
Aufruf: python tests/exe_probe.py [bildordner]. Öffnet kurz ein Fenster, druckt nichts."""
import os, shutil, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
import openpyxl, win32con, win32gui, win32process
from playwright.sync_api import expect, sync_playwright

W = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(W))
from haehnchen.start import programmfenster

if programmfenster(): raise SystemExit("Das Programm ist gerade offen, bitte erst schließen.")
ordner = Path(tempfile.mkdtemp()) / "Stick mit Ümlaut & Leer"
ordner.mkdir()
exe = ordner / "Hähnchenprogramm.exe"
shutil.copy(W.parent.parent / "version-2" / exe.name, exe)
umgebung = {**os.environ, "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS": "--remote-debugging-port=9377"}
umgebung.pop("HAEHNCHEN_DATEN", None)
heim = ordner.parent / "heim"  # Excel landet sonst in den echten Dokumenten
(heim / "Documents").mkdir(parents=True)
umgebung["USERPROFILE"] = str(heim)


def warte(f, sek=20):
    ende = time.time() + sek
    while time.time() < ende:
        x = f()
        if x: return x
        time.sleep(0.1)
    log = ordner / "daten" / "fehler.log"
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    raise SystemExit("Zeit abgelaufen. " + (log.read_text("utf-8") if log.exists() else "kein fehler.log"))


def starte():
    t = time.time()
    p = subprocess.Popen([str(exe)], env=umgebung, cwd=tempfile.gettempdir())
    h = warte(programmfenster)
    return p, h, t


def dialog(h):
    """Der offene Windows-Dialog dieses Programms."""
    pid, gefunden = win32process.GetWindowThreadProcessId(h)[1], []

    def pruefe(w, _):
        if win32gui.IsWindowVisible(w) and win32gui.GetClassName(w) == "#32770" and win32process.GetWindowThreadProcessId(w)[1] == pid:
            gefunden.append(w)
    win32gui.EnumWindows(pruefe, None)
    return gefunden[0] if gefunden else None


def verbinde(pw):
    def f():
        try: return pw.chromium.connect_over_cdp("http://127.0.0.1:9377", timeout=1500)
        except Exception: return None
    b = warte(f)
    return b, warte(lambda: b.contexts[0].pages and b.contexts[0].pages[0])


def bild(s, name):
    if len(sys.argv) > 1: s.screenshot(path=f"{sys.argv[1]}/{name}.png")


with sync_playwright() as pw:
    p, h, t = starte()
    b, s = verbinde(pw)
    expect(s.locator("#neueperiode")).to_be_visible(timeout=15000)
    print(f"ok Start in {time.time() - t:.1f} s")
    s.click("#neueperiode"); s.fill("#p-name", "Probe: 1/2"); s.click("text=Periode anlegen")
    s.click("#neu"); expect(s.locator("#name")).to_be_focused(); s.fill("#name", "Probe, Paula"); s.click("[aria-label='Ganz mehr']")
    s.fill("#gewicht", "2950"); s.click("#nurspeichern"); expect(s.locator(".w")).to_have_count(1); print("ok wiegen")
    s.click("#einstellungen"); n = s.locator("#drucker option"); expect(n.nth(1)).to_be_attached(); print("ok Drucker gefunden:", n.count() - 1)
    bild(s, "exe"); s.click("text=Abbrechen")

    s.click("nav >> text=Perioden"); s.click("text=Als Excel speichern")
    dlg = warte(lambda: dialog(h))
    time.sleep(1)
    xl = heim / "Documents" / "Hähnchen Probe- 1-2.xlsx"
    win32gui.PostMessage(win32gui.GetDlgItem(dlg, 1), win32con.BM_CLICK, 0, 0)
    warte(xl.exists); expect(s.locator(".hinweis")).to_contain_text(xl.name)
    assert openpyxl.load_workbook(xl)["Bestellungen"]["A5"].value == "Probe, Paula"; print("ok Excel")

    z = subprocess.run([str(exe)], env=umgebung, timeout=20); assert z.returncode == 0; print("ok zweiter Start beendet sich")

    s.click("nav >> text=Kunden"); s.locator("#notiz").fill("letzte Eingabe")
    win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
    assert p.wait(15) == 0; print("ok geschlossen")
v = sqlite3.connect(ordner / "daten" / "haehnchen.db")
assert v.execute("SELECT notiz FROM bestellungen").fetchone()[0] == "letzte Eingabe"; print("ok letzte Eingabe gespeichert")
v.close()
print("ok Sicherungen:", len(list((ordner / "daten" / "sicherungen").iterdir())), "| Dateien:", sorted(x.name for x in ordner.rglob("*") if x.is_file()))
assert not (ordner / "daten" / "fehler.log").exists(), (ordner / "daten" / "fehler.log").read_text("utf-8")
time.sleep(1); shutil.rmtree(ordner.parent, ignore_errors=True)
