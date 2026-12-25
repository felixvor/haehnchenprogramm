<script>
  import { onMount } from 'svelte'
  import { z, tu, uebernimm, wechsle } from './lib/zustand.svelte.js'
  import { euro } from './lib/rechnen.js'
  import Liste from './Liste.svelte'
  import Bestellung from './Bestellung.svelte'
  import Uebersicht from './Uebersicht.svelte'
  import Perioden from './Perioden.svelte'
  import Kundenstamm from './Kundenstamm.svelte'
  import Einstellungen from './Einstellungen.svelte'
  import NeuePeriode from './NeuePeriode.svelte'

  const reiter = [['kunden', 'Kunden'], ['uebersicht', 'Übersicht'], ['perioden', 'Perioden'], ['stamm', 'Kundenstamm']]

  onMount(async () => {
    const s = await tu('stand')
    if (!s) return
    uebernimm(s)
    if (!s.periode) z.ansicht = 'perioden'
  })
  function aktion() {
    const a = z.hinweis.aktion
    z.hinweis = null
    a()
  }
</script>

<header>
  <nav>
    {#each reiter as [k, t]}
      <button aria-pressed={z.ansicht === k} onclick={() => wechsle(k)}>{t}</button>
    {/each}
  </nav>
  {#if z.periode}<div class="stand"><b>{z.periode.name}</b> {euro(z.periode.kilopreis_cent)} je kg</div>{/if}
  <button class="knopf" id="einstellungen" onclick={() => (z.dialog = 'einstellungen')}>
    <svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3.2" /><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M18.7 5.3l-2.1 2.1M7.4 16.6l-2.1 2.1" stroke-linecap="round" /><circle cx="12" cy="12" r="6.6" /></svg>
    Einstellungen
  </button>
</header>

{#if z.fehler}
  <div class="fehlerleiste" role="alert"><span>{z.fehler}</span><button onclick={() => (z.fehler = '')}>Schließen</button></div>
{/if}

<main>
  {#if z.geladen}
    {#if z.ansicht === 'perioden'}<Perioden />
    {:else if z.ansicht === 'stamm'}<Kundenstamm />
    {:else if !z.periode}
      <div class="seite leer"><p>Es gibt noch keine Periode.</p><button class="knopf voll" onclick={() => (z.dialog = 'neu')}>+ Neue Periode</button></div>
    {:else if z.ansicht === 'uebersicht'}<Uebersicht />
    {:else}
      <div class="zwei"><Liste />{#key z.gewaehlt}<Bestellung />{/key}</div>
    {/if}
  {/if}
</main>

{#if z.dialog === 'einstellungen'}<Einstellungen />{:else if z.dialog === 'neu'}<NeuePeriode />{/if}

{#if z.hinweis}
  <div class="hinweis" role="status">
    <span>{z.hinweis.text}</span>
    {#if z.hinweis.aktion}<button onclick={aktion}>{z.hinweis.knopf}</button>{/if}
  </div>
{/if}
