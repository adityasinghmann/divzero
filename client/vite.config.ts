import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // The code editor is one large file, fetched only when a problem is opened.
  build: { chunkSizeWarningLimit: 4500 },
})
