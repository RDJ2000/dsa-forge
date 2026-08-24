<script setup>
import { computed } from 'vue'
import { listByPhase, listPatterns } from '../lib/patterns'
import { GLASS_ROOT } from '../lib/theme'
import Logo from '../components/Logo.vue'

const all = listPatterns()
const phases = listByPhase()

const stats = computed(() => {
  const runnable = all.filter((p) => p.status === 'runnable').length
  return [
    { value: String(all.length), label: 'patterns' },
    { value: String(runnable), label: 'runnable' },
    { value: '9', label: 'naive comparisons' },
    { value: '24', label: 'week roadmap' },
  ]
})

const features = [
  {
    icon: 'i-lucide-activity',
    title: 'Complexity you measure, not memorise',
    body: 'Every solution runs at five input sizes against instrumented data structures that count each operation. The result is fitted to a growth curve and checked against the expected class. When a page says O(n), that was measured — not asserted.',
  },
  {
    icon: 'i-lucide-play',
    title: 'Step through real execution',
    body: 'Watch the executing line highlight, scalar variables change, and the actual contents of every hash map and stack mutate step by step. Prev/next, keyboard control, and a clickable operation log to jump anywhere in the trace.',
  },
  {
    icon: 'i-lucide-git-compare',
    title: 'The naive version, plotted alongside',
    body: 'Nine patterns ship a correct-but-slower solution measured on identical inputs. Sliding Window’s naive twin does 400× the work at n=800. That gap is the lesson, and it is a number rather than a claim.',
  },
  {
    icon: 'i-lucide-book-open',
    title: 'Worked examples, not answer keys',
    body: 'Each pattern opens with the naive approach and why it is tempting, then the one insight that unlocks the better one. Trade-offs and failure modes included — when the pattern is wrong matters as much as when it fits.',
  },
  {
    icon: 'i-lucide-target',
    title: 'A tell for every pattern',
    body: 'The interview skill is recognition, not recall. Every pattern carries the signal that should make you reach for it, plus links to the ones it is most often confused with.',
  },
  {
    icon: 'i-lucide-hammer',
    title: 'Systems-flavoured, not just puzzles',
    body: 'LRU caches, rate limiters, consistent hashing and concurrency primitives sit alongside the classics — each one also a from-scratch build target rather than a trivia question.',
  },
]

const steps = [
  { n: '01', title: 'Read the exemplar', body: 'One canonical problem, fully reasoned. Naive approach, key insight, annotated solution, trade-offs.' },
  { n: '02', title: 'Run it', body: 'Execute the solution. See the measured time and space complexity, and how the naive version diverges.' },
  { n: '03', title: 'Watch it execute', body: 'Step through line by line with live variables, memory contents, and the reasoning pinned to each step.' },
  { n: '04', title: 'Rep and revisit', body: 'Practice in your own reps folder, then teach it back. Progress is tracked per pattern, not per problem solved.' },
]
</script>

<template>
  <div class="flex flex-col gap-24 pb-12">
    <!-- Hero -->
    <section class="flex flex-col items-center pt-6 text-center sm:pt-12">
      <Logo :size="72" />
      <h1 class="mt-7 max-w-3xl text-4xl font-semibold tracking-tight text-highlighted sm:text-5xl">
        Learn the pattern,<br class="hidden sm:block" />
        then watch it run.
      </h1>
      <p class="mt-5 max-w-2xl text-lg leading-relaxed text-muted">
        A DSA practice system built on worked examples and measured cost. {{ all.length }} patterns, each with
        a fully reasoned exemplar and a solution you can execute — with its complexity measured, not claimed.
      </p>
      <div class="mt-8 flex flex-wrap items-center justify-center gap-3">
        <UButton to="/patterns" size="lg" color="primary" trailing-icon="i-lucide-arrow-right">
          Browse the patterns
        </UButton>
        <UButton to="/pattern/sliding-window" size="lg" color="neutral" variant="subtle" icon="i-lucide-play">
          See a live example
        </UButton>
      </div>

      <dl class="mt-14 grid w-full max-w-3xl grid-cols-2 gap-4 sm:grid-cols-4">
        <div
          v-for="s in stats"
          :key="s.label"
          class="rounded-2xl px-4 py-5 ring-1 ring-white/10"
        >
          <dt class="font-mono text-3xl font-semibold text-primary">{{ s.value }}</dt>
          <dd class="mt-1 text-sm text-dimmed">{{ s.label }}</dd>
        </div>
      </dl>
    </section>

    <!-- Why -->
    <section class="mx-auto max-w-3xl text-center">
      <h2 class="text-2xl font-semibold tracking-tight text-highlighted sm:text-3xl">
        Most practice tells you the answer. This shows you the cost.
      </h2>
      <p class="mt-4 text-lg leading-relaxed text-muted">
        Reading that an algorithm is O(n) teaches you very little. Watching an amortised inner loop
        stay linear while its plausible-looking twin bends into a parabola — on the same input, in the
        same run — teaches you the thing the notation was standing in for.
      </p>
    </section>

    <!-- Features -->
    <section class="flex flex-col gap-8">
      <div class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <UCard
          v-for="f in features"
          :key="f.title"
          :ui="{ root: GLASS_ROOT, body: 'p-6 flex flex-col gap-3 h-full' }"
        >
          <UIcon :name="f.icon" class="size-6 text-primary" />
          <h3 class="text-lg font-medium text-highlighted">{{ f.title }}</h3>
          <p class="text-sm leading-relaxed text-muted">{{ f.body }}</p>
        </UCard>
      </div>
    </section>

    <!-- How it works -->
    <section class="flex flex-col gap-8">
      <div class="max-w-2xl">
        <h2 class="text-2xl font-semibold tracking-tight text-highlighted sm:text-3xl">How a pattern works</h2>
        <p class="mt-3 text-lg leading-relaxed text-muted">
          The same four steps for all {{ all.length }}, so the method is the constant and only the material changes.
        </p>
      </div>
      <ol class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <li
          v-for="s in steps"
          :key="s.n"
          class="flex flex-col gap-2 rounded-2xl bg-white/[0.03] p-5 ring-1 ring-white/10"
        >
          <span class="font-mono text-sm text-primary">{{ s.n }}</span>
          <h3 class="font-medium text-highlighted">{{ s.title }}</h3>
          <p class="text-sm leading-relaxed text-muted">{{ s.body }}</p>
        </li>
      </ol>
    </section>

    <!-- Roadmap -->
    <section class="flex flex-col gap-8">
      <div class="max-w-2xl">
        <h2 class="text-2xl font-semibold tracking-tight text-highlighted sm:text-3xl">A 24-week roadmap</h2>
        <p class="mt-3 text-lg leading-relaxed text-muted">
          Ordered by dependency, not alphabet. Dynamic programming gets four weeks and seven separate
          exemplars, because recognising an interval DP is a different skill from recognising a knapsack.
        </p>
      </div>
      <div class="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        <RouterLink
          v-for="phase in phases"
          :key="phase.id"
          to="/patterns"
          class="flex items-center justify-between gap-3 rounded-xl bg-white/[0.03] px-4 py-3 ring-1 ring-white/10 transition-colors hover:ring-white/25"
        >
          <span class="min-w-0">
            <span class="block truncate text-sm font-medium text-highlighted">{{ phase.title }}</span>
            <span class="font-mono text-xs text-dimmed">week{{ String(phase.weeks).includes('–') ? 's' : '' }} {{ phase.weeks }}</span>
          </span>
          <UBadge color="neutral" variant="subtle" size="sm" class="shrink-0">
            {{ phase.patterns.length }}
          </UBadge>
        </RouterLink>
      </div>
    </section>

    <!-- CTA -->
    <section class="rounded-3xl px-6 py-14 text-center ring-1 ring-white/10">
      <h2 class="text-2xl font-semibold tracking-tight text-highlighted sm:text-3xl">
        Start with Sliding Window
      </h2>
      <p class="mx-auto mt-3 max-w-xl text-lg leading-relaxed text-muted">
        It carries the clearest lesson in the catalog: an inner loop that looks quadratic, measured as
        linear, next to a naive twin that genuinely is quadratic.
      </p>
      <div class="mt-7 flex flex-wrap items-center justify-center gap-3">
        <UButton to="/pattern/sliding-window" size="lg" color="primary" trailing-icon="i-lucide-arrow-right">
          Open Sliding Window
        </UButton>
        <UButton to="/patterns" size="lg" color="neutral" variant="subtle">
          See all {{ all.length }}
        </UButton>
      </div>
    </section>
  </div>
</template>
