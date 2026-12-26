<script>
  import { tick } from 'svelte'
  import { z, tu, sag, merke, aktuelle, allesSpeichern, loesche } from './lib/zustand.svelte.js'
  import { KLASSEN, euro, zahl, komma, summe, stueck, gramm, haehnchenCent, zusatzCent, gesamtCent, leseCent, leseGramm } from './lib/rechnen.js'
  import Zaehler from './Zaehler.svelte'
  import ganz from './bilder/ganz.png'
  import halbiert from './bilder/halbiert.png'
  import geviertelt from './bilder/geviertelt.png'

  const ARTEN = [['ganz', 'Ganz', ganz], ['halbiert', 'Halbiert', halbiert], ['geviertelt', 'Geviertelt', geviertelt], ['innereien', 'Innereien']]
  const b = $derived(aktuelle())
  const wunsch = $derived(b ? summe(b.wunsch, (n) => n) : 0)
  const imStamm = $derived(b && z.kunden.some((k) => k.name.trim().toLowerCase() === b.name.trim().toLowerCase()))
  let gewicht = $state('')
  let beschaeftigt = $state(false)
  let betraege = $state({}) // Texte der Betragsfelder während des Tippens

  const geaendert = () => merke('b', b)
  const setze = (feld, n) => { b[feld] = n; geaendert() }

  async function wiegen(drucken) {
    if (beschaeftigt) return
    const g = leseGramm(gewicht)
    if (!g) {
      sag('Bitte das Gewicht in ganzen Gramm eintippen, zum Beispiel 2950.')
      document.getElementById('gewicht').focus()
      return
    }
    beschaeftigt = true
    const ziel = b
    allesSpeichern() // Name muss vor dem Bon gespeichert sein
    const w = await tu('wiegen', ziel.id, g)
    if (w) {
      ziel.wiegungen.push(w)
      gewicht = ''
      if (drucken) await drucke(ziel, w.id)
      else sag(`${zahl(g)} g gespeichert.`)
    }
    beschaeftigt = false
    await tick()
    document.getElementById('gewicht')?.focus()
  }
  async function drucke(ziel, id) {
    allesSpeichern()
    const neu = await tu('bon_drucken', id)
    if (neu) {
      const w = ziel.wiegungen.find((w) => w.id === id)
      if (w) w.gedruckt = neu.gedruckt
      sag(`Bon über ${zahl(neu.gramm)} g ist beim Drucker.`)
    } else z.fehler = 'Bon nicht gedruckt, das Gewicht ist aber gespeichert. ' + z.fehler
  }
  function betrag(i, e) {
    betraege[i] = e.target.value
    const c = leseCent(e.target.value)
    if (c !== null) { b.zusaetze[i].cent = c; geaendert() }
  }
  async function neuerZusatz() {
    b.zusaetze.push({ bezeichnung: '', cent: 0 })
    await tick()
    document.getElementById('zusatz-' + (b.zusaetze.length - 1))?.focus()
  }
  function zusatzWeg(i) {
    const ziel = b
    const [x] = ziel.zusaetze.splice(i, 1)
    betraege = {}
    geaendert()
    if (x.bezeichnung || x.cent) sag('Zusatz gelöscht.', 'Rückgängig', () => { ziel.zusaetze.splice(i, 0, x); merke('b', ziel) })
  }
  async function inStamm() {
    if (!b.name.trim()) return sag('Bitte zuerst einen Namen eintragen.')
    const id = await tu('kunde_anlegen', b.name, b.notiz)
    if (!id) return
    z.kunden.push({ id, name: b.name.trim(), notiz: b.notiz, telefon: '' })
    sag(`${b.name} steht jetzt im Kundenstamm.`)
  }
  const uhrzeit = (t) => {
    const d = new Date(t)
    const heute = d.toDateString() === new Date().toDateString()
    return d.toLocaleString('de-DE', heute ? { hour: '2-digit', minute: '2-digit' } : { day: '2-digit', month: '2-digit' })
  }
</script>

<section class="detail">
  {#if !b}
    <p>Noch kein Kunde ausgewählt. Links auf „Neuer Kunde“ klicken.</p>
  {:else}
    <div class="zeile">
      <input id="name" bind:value={b.name} oninput={geaendert} placeholder="Nachname, Vorname" aria-label="Name" autocomplete="off" spellcheck="false" onkeydown={(e) => e.key === 'Enter' && e.target.blur()} />
      <div class="wahl">
        {#each z.periode.tage as t, i}<button aria-pressed={b.tag === i + 1} onclick={() => setze('tag', i + 1)}>{t}</button>{/each}
      </div>
      <button class="knopf bezahlt" id="bezahlt" aria-pressed={b.bezahlt} onclick={() => setze('bezahlt', !b.bezahlt)}>{b.bezahlt ? '✓ Bezahlt' : 'Nicht bezahlt'}</button>
    </div>

    <div class="stueck">
      {#each ARTEN as [feld, name, bild]}
        <div class="z">
          {#if bild}<img src={bild} alt="" />{:else}<div class="ohnebild"></div>{/if}{name}
          <Zaehler id="n-{feld}" {name} wert={b[feld]} aendern={(n) => setze(feld, n)} />
        </div>
      {/each}
    </div>

    <div>
      <h4>Gewichtswunsch
        {#if wunsch}<small id="passt" class={wunsch === stueck(b) ? 'bez' : 'offen'}>{wunsch === stueck(b) ? '✓ passt' : `${zahl(wunsch)} von ${zahl(stueck(b))} Hähnchen`}</small>{/if}
      </h4>
      <div class="stueck">
        {#each KLASSEN as name, i}
          <div class="z">{name}<Zaehler id="w-{i}" name="Gewichtswunsch {name}" wert={b.wunsch[i]} aendern={(n) => { b.wunsch[i] = n; geaendert() }} /></div>
        {/each}
      </div>
    </div>

    <label class="notiz"><b>Notiz</b><textarea id="notiz" rows="1" placeholder="Notiz eintragen" bind:value={b.notiz} oninput={geaendert}></textarea></label>

    <form class="wiege" onsubmit={(e) => { e.preventDefault(); wiegen(true) }}>
      <label for="gewicht">Gewicht in Gramm<input id="gewicht" inputmode="numeric" placeholder="z. B. 2950" autocomplete="off" bind:value={gewicht} /></label>
      <button class="knopf voll" id="drucken">Speichern und drucken</button>
      <button type="button" class="knopf" id="nurspeichern" onclick={() => wiegen(false)}>Nur speichern</button>
    </form>

    <div class="konto">
      <div>
        <h4>Gewogen</h4>
        {#each b.wiegungen as w (w.id)}
          <div class="w">
            <span>{zahl(w.gramm)} g {#if w.gedruckt}<small>gedruckt {uhrzeit(w.gedruckt)}</small>{/if}</span>
            <span>{euro(w.cent)}</span>
            <button onclick={() => drucke(b, w.id)}>Bon</button>
            <button onclick={() => loesche('wiegungen', w.id, `${zahl(w.gramm)} g gelöscht.`)}>Löschen</button>
          </div>
        {:else}<p>Noch nichts gewogen.</p>{/each}

        <h4 class="abstand">Zusätze</h4>
        {#each b.zusaetze as x, i}
          <div class="zus">
            <input id="zusatz-{i}" bind:value={x.bezeichnung} oninput={geaendert} placeholder="z. B. Honig" aria-label="Zusatz" autocomplete="off" onkeydown={(e) => e.key === 'Enter' && document.getElementById('betrag-' + i).focus()} />
            <input id="betrag-{i}" value={betraege[i] ?? (x.cent ? komma(x.cent) : '')} class={{ falsch: leseCent(betraege[i] ?? '') === null }} oninput={(e) => betrag(i, e)} onblur={() => { if (leseCent(betraege[i] ?? '') !== null) delete betraege[i] }} placeholder="0,00" inputmode="decimal" aria-label="Betrag in Euro" autocomplete="off" onkeydown={(e) => e.key === 'Enter' && e.target.blur()} />
            <button onclick={() => zusatzWeg(i)}>Löschen</button>
          </div>
        {/each}
        <button class="knopf" id="zusatz" onclick={neuerZusatz}>+ Zusatz</button>
      </div>
      <div id="abrechnung">
        <h4>Abrechnung</h4>
        <div class="s">Hähnchen ({zahl(gramm(b))} g)<span>{euro(haehnchenCent(b))}</span></div>
        <div class="s">Zusätze<span>{euro(zusatzCent(b))}</span></div>
        <div class="s ges">Gesamt<span>{euro(gesamtCent(b))}</span></div>
      </div>
    </div>

    <div class="zeile">
      {#if !imStamm}<button class="knopf" id="instamm" onclick={inStamm}>In den Kundenstamm aufnehmen</button>{/if}
      <button class="knopf" id="loeschen" onclick={() => loesche('bestellungen', b.id, `${b.name || 'Kunde'} gelöscht.`)}>Aus dieser Periode löschen</button>
    </div>
  {/if}
</section>
