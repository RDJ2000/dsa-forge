<script setup>
import { computed } from 'vue'
import { classify, meetsOrBeats } from '../lib/classify'
import { GLASS_ROOT } from '../lib/theme'
import GrowthChart from './GrowthChart.vue'

const props = defineProps({
  points: { type: Array, required: true }, // [{ n, ops, space }]
  expected: { type: Object, default: null }, // { time: 'O(n)', space: 'O(n)' } from problem.json
  naive: { type: Object, default: null }, // { points } or { error } from solution_naive.py
})

function verdict(measured, expectedLabel) {
  if (!expectedLabel) return { tone: 'neutral', text: null }
  if (measured === expectedLabel) return { tone: 'success', text: `matches expected ${expectedLabel}` }
  if (meetsOrBeats(measured, expectedLabel)) return { tone: 'success', text: `beats expected ${expectedLabel}` }
  return { tone: 'error', text: `worse than expected ${expectedLabel}` }
}

const time = computed(() => classify(props.points, 'ops'))
const space = computed(() => classify(props.points, 'space'))

const timeVerdict = computed(() => verdict(time.value.best, props.expected?.time))
const spaceVerdict = computed(() => verdict(space.value.best, props.expected?.space))

const timePoints = computed(() => props.points.map((p) => ({ n: p.n, value: p.ops })))
const spacePoints = computed(() => props.points.map((p) => ({ n: p.n, value: p.space })))

const naivePoints = computed(() => props.naive?.points ?? null)
const naiveTimePoints = computed(() =>
  naivePoints.value ? naivePoints.value.map((p) => ({ n: p.n, value: p.ops })) : null
)
const naiveTime = computed(() => (naivePoints.value ? classify(naivePoints.value, 'ops').best : null))

// How much worse the naive version got by the largest measured n — the
// concrete number behind "it's a worse complexity class".
const naiveFactor = computed(() => {
  if (!naivePoints.value?.length) return null
  const mine = props.points[props.points.length - 1]?.ops
  const theirs = naivePoints.value[naivePoints.value.length - 1]?.ops
  if (!mine || !theirs) return null
  return { n: props.points[props.points.length - 1].n, times: (theirs / mine).toFixed(1) }
})
</script>

<template>
  <div class="grid gap-4 sm:grid-cols-2">
    <UCard :ui="{ root: GLASS_ROOT, body: 'p-3' }">
      <div class="mb-2 flex items-center justify-between">
        <p class="text-xs tracking-wide text-dimmed uppercase">Time — measured</p>
        <UBadge :color="timeVerdict.tone" variant="subtle">{{ time.best }}</UBadge>
      </div>
      <GrowthChart :points="timePoints" :compare="naiveTimePoints" label="Operation count vs n" />
      <p v-if="timeVerdict.text" class="mt-2 text-xs" :class="timeVerdict.tone === 'success' ? 'text-success' : 'text-error'">
        {{ timeVerdict.text }}
      </p>

      <!-- Naive comparison: the same problem solved the obvious way, measured
           on the same inputs. The gap is the lesson. -->
      <div v-if="naiveTime" class="mt-3 border-t border-white/10 pt-3">
        <div class="flex items-center justify-between gap-2 text-xs">
          <span class="flex items-center gap-1.5 text-dimmed">
            <span class="inline-block h-0.5 w-4 bg-error" style="border-top: 2px dashed currentColor" />
            naive
          </span>
          <UBadge color="error" variant="subtle" size="sm">{{ naiveTime }}</UBadge>
        </div>
        <p v-if="naiveFactor" class="mt-1.5 text-xs text-dimmed">
          At n={{ naiveFactor.n }} the naive version does
          <span class="font-mono text-error">{{ naiveFactor.times }}×</span> the work.
        </p>
      </div>
      <p v-else-if="naive?.error" class="mt-3 border-t border-white/10 pt-3 text-xs text-error">
        Naive comparison skipped — {{ naive.error }}
      </p>
    </UCard>

    <UCard :ui="{ root: GLASS_ROOT, body: 'p-3' }">
      <div class="mb-2 flex items-center justify-between">
        <p class="text-xs tracking-wide text-dimmed uppercase">Space — measured</p>
        <UBadge :color="spaceVerdict.tone" variant="subtle">{{ space.best }}</UBadge>
      </div>
      <GrowthChart :points="spacePoints" color="var(--ui-color-neutral-500)" label="Peak allocation vs n" />
      <p v-if="spaceVerdict.text" class="mt-2 text-xs" :class="spaceVerdict.tone === 'success' ? 'text-success' : 'text-error'">
        {{ spaceVerdict.text }}
      </p>
    </UCard>
  </div>
</template>
