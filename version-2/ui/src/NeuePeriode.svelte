<script>
  import { ruf } from './lib/api.js'
  import { z, sag, uebernimm, allesSpeichern } from './lib/zustand.svelte.js'
  import { komma, leseCent } from './lib/rechnen.js'
  import Dialog from './Dialog.svelte'
  import Periodenfelder from './Periodenfelder.svelte'

  const letzte = z.perioden[0]
  let w = $state({ name: '', preis: komma(letzte?.kilopreis_cent ?? 1000), tag1: letzte?.tag1 ?? 'Freitag', tag2: letzte?.tag2 ?? 'Samstag' })
  let stamm = $state(true)

  async function senden() {
    await allesSpeichern()
    try {
      uebernimm(await ruf('periode_anlegen', w.name, leseCent(w.preis) ?? 0, w.tag1, w.tag2, stamm))
    } catch (e) { return e.message }
    z.ansicht = 'kunden'
    sag(`${w.name.trim()} angelegt.`)
  }
</script>

<Dialog titel="Neue Periode" knopf="Periode anlegen" {senden}>
  <Periodenfelder bind:w />
  <label class="haken"><input type="checkbox" id="mitstamm" bind:checked={stamm} /> Mit Kundenstamm befüllen</label>
</Dialog>
