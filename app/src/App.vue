<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { usePyodide } from './composables/usePyodide'
import AmbientGlow from './components/AmbientGlow.vue'
import Logo from './components/Logo.vue'

const { state } = usePyodide()
const route = useRoute()

// The runtime badge is noise on the landing page — nothing there runs Python.
const showRuntimeStatus = computed(() => route.name !== 'landing')

const statusLabel = {
  ready: 'Python runtime ready',
  error: 'Runtime error',
  loading: 'Loading Python…',
  idle: 'Idle',
}
const statusColor = { ready: 'success', error: 'error', loading: 'neutral', idle: 'neutral' }
</script>

<template>
  <UApp>
    <div class="relative flex min-h-screen flex-col bg-default text-default">
      <AmbientGlow />

      <header class="sticky top-0 z-10 border-b border-white/10 bg-default/55 backdrop-blur-2xl backdrop-saturate-150">
        <div class="mx-auto flex max-w-[1600px] items-center justify-between gap-4 px-6 py-3 xl:px-12">
          <RouterLink to="/" class="transition-opacity hover:opacity-80">
            <Logo :size="28" wordmark />
          </RouterLink>

          <nav class="flex items-center gap-1 sm:gap-3">
            <RouterLink
              to="/patterns"
              class="rounded-lg px-3 py-1.5 text-sm transition-colors"
              :class="route.name === 'patterns' ? 'text-highlighted' : 'text-muted hover:text-highlighted'"
            >Patterns</RouterLink>
            <UBadge
              v-if="showRuntimeStatus"
              :color="statusColor[state.status]"
              variant="subtle"
              class="hidden sm:inline-flex"
            >{{ statusLabel[state.status] }}</UBadge>
          </nav>
        </div>
      </header>

      <main class="relative mx-auto w-full max-w-[1600px] flex-1 px-6 py-10 xl:px-12 xl:py-14">
        <RouterView />
      </main>

      <footer class="relative border-t border-white/10">
        <div class="mx-auto flex max-w-[1600px] flex-col items-center justify-between gap-3 px-6 py-6 text-sm text-dimmed sm:flex-row xl:px-12">
          <span>Built for deliberate practice, not problem counting.</span>
          <span class="font-mono text-xs">Python runs locally in your browser via Pyodide.</span>
        </div>
      </footer>
    </div>
  </UApp>
</template>
