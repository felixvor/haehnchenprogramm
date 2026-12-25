import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { viteSingleFile } from 'vite-plugin-singlefile'

// Alles landet in einer einzigen index.html, die in der exe steckt.
export default defineConfig({
  plugins: [svelte(), viteSingleFile()],
  build: { target: 'chrome110', assetsInlineLimit: 100_000_000 },
})
