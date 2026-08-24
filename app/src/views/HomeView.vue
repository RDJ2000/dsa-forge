<script setup>
import { computed } from 'vue'
import { listByPhase, listPatterns } from '../lib/patterns'
import { GLASS_ROOT } from '../lib/theme'

const phases = listByPhase()
const all = listPatterns()

const counts = computed(() => {
  const runnable = all.filter((p) => p.status === 'runnable').length
  const exemplar = all.filter((p) => p.status === 'exemplar').length
  return { total: all.length, runnable, exemplar, planned: all.length - runnable - exemplar }
})

// Per-pattern guarantees, deliberately different from the landing page's
// pitch: this page is for browsing, so these state what you get when you
// open any card below rather than re-selling the project.
const includes = [
  { icon: 'i-lucide-book-open', title: 'Worked exemplar', body: 'Naive approach, the key insight, annotated solution, trade-offs.' },
  { icon: 'i-lucide-activity', title: 'Measured complexity', body: 'Executed at five input sizes and fitted to a growth curve.' },
  { icon: 'i-lucide-play', title: 'Live execution', body: 'Step through with the executing line, variables, and memory.' },
  { icon: 'i-lucide-target', title: 'A recognition tell', body: 'The signal that should make you reach for this pattern.' },
]

const STATUS = {
  runnable: { label: 'runnable', color: 'success' },
  exemplar: { label: 'exemplar', color: 'primary' },
  planned: { label: 'planned', color: 'neutral' },
}

function weekLabel(weeks) {
  return `${String(weeks).includes('–') ? 'weeks' : 'week'} ${weeks}`
}
</script>

<template>
  <div class="flex flex-col gap-12">
    <!-- Hero banner -->
    <section
      class="relative overflow-hidden rounded-3xl px-6 py-12 ring-1 ring-white/10 sm:px-12 sm:py-14"
    >
      <!-- banner-local glow, so the panel reads as its own surface -->
      <div class="pointer-events-none absolute inset-0" aria-hidden="true">
        <div class="absolute -top-24 -left-16 h-72 w-72 rounded-full bg-primary/20 blur-[110px]" />
        <div class="absolute -right-20 bottom-[-6rem] h-72 w-72 rounded-full bg-success/15 blur-[110px]" />
      </div>

      <div class="relative flex flex-col gap-6">
        <div class="max-w-3xl">
          <UBadge color="primary" variant="subtle" size="sm" class="mb-4">
            {{ counts.total }} patterns · 24-week roadmap
          </UBadge>
          <h1 class="text-3xl font-semibold tracking-tight text-highlighted sm:text-4xl">
            Every pattern, in the order you should learn it
          </h1>
          <p class="mt-4 text-lg leading-relaxed text-muted">
            Grouped by roadmap phase rather than alphabetically, so each one builds on what came
            before. Open any pattern to read the exemplar, run the solution, and watch it execute
            line by line.
          </p>
        </div>

        <!-- status breakdown as real chips rather than a bare sentence -->
        <div class="flex flex-wrap items-center gap-2">
          <span
            v-for="s in ['runnable', 'exemplar', 'planned']"
            :key="s"
            class="inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm ring-1"
            :class="counts[s] ? 'ring-white/15 text-toned' : 'ring-white/[0.07] text-dimmed/60'"
          >
            <span
              class="size-1.5 rounded-full"
              :class="{
                'bg-success': s === 'runnable',
                'bg-primary': s === 'exemplar',
                'bg-white/30': s === 'planned',
              }"
            />
            <span class="font-mono">{{ counts[s] }}</span>
            <span>{{ s }}</span>
          </span>
        </div>
      </div>
    </section>

    <!-- What every pattern includes -->
    <section class="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
      <div
        v-for="f in includes"
        :key="f.title"
        class="flex flex-col gap-2 rounded-2xl bg-white/[0.03] p-5 ring-1 ring-white/10"
      >
        <UIcon :name="f.icon" class="size-5 text-primary" />
        <h2 class="text-sm font-medium text-highlighted">{{ f.title }}</h2>
        <p class="text-sm leading-snug text-muted">{{ f.body }}</p>
      </div>
    </section>

    <!-- Catalog -->
    <div v-if="!all.length" class="text-sm text-muted">
      No patterns in the catalog yet — see <code class="font-mono text-xs">categories/catalog.json</code>.
    </div>

    <section v-for="phase in phases" :key="phase.id" class="flex flex-col gap-3">
      <header class="flex items-baseline gap-3 border-b border-default pb-2">
        <h2 class="text-lg font-semibold tracking-tight text-highlighted">{{ phase.title }}</h2>
        <span class="font-mono text-xs text-dimmed">{{ weekLabel(phase.weeks) }}</span>
        <span class="ml-auto font-mono text-xs text-dimmed">{{ phase.patterns.length }}</span>
      </header>

      <div class="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        <component
          :is="p.status === 'planned' ? 'div' : 'RouterLink'"
          v-for="p in phase.patterns"
          :key="p.slug"
          :to="p.status === 'planned' ? undefined : `/pattern/${p.slug}`"
          class="block"
          :class="p.status === 'planned' ? 'cursor-default' : ''"
        >
          <UCard
            class="h-full transition-colors"
            :class="p.status === 'planned' ? 'opacity-55' : 'hover:ring-white/25'"
            :ui="{ root: `${GLASS_ROOT} transition-colors`, body: 'p-4 flex flex-col gap-2 h-full' }"
          >
            <div class="flex items-start justify-between gap-2">
              <span class="font-medium text-highlighted">{{ p.title }}</span>
              <UBadge :color="STATUS[p.status].color" variant="subtle" size="sm" class="shrink-0">
                {{ STATUS[p.status].label }}
              </UBadge>
            </div>
            <p class="text-sm leading-snug text-muted">{{ p.summary }}</p>
            <p v-if="p.tell" class="mt-auto pt-1 text-xs leading-snug text-dimmed">
              <span class="text-dimmed/70">Tell:</span> {{ p.tell }}
            </p>
          </UCard>
        </component>
      </div>
    </section>
  </div>
</template>
