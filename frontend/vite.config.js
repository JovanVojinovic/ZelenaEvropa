import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Jedan zajednički .env u korijenu repozitorijuma (Vite čita samo VITE_ promjenljive)
  envDir: '..',
})
