export const KLASSEN = ['< 3 kg', '3 – 3,5 kg', '> 3,5 kg', 'Egal']

export const summe = (liste, f) => liste.reduce((s, x) => s + f(x), 0)
export const euro = (cent) => (cent / 100).toLocaleString('de-DE', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' €'
export const komma = (cent) => (cent / 100).toFixed(2).replace('.', ',')
export const zahl = (n) => n.toLocaleString('de-DE')

// Ein Eintrag bei ganz, halbiert oder geviertelt ist jeweils ein ganzes Hähnchen.
export const stueck = (b) => b.ganz + b.halbiert + b.geviertelt
export const hatBestellung = (b) => !!(stueck(b) || b.innereien || b.wiegungen.length || b.zusaetze.some((z) => z.bezeichnung.trim() || z.cent))
export const gramm = (b) => summe(b.wiegungen, (w) => w.gramm)
// Cent-Beträge je Wiegung kommen immer aus Python (haehnchen/preis.py).
export const haehnchenCent = (b) => summe(b.wiegungen, (w) => w.cent)
export const zusatzCent = (b) => summe(b.zusaetze, (z) => z.cent || 0)
export const gesamtCent = (b) => haehnchenCent(b) + zusatzCent(b)

const vergleich = new Intl.Collator('de', { sensitivity: 'base', ignorePunctuation: true })
export const nachName = (a, b) => !a.name - !b.name || vergleich.compare(a.name, b.name) || a.id - b.id
export const einfach = (s) => s.toLocaleLowerCase('de').normalize('NFD').replace(/\p{M}/gu, '')

// "11,50", "11.50 €", "1.234,50", "-2" -> Cent. Leer -> 0, unklar -> null
export function leseCent(text) {
  let s = String(text).replace(/[€\s]/g, '')
  if (!s) return 0
  if (s.includes(',')) s = s.replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.')
  return /^-?(\d+(\.\d*)?|\.\d+)$/.test(s) ? Math.round(parseFloat(s) * 100) : null
}
// "2950" oder "2.950" -> 2950. Alles andere (auch "2,95") -> null, damit nie ein falscher Bon kommt.
export function leseGramm(text) {
  const s = String(text).replace(/\s|g$/gi, '')
  if (!/^(\d+|\d{1,3}(\.\d{3})+)$/.test(s)) return null
  return parseInt(s.replaceAll('.', ''), 10) || null
}
// Stückzahl, auch halbe: "1,5"
export function leseMenge(text) {
  const s = String(text).trim().replace(',', '.')
  if (!s) return 0
  return /^(\d+(\.\d*)?|\.\d+)$/.test(s) ? parseFloat(s) : null
}
