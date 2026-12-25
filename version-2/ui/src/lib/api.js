// Verbindung zu Python (haehnchen/api.py). Aufrufe laufen streng nacheinander,
// damit "Speichern" immer vor "Drucken" ankommt.
const imBrowser = location.protocol.startsWith('http') // nur für Tests: tests/bruecke.py

const bereit = imBrowser || window.pywebview?.api?.stand
  ? Promise.resolve()
  : new Promise((r) => window.addEventListener('pywebviewready', r, { once: true }))

async function roh(name, args) {
  await bereit
  if (!imBrowser) return window.pywebview.api[name](...args)
  const antwort = await fetch('/api/' + name, { method: 'POST', body: JSON.stringify(args) })
  return antwort.json()
}

let kette = Promise.resolve()
export function ruf(name, ...args) {
  const p = kette.then(() => roh(name, args)).then((a) => {
    if (!a?.ok) throw new Error(a?.fehler || 'Das Programm antwortet nicht.')
    return a.wert
  })
  kette = p.catch(() => {})
  return p
}
export const alleFertig = () => kette
