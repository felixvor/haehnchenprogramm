import { ruf, alleFertig } from './api.js'
import { nachName, hatBestellung } from './rechnen.js'

export const z = $state({
  geladen: false,
  ansicht: 'kunden', // kunden | uebersicht | perioden | stamm
  perioden: [],
  kunden: [],
  periode: null,
  gewaehlt: null, // id der Bestellung rechts
  suche: '',
  filter: 'alle',
  haken: [], // ids zum Zusammenrechnen
  dialog: null, // null | 'einstellungen' | 'neu'
  hinweis: null, // {text, knopf, aktion}
  fehler: '',
})

export const aktuelle = () => z.periode?.bestellungen.find((b) => b.id === z.gewaehlt) ?? null

let uhr
export function sag(text, knopf, aktion) {
  clearTimeout(uhr)
  z.hinweis = { text, knopf, aktion }
  uhr = setTimeout(() => (z.hinweis = null), aktion ? 9000 : 3500)
}

/** Ruft Python auf und zeigt Fehler oben an. Liefert undefined, wenn es nicht geklappt hat. */
export async function tu(name, ...args) {
  try {
    const wert = await ruf(name, ...args)
    z.fehler = ''
    return wert ?? null
  } catch (e) {
    z.fehler = e.message
    return undefined
  }
}

export function uebernimm(stand, wahlBehalten = false) {
  const andere = stand.periode?.id !== z.periode?.id
  z.perioden = stand.perioden
  z.kunden = stand.kunden
  z.periode = stand.periode
  if (andere) {
    z.haken = []
    z.filter = 'alle'
    z.suche = ''
  }
  if ((andere && !wahlBehalten) || !aktuelle()) waehleErste()
  z.geladen = true
}
export function waehleErste() {
  const liste = [...(z.periode?.bestellungen ?? [])].sort(nachName)
  z.gewaehlt = (liste.find(hatBestellung) ?? liste[0])?.id ?? null
}

// ---------- Automatisch speichern ----------
const offen = new Map()
/** Merkt eine geänderte Zeile vor und speichert sie kurz danach. */
export function merke(art, zeile) {
  const schluessel = art + zeile.id
  clearTimeout(offen.get(schluessel)?.uhr)
  offen.set(schluessel, { uhr: setTimeout(() => speichere(schluessel), 350), art, zeile })
}
function speichere(schluessel) {
  const o = offen.get(schluessel)
  if (!o) return
  clearTimeout(o.uhr)
  offen.delete(schluessel)
  const d = $state.snapshot(o.zeile)
  const p = o.art === 'b' ? ruf('bestellung_speichern', d) : ruf('kunde_speichern', d.id, d.name, d.notiz, d.telefon)
  p.then(
    () => (z.fehler = ''),
    (e) => {
      z.fehler = 'Nicht gespeichert: ' + e.message
      // Bleibt vorgemerkt und wird erneut versucht, z.B. wenn der Stick wieder steckt
      if (!offen.has(schluessel)) offen.set(schluessel, { ...o, uhr: setTimeout(() => speichere(schluessel), 4000) })
    },
  )
}
export function allesSpeichern() {
  for (const s of [...offen.keys()]) speichere(s)
  return alleFertig()
}
window.vorEnde = () => { allesSpeichern(); return true }
window.addEventListener('blur', allesSpeichern)

// ---------- Aktionen ----------
export async function wechsle(ansicht) {
  allesSpeichern()
  if (ansicht === 'perioden') {
    const s = await tu('stand')
    if (s) z.perioden = s.perioden
  }
  z.ansicht = ansicht
}

/** Löscht eine Zeile und bietet "Rückgängig" an. */
export async function loesche(tabelle, id, text) {
  allesSpeichern()
  if ((await tu('loeschen', tabelle, id)) === undefined) return
  const s = await tu('stand')
  if (s) uebernimm(s)
  sag(text, 'Rückgängig', async () => {
    allesSpeichern()
    const periode = z.periode?.id
    const s = await tu('zurueckholen', tabelle, id)
    if (!s) return
    uebernimm(s)
    if (tabelle === 'bestellungen' && s.periode?.id === periode && s.periode.bestellungen.some((b) => b.id === id)) z.gewaehlt = id
  })
}
