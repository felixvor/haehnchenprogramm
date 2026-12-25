import { sumZusaetze, gesamtPreis, parseBetrag, formatEuro } from './utils/preis';
import { normalisiereKunde, gewichtswunschText, sumGewichtswunsch } from './utils/kunde';

test('parseBetrag akzeptiert Komma, Punkt, Euro-Zeichen und leer', () => {
  expect(parseBetrag("3,50")).toBe(3.5);
  expect(parseBetrag("3.5")).toBe(3.5);
  expect(parseBetrag(" 12,00 € ")).toBe(12);
  expect(parseBetrag("")).toBe(0);
  expect(parseBetrag("abc")).toBeNaN();
  expect(parseBetrag("1,2,3")).toBeNaN();
});

test('formatEuro nutzt deutsches Format', () => {
  expect(formatEuro(1234.5).replace(/\s/g, " ")).toBe("1.234,50 €");
});

test('Gesamtpreis = Hähnchen nach Gewicht + alle Zusätze', () => {
  const kunde = { zeilen: [1500, 500], zusaetze: [{ bezeichnung: "Honig", preis: 5 }, { bezeichnung: "Hack", preis: 7.5 }] };
  expect(sumZusaetze(kunde.zusaetze)).toBe(12.5);
  expect(gesamtPreis(kunde, 10)).toBe(32.5);
});

test('alter einzelner Zusatz wird in die Zusatz-Liste übernommen', () => {
  const k = normalisiereKunde({ name: "A", zusatzBezeichnung: "Lamm", zusatzPreis: 12, zeilen: [] });
  expect(k.zusaetze).toEqual([{ bezeichnung: "Lamm", preis: 12 }]);
  expect(k).not.toHaveProperty("zusatzPreis");
  expect(k).not.toHaveProperty("zusatzBezeichnung");
  expect(k.gewichtswunsch).toEqual({ unter3: 0, "3bis35": 0, ueber35: 0, egal: 0 });
});

test('leerer alter Zusatz erzeugt keinen Eintrag, Abo-Felder werden entfernt', () => {
  const k = normalisiereKunde({ name: "B", abos: 2, abosDay1: 1, abosDay2: 0, abosDay3: 3, zusatzBezeichnung: "", zusatzPreis: 0, abholung: 0 });
  expect(k.zusaetze).toEqual([]);
  for (const feld of ["abos", "abosDay1", "abosDay2", "abosDay3"]) expect(k).not.toHaveProperty(feld);
  expect(k.abholung).toBe(1);
  expect(k.zeilen).toEqual([]);
});

test('Gewichtswunsch mit Anzahl pro Klasse', () => {
  const k = normalisiereKunde({ name: "C", gewichtswunsch: { unter3: 4, ueber35: "7", egal: 2 } });
  expect(k.gewichtswunsch).toEqual({ unter3: 4, "3bis35": 0, ueber35: 7, egal: 2 });
  expect(sumGewichtswunsch(k.gewichtswunsch)).toBe(13);
  expect(gewichtswunschText(k.gewichtswunsch)).toBe("4× < 3 kg, 7× > 3,5 kg, 2× Egal");
  // alte Liste ohne Anzahl wird verworfen
  expect(normalisiereKunde({ gewichtswunsch: ["unter3"] }).gewichtswunsch.unter3).toBe(0);
});
