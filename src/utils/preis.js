// Zentrale Preis-/Gewichtsberechnung, damit die Formel nicht mehr an
// mehreren Stellen (Huhn.js, Kunde.js, Zusammenfassung.js) einzeln gepflegt werden muss.

export const sumZeilen = (zeilen) => zeilen.reduce((a, b) => a + b, 0)

export const berechnePreis = (gewichtGramm, kilopreis) => (gewichtGramm / 1000) * kilopreis
