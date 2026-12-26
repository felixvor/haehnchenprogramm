<script>
  import { tick } from 'svelte'
  import { z, tu, merke, loesche, allesSpeichern } from './lib/zustand.svelte.js'
  import { nachName, einfach } from './lib/rechnen.js'

  let suche = $state('')
  // Reihenfolge nur beim Öffnen festlegen, sonst springt die Zeile beim Tippen weg
  let folge = $state([...z.kunden].sort(nachName).map((k) => k.id))
  const liste = $derived.by(() => {
    const je = new Map(z.kunden.map((k) => [k.id, k]))
    const da = folge.filter((id) => je.has(id)).map((id) => je.get(id))
    const rest = z.kunden.filter((k) => !folge.includes(k.id)).sort(nachName)
    return [...rest, ...da].filter((k) => !suche.trim() || einfach(k.name).includes(einfach(suche.trim())))
  })
  async function neu() {
    allesSpeichern()
    const id = await tu('kunde_anlegen', '', '')
    if (!id) return
    suche = ''
    folge = [id, ...[...z.kunden].sort(nachName).map((k) => k.id)]
    z.kunden.push({ id, name: '', notiz: '', telefon: '' })
    await tick()
    document.getElementById('kunde-' + id)?.focus()
  }
</script>

<div class="seite" id="stamm">
  <p>Alle Kunden, die regelmäßig bestellen. Bei einer neuen Periode sind sie schon eingetragen. Änderungen hier lassen bestehende Perioden unberührt. Die Telefonnummer steht nur hier und wird nicht in die Periode übernommen.</p>
  <div class="zeile">
    <input class="schmal" placeholder="Name suchen" aria-label="Name suchen" bind:value={suche} />
    <button class="knopf voll" id="neuerkunde" onclick={neu}>+ Stammkunde</button>
    <span class="anzahl">{z.kunden.length} Kunden</span>
  </div>
  <div>
    {#each liste as k (k.id)}
      <div class="st">
        <input id="kunde-{k.id}" bind:value={k.name} oninput={() => merke('k', k)} placeholder="Nachname, Vorname" aria-label="Name" autocomplete="off" spellcheck="false" />
        <input type="tel" bind:value={k.telefon} oninput={() => merke('k', k)} placeholder="Telefonnummer" aria-label="Telefonnummer" autocomplete="off" />
        <input bind:value={k.notiz} oninput={() => merke('k', k)} placeholder="Feste Notiz" aria-label="Feste Notiz" autocomplete="off" />
        <button class="knopf" onclick={() => loesche('kunden', k.id, `${k.name || 'Eintrag'} entfernt.`)}>Entfernen</button>
      </div>
    {:else}<p>Kein Kunde gefunden.</p>{/each}
  </div>
</div>
