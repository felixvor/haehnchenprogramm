// Zentrale Preis-/Gewichtsberechnung, damit die Formel nicht mehr an
// mehreren Stellen (Huhn.js, Kunde.js, Zusammenfassung.js) einzeln gepflegt werden muss.

export const sumZeilen = (zeilen) => (zeilen || []).reduce((a, b) => a + b, 0)

export const berechnePreis = (gewichtGramm, kilopreis) => (gewichtGramm / 1000) * kilopreis

// Summe aller Zusätze eines Kunden ([{bezeichnung, preis}, ...])
export const sumZusaetze = (zusaetze) =>
    (zusaetze || []).reduce((summe, z) => summe + (parseFloat(z.preis) || 0), 0)

// Hähnchen (nach Gewicht) + Zusätze
export const gesamtPreis = (kundenObj, kilopreis) =>
    berechnePreis(sumZeilen(kundenObj.zeilen), kilopreis) + sumZusaetze(kundenObj.zusaetze)

// Betrag aus einem Eingabefeld lesen. Akzeptiert "3,50", "3.50", "3,50 €" und "".
// Leer -> 0, ungültig -> NaN.
export const parseBetrag = (eingabe) => {
    const str = String(eingabe === undefined || eingabe === null ? "" : eingabe)
        .replace(/€/g, "")
        .replace(/\s/g, "")
        .replace(",", ".")
    if (str === "") return 0
    if (!/^-?\d*\.?\d+$|^-?\d+\.$/.test(str)) return NaN
    return parseFloat(str)
}

// 12.5 -> "12,50 €"
export const formatEuro = (betrag) =>
    (Number(betrag) || 0).toLocaleString("de-DE", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €"
