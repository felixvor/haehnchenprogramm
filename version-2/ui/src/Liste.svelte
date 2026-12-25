<script>
  import { tick, untrack } from 'svelte'
  import { z, tu, aktuelle, allesSpeichern } from './lib/zustand.svelte.js'
  import { euro, zahl, summe, stueck, hatBestellung, gesamtCent, zusatzCent, nachName, einfach } from './lib/rechnen.js'

  let kasten
  const tage = $derived(z.periode.tage)
  const passt = $derived.by(() => {
    const q = einfach(z.suche.trim())
    return z.periode.bestellungen
      .filter((b) => einfach(b.name).includes(q))
      .filter((b) => z.filter === 'alle' || (hatBestellung(b) && (z.filter === 'offen' ? !b.bezahlt : b.tag === z.filter)))
      .sort(nachName)
  })
  const gruppen = $derived([['Bestellt', passt.filter(hatBestellung)], ['Noch nichts bestellt', passt.filter((b) => !hatBestellung(b))]])
  const gehakt = $derived(z.periode.bestellungen.filter((b) => z.haken.includes(b.id)))
  const lage = $derived(aktuelle() ? hatBestellung(aktuelle()) : false)

  // Rutscht der gewählte Kunde in die andere Gruppe, bleibt er im Bild.
  $effect(() => {
    z.gewaehlt; lage; z.periode.id
    untrack(() => tick().then(() => {
      const an = kasten?.querySelector('.an')
      if (!an) return
      const a = an.getBoundingClientRect(), k = kasten.getBoundingClientRect()
      if (a.top < k.top + 36 || a.bottom > k.bottom) kasten.scrollTop += a.top - k.top - 90
    }))
  })

  function waehle(id) {
    allesSpeichern()
    z.gewaehlt = id
  }
  async function neu() {
    allesSpeichern()
    // Wurde ein Name gesucht und nicht gefunden, wird er gleich übernommen
    const name = passt.length ? '' : z.suche.trim()
    const b = await tu('bestellung_anlegen', z.periode.id, name)
    if (!b) return
    z.suche = ''
    z.filter = 'alle'
    z.periode.bestellungen.push(b)
    z.gewaehlt = b.id
    await tick()
    document.getElementById('name')?.focus()
  }
</script>

<aside>
  <div class="such">
    <input id="suche" placeholder="Name suchen" aria-label="Name suchen" autocomplete="off" bind:value={z.suche} onkeydown={(e) => e.key === 'Escape' && (z.suche = '')} />
    <div class="chips">
      {#each [['alle', 'Alle'], [1, tage[0]], [2, tage[1]], ['offen', 'Offen']] as [k, t]}
        <button aria-pressed={z.filter === k} onclick={() => (z.filter = k)}>{t}</button>
      {/each}
    </div>
  </div>
  <div class="liste" bind:this={kasten}>
    {#each gruppen as [titel, liste]}
      {#if liste.length}
        <h5>{titel} ({liste.length})</h5>
        {#each liste as b (b.id)}
          <div class={["k", b.id === z.gewaehlt && "an"]}>
            <label>{#if hatBestellung(b)}<input type="checkbox" value={b.id} bind:group={z.haken} aria-label="{b.name} zusammenrechnen" />{/if}</label>
            <button onclick={() => waehle(b.id)}>
              <b>{b.name || 'Neuer Kunde'}</b><span>{b.wiegungen.length || zusatzCent(b) ? euro(gesamtCent(b)) : ''}</span>
              {#if hatBestellung(b)}
                <small><span class="t{b.tag}">{tage[b.tag - 1]}</span>, {zahl(stueck(b))} Hähnchen</small>
                <small class={b.bezahlt ? 'bez' : 'offen'}>{b.bezahlt ? 'bezahlt' : 'offen'}</small>
              {/if}
              {#if zusatzCent(b)}<small class="iz">inkl. {euro(zusatzCent(b))} Zusätze</small>{/if}
            </button>
          </div>
        {/each}
      {/if}
    {/each}
    {#if !passt.length}<p class="nichts">Kein Kunde gefunden.</p>{/if}
  </div>
  {#if gehakt.length}
    <div class="wahlsumme">{gehakt.length} zusammen <b>{euro(summe(gehakt, gesamtCent))}</b><button onclick={() => (z.haken = [])}>Aufheben</button></div>
  {/if}
  <button class="knopf neu" id="neu" onclick={neu}>+ Neuer Kunde{!passt.length && z.suche.trim() ? ` „${z.suche.trim()}“` : ''}</button>
</aside>
