<script>
  import { z } from './lib/zustand.svelte.js'
  import { KLASSEN, euro, zahl, summe, stueck, hatBestellung, gramm, haehnchenCent, zusatzCent, gesamtCent } from './lib/rechnen.js'

  let welche = $state('alle')
  const alle = $derived(z.periode.bestellungen.filter(hatBestellung))
  const a = $derived(alle.filter((b) => welche === 'alle' || b.bezahlt === (welche === 'bezahlt')))
  const g = $derived(summe(a, gramm))
  const gewogen = $derived(a.filter((b) => b.wiegungen.length && stueck(b)))
  const gewogenG = $derived(summe(gewogen, gramm))
  const gewogenN = $derived(summe(gewogen, stueck))
  const offen = $derived(alle.filter((b) => !b.bezahlt))
</script>

{#snippet paar(text, wert)}<div class="s">{text}<b>{wert}</b></div>{/snippet}

<div class="seite" id="uebersicht">
  <div class="chips">
    {#each [['alle', 'Alle'], ['bezahlt', 'Bezahlt'], ['offen', 'Nicht bezahlt']] as [k, t]}<button aria-pressed={welche === k} onclick={() => (welche = k)}>{t}</button>{/each}
  </div>
  <div class="schnitt">
    {#if gewogenN}
      <div>Ein Hähnchen wiegt im Schnitt<br /><b>{zahl(Math.round(gewogenG / gewogenN))} g</b></div>
      <p>{zahl(gewogenG)} g gewogen, geteilt durch {zahl(gewogenN)} Hähnchen. Kunden, die noch nicht gewogen sind, zählen hier nicht mit.</p>
    {:else}<p>Noch nichts gewogen.</p>{/if}
  </div>
  <div class="gross">
    <div><b>{zahl(summe(a, stueck))}</b>Hähnchen bestellt</div>
    <div><b>{a.length}</b>Kunden mit Bestellung</div>
    <div><b>{zahl(g / 1000)} kg</b>gewogen</div>
    <div><b class="offen">{euro(summe(offen, gesamtCent))}</b>noch nicht bezahlt</div>
  </div>
  <div class="halb">
    <div><h4>Bestellt</h4>
      {#each [['ganz', 'Ganz'], ['halbiert', 'Halbiert'], ['geviertelt', 'Geviertelt'], ['innereien', 'Innereien']] as [f, t]}{@render paar(t, zahl(summe(a, (b) => b[f])))}{/each}
    </div>
    <div><h4>Gewichtswünsche</h4>
      {#each KLASSEN as t, i}{@render paar(t, zahl(summe(a, (b) => b.wunsch[i])))}{/each}
    </div>
    <div><h4>Abholung</h4>
      {#each z.periode.tage as t, i}{@render paar(t, zahl(summe(a.filter((b) => b.tag === i + 1), stueck)) + ' Hähnchen')}{/each}
    </div>
    <div><h4>Einnahmen</h4>
      {@render paar(`Hähnchen (${zahl(g / 1000)} kg zu ${euro(z.periode.kilopreis_cent)})`, euro(summe(a, haehnchenCent)))}
      {@render paar('Zusätze', euro(summe(a, zusatzCent)))}
      <div class="s ges">Gesamt<span>{euro(summe(a, gesamtCent))}</span></div>
    </div>
  </div>
</div>
