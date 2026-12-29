import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // The code editor is one large file, fetched only when a problem is opened.
  build: { chunkSizeWarningLimit: 4500 },
  // The cache does not notice new files in src/explanations, so their tests would be left out without a word.
  test: { fsModuleCache: false },
})
