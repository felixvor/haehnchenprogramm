<script>
  import { z, tu, sag, uebernimm, loesche, allesSpeichern } from './lib/zustand.svelte.js'
  import { euro } from './lib/rechnen.js'
  let laeuft = $state(false)

  async function oeffne(id) {
    allesSpeichern()
    const s = await tu('periode_oeffnen', id)
    if (s) { uebernimm(s); z.ansicht = 'kunden' }
  }
  async function excel(id) {
    allesSpeichern()
    laeuft = true
    const name = await tu('excel_speichern', id)
    laeuft = false
    if (name) sag(`„${name}“ gespeichert.`, 'Öffnen', () => tu('excel_oeffnen'))
  }
  async function einlesen() {
    allesSpeichern()
    laeuft = true
    const r = await tu('v1_einlesen')
    laeuft = false
    if (!r) return
    uebernimm(r.stand)
    if (r.fehler.length) z.fehler = r.fehler.join(' ')
    if (r.neu.length) sag(r.neu.length === 1 ? `„${r.neu[0]}“ eingelesen.` : `${r.neu.length} Perioden eingelesen.`)
  }
</script>

<div class="seite" id="perioden">
  <div class="zeile">
    <button class="knopf voll" id="neueperiode" onclick={() => (z.dialog = 'neu')}>+ Neue Periode</button>
    <button class="knopf" disabled={laeuft} onclick={einlesen}>Alte Datenbank einlesen</button>
  </div>
  <div>
    {#each z.perioden as p (p.id)}
      <div class="p">
        <div><b>{p.name}</b><small>{p.tag1} und {p.tag2}, {euro(p.kilopreis_cent)} je kg, {p.bestellungen} {p.bestellungen === 1 ? 'Bestellung' : 'Bestellungen'}</small></div>
        {#if p.id === z.periode?.id}<span class="auf">Geöffnet</span>{:else}<button class="knopf voll" onclick={() => oeffne(p.id)}>Öffnen</button>{/if}
        <button class="knopf mitlogo" disabled={laeuft} onclick={() => excel(p.id)}>
          <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M8 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8z" fill="#2fa866" /><path d="M15 2h5a2 2 0 0 1 2 2v3h-7z" fill="#54c98a" /><path d="M15 17h7v3a2 2 0 0 1-2 2h-5z" fill="#17653a" /><path d="M8 7h14M8 12h14M8 17h14M15 2v20" stroke="#fff" stroke-opacity=".55" /><rect x="1" y="5.5" width="13" height="13" rx="2" fill="#107c41" /><path d="M4.8 8.8l5.4 6.4M10.2 8.8l-5.4 6.4" stroke="#fff" stroke-width="2" stroke-linecap="round" /></svg>
          Als Excel speichern
        </button>
        {#if p.id !== z.periode?.id}<button class="knopf" onclick={() => loesche('perioden', p.id, `„${p.name}“ gelöscht.`)}>Löschen</button>{/if}
      </div>
    {:else}<p>Es gibt noch keine Periode. Mit „Neue Periode“ geht es los.</p>{/each}
  </div>
</div>
