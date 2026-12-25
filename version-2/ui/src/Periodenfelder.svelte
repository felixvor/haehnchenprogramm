<script>
  let { w = $bindable() } = $props()
</script>

<div class="form">
  <label>Name der Periode<input id="p-name" bind:value={w.name} placeholder="z. B. 2027 Januar 15-16" autocomplete="off" /></label>
  <label>Kilopreis in €<input id="p-preis" bind:value={w.preis} inputmode="decimal" autocomplete="off" /></label>
  <label>Erster Tag<input id="p-tag1" bind:value={w.tag1} autocomplete="off" /></label>
  <label>Zweiter Tag<input id="p-tag2" bind:value={w.tag2} autocomplete="off" /></label>
</div>
