<script>
  import { onMount } from 'svelte'
  import { z } from './lib/zustand.svelte.js'
  let { titel, knopf, senden, children } = $props()
  let d
  let fehler = $state('')
  let laeuft = $state(false)
  onMount(() => d.showModal())
  async function los(e) {
    e.preventDefault()
    if (laeuft) return
    laeuft = true
    fehler = (await senden()) || ''
    laeuft = false
    if (!fehler) z.dialog = null
  }
</script>

<dialog bind:this={d} onclose={() => (z.dialog = null)} aria-label={titel}>
  <form onsubmit={los} novalidate>
    <h3>{titel}</h3>
    {@render children()}
    {#if fehler}<p class="offen" role="alert">{fehler}</p>{/if}
    <div class="zeile"><button class="knopf voll" disabled={laeuft}>{knopf}</button><button type="button" class="knopf" onclick={() => (z.dialog = null)}>Abbrechen</button></div>
  </form>
</dialog>
