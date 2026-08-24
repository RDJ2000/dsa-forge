import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import ui from '@nuxt/ui/vite'

export default defineConfig({
  plugins: [vue(), ui()],
  server: {
    // categories/ (PATTERN.md, solution.py, problem.json) lives one level
    // above app/ — the dev server needs permission to read outside its root.
    fs: { allow: ['..'] },
  },
})
