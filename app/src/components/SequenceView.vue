<script setup>
// Renders the input as a row of cells with pointer markers underneath and
// the span between them shaded. For sliding-window and two-pointer patterns
// this is the whole lesson made visible: you watch `left` advance and never
// once step back, which is exactly the amortized argument the prose makes.
//
// Which local is the sequence and which are pointers comes from
// problem.json's `visualize` block — inferring it from the code would be
// guesswork, and a wrong guess here is worse than no diagram.
import { computed } from 'vue'

const props = defineProps({
  sequence: { type: [String, Array], default: '' },
  pointers: { type: Array, default: () => [] }, // [{ name, value }]
})

const cells = computed(() =>
  typeof props.sequence === 'string' ? [...props.sequence] : props.sequence || []
)

// Pointers that land inside the sequence, grouped by index so two pointers
// on the same cell stack instead of overlapping.
const markersByIndex = computed(() => {
  const map = {}
  for (const p of props.pointers) {
    if (typeof p.value !== 'number' || p.value < 0 || p.value >= cells.value.length) continue
    ;(map[p.value] ||= []).push(p.name)
  }
  return map
})

const span = computed(() => {
  const inRange = props.pointers
    .map((p) => p.value)
    .filter((v) => typeof v === 'number' && v >= 0 && v < cells.value.length)
  if (inRange.length < 2) return null
  return { lo: Math.min(...inRange), hi: Math.max(...inRange) }
})

function inSpan(i) {
  return span.value && i >= span.value.lo && i <= span.value.hi
}
</script>

<template>
  <div v-if="cells.length" class="flex flex-col gap-1 overflow-x-auto pb-1">
    <div class="flex gap-1">
      <div v-for="(cell, i) in cells" :key="i" class="flex shrink-0 flex-col items-center gap-1">
        <span class="text-[0.65rem] text-dimmed/70">{{ i }}</span>
        <span
          class="flex h-9 min-w-9 items-center justify-center rounded-md px-1.5 font-mono text-sm ring-1 transition-colors"
          :class="markersByIndex[i]
            ? 'bg-primary/25 text-primary ring-primary'
            : inSpan(i)
              ? 'bg-primary/10 text-default ring-primary/30'
              : 'text-dimmed ring-white/10'"
        >{{ cell }}</span>
        <span class="flex h-4 flex-col items-center font-mono text-[0.65rem] leading-none text-primary">
          <template v-if="markersByIndex[i]">{{ markersByIndex[i].join(' ') }}</template>
        </span>
      </div>
    </div>
    <p v-if="span" class="font-mono text-xs text-dimmed">
      span [{{ span.lo }}..{{ span.hi }}] · width {{ span.hi - span.lo + 1 }}
    </p>
  </div>
</template>
