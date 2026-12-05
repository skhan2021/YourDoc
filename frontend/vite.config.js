import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Forward /api calls to the Flask backend, for both `npm run dev`
// and `npm run preview`, so the browser never needs a different port.
const api = { '/api': 'http://localhost:5000' }

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: { proxy: api },
  preview: { proxy: api },
})
