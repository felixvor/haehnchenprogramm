"""Excel-Ausgabe einer Periode: Blatt "Bestellungen" (A4 quer) und Blatt "Übersicht"."""
import math
from datetime import datetime
from pathlib import Path

import xlsxwriter

from .auswertung import KLASSEN, auswertung, hat_bestellung, sortiert, summen

BRAUN, GELB, LINIE = "#231A10", "#F7C53B", "#C9BDA8"
EURO = '#,##0.00 "€"'
SPALTEN = [("Kunde", 25, "text"), ("Abholung", 12, "text"), ("Ganz", 7.5, "zahl"), ("Halbiert", 10, "zahl"),
           ("Geviertelt", 11.5, "zahl"), ("Innereien", 11, "zahl"), ("Gewichtswunsch", 25, "text"), ("Notiz", 28, "text"),
           ("Gewicht (g)", 13, "gramm"), ("Hähnchen", 11.5, "euro"), ("Zusätze", 20, "text"), ("Zusätze (€)", 12.5, "euro"),
           ("Gesamt", 11.5, "euro"), ("Bezahlt", 10.5, "text")]


def zahl(n):
    return f"{n:g}".replace(".", ",")


def _zeilen_hoehe(werte):
    """Excel passt Zeilenhöhen beim Öffnen nicht an, deshalb hier geschätzt."""
    n = 1
    for i in (0, 6, 7, 10):
        breite = SPALTEN[i][1]
        n = max(n, sum(max(1, math.ceil(len(t) * 1.02 / breite)) for t in str(werte[i]).split("\n")))
    return min(400, n * 15 + 5)


def schreibe(periode: dict, ziel: Path):
    mappe = xlsxwriter.Workbook(str(ziel), {"strings_to_formulas": False, "strings_to_urls": False})
    basis = {"font_name": "Calibri", "font_size": 11, "font_color": BRAUN, "valign": "vcenter"}
    f = lambda **k: mappe.add_format({**basis, **k})
    art = {"text": {"align": "left", "indent": 1}, "zahl": {"align": "center"},
           "gramm": {"align": "right", "num_format": "#,##0"}, "euro": {"align": "right", "num_format": EURO}}
    linie = {"bottom": 1, "bottom_color": LINIE}
    zelle = {a: f(**o, **linie, text_wrap=a == "text") for a, o in art.items()}
    summe = {a: f(**o, bold=True, bg_color=GELB) for a, o in art.items()}
    kopf = {a: f(**{**o, "num_format": "General"}, bold=True, font_color="#FFFFFF", bg_color=BRAUN) for a, o in art.items()}
    offen = f(**art["text"], **linie, bold=True) ; offen.set_font_color("#CF2A1E")
    bezahlt = f(**art["text"], **linie, bold=True) ; bezahlt.set_font_color("#25743A")
    titel, unter, fett = f(font_size=18, bold=True), f(), f(bold=True)
    unter.set_font_color("#6B5F50")

    liste = sortiert(b for b in periode["bestellungen"] if hat_bestellung(b))
    tage = periode["tage"]

    # ---------- Bestellungen ----------
    s = mappe.add_worksheet("Bestellungen")
    s.hide_gridlines(2)
    s.set_landscape(); s.set_paper(9); s.fit_to_pages(1, 0); s.set_margins(0.4, 0.4, 0.5, 0.6)
    s.repeat_rows(3); s.freeze_panes(4, 1)
    fuss = periode["name"].replace("&", "&&")
    s.set_footer(f"&L{fuss}&RSeite &P von &N")
    s.set_row(0, 26)
    s.write_string(0, 0, "Hähnchen " + periode["name"], titel)
    preis = f"{periode['kilopreis_cent'] / 100:.2f}".replace(".", ",")
    s.write_string(1, 0, f"{tage[0]} und {tage[1]}, Kilopreis {preis} €, {len(liste)} Bestellungen, "
                         f"Stand {datetime.now():%d.%m.%Y}", unter)
    s.set_row(3, 24)
    for i, (name, breite, a) in enumerate(SPALTEN):
        s.set_column(i, i, breite)
        s.write_string(3, i, name, kopf[a])
    for r, b in enumerate(liste, 4):
        x = summen(b)
        werte = [b["name"], tage[b["tag"] - 1], b["ganz"], b["halbiert"], b["geviertelt"], b["innereien"],
                 ", ".join(f"{zahl(n)}× {k}" for n, k in zip(b["wunsch"], KLASSEN) if n), b["notiz"], x["gramm"],
                 x["haehnchen"] / 100, ", ".join(z["bezeichnung"] or "Zusatz" for z in b["zusaetze"]), x["zusaetze"] / 100,
                 x["gesamt"] / 100, "Ja" if b["bezahlt"] else "Offen"]
        s.set_row(r, _zeilen_hoehe(werte))
        for i, w in enumerate(werte):
            fmt = (bezahlt if b["bezahlt"] else offen) if i == 13 else zelle[SPALTEN[i][2]]
            if isinstance(w, str):
                s.write_string(r, i, w, fmt)
            elif w:
                s.write_number(r, i, w, fmt)
            else:
                s.write_blank(r, i, None, fmt)
    ende = 3 + max(1, len(liste))
    s.autofilter(3, 0, ende, len(SPALTEN) - 1)
    a = auswertung(periode["bestellungen"])
    s.set_row(ende + 1, 24)
    ergebnis = {2: a["ganz"], 3: a["halbiert"], 4: a["geviertelt"], 5: a["innereien"], 8: a["gramm"],
                9: a["haehnchen_cent"] / 100, 11: a["zusaetze_cent"] / 100, 12: a["gesamt_cent"] / 100}
    for i, (_, _, art_) in enumerate(SPALTEN):
        if i in ergebnis:
            sp = chr(65 + i)
            # TEILERGEBNIS: beim Filtern nach Abholtag rechnet die Summe mit
            s.write_formula(ende + 1, i, f"=SUBTOTAL(109,{sp}5:{sp}{ende + 1})", summe[art_], ergebnis[i])
        else:
            s.write_string(ende + 1, i, "" if i else "Summe", summe[art_])

    # ---------- Übersicht ----------
    u = mappe.add_worksheet("Übersicht")
    u.hide_gridlines(2); u.set_paper(9); u.set_margins(0.4, 0.4, 0.5, 0.6); u.set_footer(f"&L{fuss}&RSeite &P von &N")
    u.set_column(0, 0, 34); u.set_column(1, 1, 16); u.set_row(0, 26)
    u.write_string(0, 0, "Übersicht " + periode["name"], titel)
    bloecke = [
        ("Bestellt", [("Hähnchen gesamt", a["stueck"], "zahl"), ("Ganz", a["ganz"], "zahl"), ("Halbiert", a["halbiert"], "zahl"),
                      ("Geviertelt", a["geviertelt"], "zahl"), ("Innereien", a["innereien"], "zahl"),
                      ("Abholung " + tage[0], a["je_tag"][0], "zahl"), ("Abholung " + tage[1], a["je_tag"][1], "zahl")]),
        ("Gewichtswünsche", [(k, n, "zahl") for k, n in zip(KLASSEN, a["wunsch"])]),
        ("Gewogen", [("Gewicht gesamt (g)", a["gramm"], "gramm"), ("Durchschnitt je Hähnchen (g)", a["schnitt"], "gramm")]),
        ("Einnahmen", [("Hähnchen", a["haehnchen_cent"] / 100, "euro"), ("Zusätze", a["zusaetze_cent"] / 100, "euro"),
                       ("Gesamt", a["gesamt_cent"] / 100, "summe"), ("davon noch nicht bezahlt", a["offen_cent"] / 100, "euro")]),
    ]
    r = 2
    for ueberschrift, zeilen in bloecke:
        u.set_row(r, 19); u.write_string(r, 0, ueberschrift, fett); r += 1
        for text, wert, a_ in zeilen:
            u.set_row(r, 19)
            u.write_string(r, 0, text, summe["text"] if a_ == "summe" else zelle["text"])
            fmt = summe["euro"] if a_ == "summe" else zelle[a_]
            u.write_blank(r, 1, None, fmt) if wert is None else u.write_number(r, 1, wert, fmt)
            r += 1
        r += 1
    mappe.close()
