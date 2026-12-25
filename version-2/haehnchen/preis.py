"""Preisberechnung. Einzige Stelle im Programm, die aus Gramm einen Betrag macht."""


def preis_text(gramm: int, kilopreis_cent: int) -> str:
    """Betrag wie auf dem Bon, z.B. "33.93". Rechnet absichtlich mit denselben
    Kommazahlen wie Version 1, damit jeder Bon auch bei halben Cent gleich bleibt."""
    return format((gramm / 1000) * (kilopreis_cent / 100), ".2f")


def preis_cent(gramm: int, kilopreis_cent: int) -> int:
    return int(preis_text(gramm, kilopreis_cent).replace(".", ""))
