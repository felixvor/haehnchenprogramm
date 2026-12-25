<script>
  import { leseMenge, zahl } from './lib/rechnen.js'
  let { wert, aendern, name, id } = $props()
  let text = $state(null) // nur während des Tippens
  let falsch = $state(false)

  function tippen(e) {
    text = e.target.value
    const n = leseMenge(text)
    falsch = n === null
    if (n !== null) aendern(n)
  }
  const schritt = (d) => { text = null; falsch = false; aendern(Math.max(0, Math.round((wert + d) * 100) / 100)) }
</script>

<div class="zahl">
  <button tabindex="-1" disabled={wert <= 0} onclick={() => schritt(-1)} aria-label="{name} weniger">−</button>
  <input {id} value={text ?? zahl(wert)} class={{ falsch }} inputmode="decimal" autocomplete="off" aria-label={name} aria-invalid={falsch}
    oninput={tippen} onfocus={(e) => e.target.select()} onblur={() => { text = null; falsch = false }} onkeydown={(e) => e.key === 'Enter' && e.target.blur()} />
  <button tabindex="-1" onclick={() => schritt(1)} aria-label="{name} mehr">+</button>
</div>
