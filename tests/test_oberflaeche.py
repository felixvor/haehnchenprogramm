"""Bedient die gebaute Oberfläche (ui/dist) in Edge."""
import os

import pytest
from bruecke import starte
from conftest import wert
from playwright.sync_api import expect, sync_playwright

from haehnchen.pfade import WURZEL

pytestmark = pytest.mark.skipif(not (WURZEL / "ui/dist/index.html").exists(), reason="ui noch nicht gebaut")
expect.set_options(timeout=4000)


@pytest.fixture
def seite(api):
    for n in ("Vogt, Karin", "Becker, Anna", "Äpfel, Berta", "Fichtner - Moosbach"):
        wert(api.kunde_anlegen(n, "Ruft an" if n == "Becker, Anna" else ""))
    s = starte(api)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        seite = b.new_page(viewport={"width": 1366, "height": 768})
        fehler = []
        seite.on("pageerror", lambda e: fehler.append(str(e)))
        seite.goto(f"http://127.0.0.1:{s.server_port}/")
        yield seite
        assert not fehler, fehler
        b.close()
    s.shutdown()


def bild(seite, name):
    if os.environ.get("BILDER"):
        seite.screenshot(path=os.path.join(os.environ["BILDER"], name + ".png"))


def anlegen(seite, name="2027 Januar 15-16"):
    seite.click("#neueperiode")
    seite.fill("#p-name", name); seite.fill("#p-preis", "11,50")
    seite.click("text=Periode anlegen")
    expect(seite.locator(".stand")).to_contain_text(name)


def db(api): return wert(api.stand())["periode"]["bestellungen"]
def kunde(api, name): return next(b for b in db(api) if b["name"] == name)


def test_ganzer_verkauf(seite, api, drucker):
    expect(seite.locator("#perioden")).to_contain_text("noch keine Periode")
    anlegen(seite)
    expect(seite.locator(".liste h5")).to_have_text("Noch nichts bestellt (4)")
    assert seite.locator(".k b").all_inner_texts() == ["Äpfel, Berta", "Becker, Anna", "Fichtner - Moosbach", "Vogt, Karin"]
    seite.click("text=Becker, Anna")
    for _ in range(2): seite.click("[aria-label='Ganz mehr']")
    seite.fill("#n-halbiert", "0,5"); seite.fill("#w-1", "2,5")
    expect(seite.locator("#passt")).to_have_text("✓ passt")
    expect(seite.locator(".liste h5").first).to_have_text("Bestellt (1)")
    # Name ändern und sofort drucken: der neue Name muss auf dem Bon stehen
    seite.fill("#name", "Becker, Anne"); seite.fill("#gewicht", "2.950"); seite.press("#gewicht", "Enter")
    expect(seite.locator(".hinweis")).to_contain_text("beim Drucker")
    assert b" 2950 gramm" in drucker.jobs[0] and b"33.93 EUR" in drucker.jobs[0] and b"Becker, Anne" in drucker.jobs[0]
    expect(seite.locator("#gewicht")).to_be_focused(); expect(seite.locator("#gewicht")).to_have_value("")
    seite.keyboard.type("3000"); seite.click("#nurspeichern")
    expect(seite.locator(".w")).to_have_count(2)
    for falsch in ("2,95", "abc", ""):
        seite.fill("#gewicht", falsch); seite.press("#gewicht", "Enter")
        expect(seite.locator(".hinweis")).to_contain_text("ganzen Gramm")
    assert len(drucker.jobs) == 1 and len(kunde(api, "Becker, Anne")["wiegungen"]) == 2
    seite.click("#zusatz"); seite.keyboard.type("Honig"); seite.keyboard.press("Enter"); seite.keyboard.type("6,5"); seite.keyboard.press("Enter")
    expect(seite.locator("#abrechnung .ges")).to_contain_text("74,93 €")
    expect(seite.locator(".k.an")).to_contain_text("inkl. 6,50 € Zusätze"); expect(seite.locator(".k.an")).to_contain_text("74,93 €")
    seite.click(".wahl >> text=Samstag"); seite.click("#bezahlt")
    seite.wait_for_timeout(600)
    b = kunde(api, "Becker, Anne")
    assert (b["ganz"], b["halbiert"], b["tag"], b["bezahlt"], b["zusaetze"]) == (2, 0.5, 2, True, [{"bezeichnung": "Honig", "cent": 650}])
    bild(seite, "kunden")
    seite.locator(".w").nth(1).get_by_text("Löschen").click(); expect(seite.locator(".w")).to_have_count(1)
    seite.click("text=Rückgängig"); expect(seite.locator(".w")).to_have_count(2)
    seite.click("text=Übersicht")
    expect(seite.locator(".schnitt")).to_contain_text("2.380 g"); expect(seite.locator(".schnitt")).to_contain_text("geteilt durch 2,5")
    bild(seite, "uebersicht")


def test_kunden_neu_suchen_loeschen(seite, api):
    anlegen(seite)
    seite.fill("#suche", "apf"); expect(seite.locator(".k")).to_have_count(1)
    seite.fill("#suche", "Neumann, Otto"); expect(seite.locator("#neu")).to_contain_text("Neumann")
    seite.click("#neu"); expect(seite.locator("#name")).to_have_value("Neumann, Otto")
    seite.click("#instamm"); expect(seite.locator("#instamm")).to_have_count(0)
    assert "Neumann, Otto" in [k["name"] for k in wert(api.stand())["kunden"]]
    seite.click("#loeschen"); expect(seite.locator(".k")).to_have_count(4)
    seite.click("text=Rückgängig"); expect(seite.locator(".k")).to_have_count(5); expect(seite.locator("#name")).to_have_value("Neumann, Otto")
    seite.fill("#n-ganz", "1"); seite.click(".k input[type=checkbox]"); expect(seite.locator(".wahlsumme")).to_contain_text("1 zusammen")
    seite.click(".chips >> text=Samstag"); expect(seite.locator(".nichts")).to_be_visible()


def test_einstellungen_und_perioden(seite, api, drucker):
    anlegen(seite); anlegen_zwei(seite)
    seite.click("#einstellungen"); expect(seite.locator("#drucker option")).to_have_count(3)
    bild(seite, "einstellungen")
    seite.select_option("#drucker", "Bondrucker"); seite.click("text=Testbon drucken"); expect(seite.locator("dialog")).to_contain_text("„Bondrucker“")
    assert b"Testbon" in drucker.jobs[0]
    seite.fill("#p-name", "2027 Januar 15-16"); seite.click("dialog >> text=Speichern"); expect(seite.locator("dialog [role=alert]")).to_contain_text("gibt es schon")
    seite.fill("#p-name", "Umbenannt"); seite.fill("#p-preis", "12"); seite.fill("#p-tag1", "Donnerstag"); seite.click("dialog >> text=Speichern")
    expect(seite.locator("dialog")).to_have_count(0); expect(seite.locator(".stand")).to_contain_text("Umbenannt 12,00 €")
    expect(seite.locator("#perioden")).to_contain_text("Donnerstag und Samstag, 12,00 €"); bild(seite, "perioden")
    seite.click("text=Löschen"); expect(seite.locator(".p")).to_have_count(1); seite.click("text=Rückgängig"); expect(seite.locator(".p")).to_have_count(2)
    seite.click("text=Öffnen"); expect(seite.locator(".stand")).to_contain_text("2027 Januar"); expect(seite.locator(".wahl")).to_contain_text("Freitag")


def anlegen_zwei(seite):
    seite.click("nav >> text=Perioden"); seite.click("#neueperiode"); seite.fill("#p-name", "Zwei"); seite.uncheck("#mitstamm"); seite.keyboard.press("Enter")
    expect(seite.locator(".detail")).to_contain_text("Noch kein Kunde"); seite.click("nav >> text=Perioden")


def test_kundenstamm(seite, api):
    seite.click("text=Kundenstamm"); expect(seite.locator(".st")).to_have_count(4)
    seite.click("#neuerkunde"); expect(seite.locator(".st input").first).to_be_focused(); seite.keyboard.type("Zander, Udo"); seite.wait_for_timeout(600)
    assert "Zander, Udo" in [k["name"] for k in wert(api.stand())["kunden"]]
    seite.locator(".st").first.get_by_label("Telefonnummer").fill("0171 2345678"); seite.wait_for_timeout(600)
    assert next(k for k in wert(api.stand())["kunden"] if k["name"] == "Zander, Udo")["telefon"] == "0171 2345678"
    seite.locator(".st").nth(0).get_by_text("Entfernen").click(); expect(seite.locator(".st")).to_have_count(4)
    seite.click("text=Rückgängig"); expect(seite.locator(".st")).to_have_count(5); bild(seite, "stamm")


def test_stick_weg_und_wieder_da(seite, api, drucker, monkeypatch):
    anlegen(seite)
    from haehnchen.datenbank import Datenbank
    echt = Datenbank.speichere_bestellung
    def weg(*a): raise OSError("weg")
    monkeypatch.setattr(Datenbank, "speichere_bestellung", weg)
    seite.fill("#notiz", "wichtig"); expect(seite.locator(".fehlerleiste")).to_contain_text("Nicht gespeichert")
    monkeypatch.setattr(Datenbank, "speichere_bestellung", echt)
    expect(seite.locator(".fehlerleiste")).to_have_count(0, timeout=7000)
    assert any(b["notiz"] == "wichtig" for b in db(api))
    drucker.defekt = True
    seite.fill("#gewicht", "3000"); seite.press("#gewicht", "Enter"); expect(seite.locator(".fehlerleiste")).to_contain_text("Gewicht ist aber gespeichert")
    expect(seite.locator(".w")).to_have_count(1)


def test_viele_kunden_scrollen(seite, api):
    for i in range(95): wert(api.kunde_anlegen(f"Kunde{i:02}, Test", ""))
    anlegen(seite)
    liste = seite.locator(".liste"); assert liste.evaluate("e => e.scrollHeight > e.clientHeight")
    expect(seite.locator("#neu")).to_be_in_viewport()
    seite.click("text=Kunde80, Test"); seite.click("[aria-label='Ganz mehr']")
    expect(seite.locator(".k.an")).to_be_in_viewport()
    seite.set_viewport_size({"width": 1024, "height": 600})
    d = seite.locator(".detail"); d.evaluate("e => e.scrollTop = 9999"); expect(seite.locator("#loeschen")).to_be_in_viewport()
    assert seite.evaluate("document.documentElement.scrollWidth <= innerWidth"); bild(seite, "klein")
