<script>
  import { onMount } from 'svelte'
  import { ruf } from './lib/api.js'
  import { z, sag, uebernimm, allesSpeichern } from './lib/zustand.svelte.js'
  import { komma, leseCent } from './lib/rechnen.js'
  import Dialog from './Dialog.svelte'
  import Periodenfelder from './Periodenfelder.svelte'

  const p = z.periode
  let w = $state(p ? { name: p.name, preis: komma(p.kilopreis_cent), tag1: p.tage[0], tag2: p.tage[1] } : null)
  const gewogen = p?.bestellungen.some((b) => b.wiegungen.length)
  let e = $state(null)
  let ladefehler = $state('')
  let kopie = $state('')
  let sicher = $state(false)
  let bonmeldung = $state('')

  onMount(async () => {
    try {
      e = await ruf('einstellungen')
      kopie = e.sicherungen[0]?.datei ?? ''
    } catch (x) { ladefehler = x.message }
  })
  async function senden() {
    if (!e) return 'Bitte einen Moment warten.'
    await allesSpeichern()
    try {
      const periode = p && { id: p.id, name: w.name, kilopreis_cent: leseCent(w.preis) ?? 0, tage: [w.tag1, w.tag2] }
      uebernimm(await ruf('einstellungen_speichern', periode, e.drucker, e.pc_sicherung))
      sag('Einstellungen gespeichert.')
    } catch (x) { return x.message }
  }
  async function testbon() {
    bonmeldung = ''
    try { bonmeldung = `Testbon ist bei „${await ruf('testbon', e.drucker)}“.` } catch (x) { bonmeldung = x.message }
  }
  async function zurueckholen() {
    if (!sicher) { sicher = true; return }
    await allesSpeichern()
    try {
      uebernimm(await ruf('sicherung_zurueckholen', kopie))
      z.dialog = null
      sag('Sicherung zurückgeholt.')
    } catch (x) { ladefehler = x.message }
  }
</script>

<Dialog titel="Einstellungen" knopf="Speichern" {senden}>
  {#if w}
    <fieldset>
      <legend>Für die geöffnete Periode {p.name}</legend>
      <Periodenfelder bind:w />
      {#if gewogen}<p class="tipp">Hier wurde schon gewogen. Ein neuer Kilopreis rechnet diese Beträge neu. Bereits gedruckte Bons ändern sich nicht.</p>{/if}
    </fieldset>
  {/if}
  <fieldset>
    <legend>Bondrucker</legend>
    {#if ladefehler}<p class="offen">{ladefehler}</p>{/if}
    {#if e}
      <div class="zeile eng">
        <select id="drucker" aria-label="Drucker für die Bons" bind:value={e.drucker}>
          <option value="">Standarddrucker von Windows{e.standarddrucker ? ` (${e.standarddrucker})` : ''}</option>
          {#each e.alle_drucker as d}<option value={d}>{d}</option>{/each}
          {#if e.drucker && !e.alle_drucker.includes(e.drucker)}<option value={e.drucker}>{e.drucker} (nicht angeschlossen)</option>{/if}
        </select>
        <button type="button" class="knopf" onclick={testbon}>Testbon drucken</button>
      </div>
      {#if bonmeldung}<p class="tipp" role="status">{bonmeldung}</p>{/if}
    {/if}
  </fieldset>
  {#if e}
    <fieldset>
      <legend>Sicherung</legend>
      <p class="tipp">Deine Eingaben werden immer sofort gespeichert. Zusätzlich wird bei jedem Start und bei jedem Schließen eine Sicherungskopie von allen Perioden und Kunden angelegt, wenn sich etwas geändert hat.</p>
      <label class="haken"><input type="checkbox" id="pcsicherung" bind:checked={e.pc_sicherung} /> Sicherungskopie auch auf diesem PC ablegen</label>
      <p class="tipp">Im Ordner „Dokumente“, unter „Hähnchenprogramm Sicherungen“. Hilft, falls der USB-Stick kaputt oder verloren geht.</p>
      {#if e.sicherungen.length}
        <label for="kopie">Ältere Sicherung zurückholen</label>
        <div class="zeile eng">
          <select id="kopie" bind:value={kopie} onchange={() => (sicher = false)}>{#each e.sicherungen as s}<option value={s.datei}>{s.text}</option>{/each}</select>
          <button type="button" class={["knopf", sicher && "rot"]} id="zurueckholen" onclick={zurueckholen}>{sicher ? 'Wirklich zurückholen' : 'Zurückholen'}</button>
        </div>
        {#if sicher}<p class="tipp">Alle Perioden und Kunden werden auf diesen Stand gesetzt. Der jetzige Stand wird vorher gesichert.</p>{/if}
      {/if}
    </fieldset>
  {/if}
</Dialog>
