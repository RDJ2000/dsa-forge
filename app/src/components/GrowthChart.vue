<script setup>
import { computed } from 'vue'

const props = defineProps({
  points: { type: Array, required: true }, // [{ n, value }]
  compare: { type: Array, default: null }, // optional second series, same shape
  color: { type: String, default: 'var(--ui-primary)' },
  compareColor: { type: String, default: 'var(--ui-error)' },
  label: { type: String, default: 'Growth chart' },
})

const W = 320
const H = 160
const PAD = 32

// Both series share one scale — plotting them independently would hide the
// very thing the comparison exists to show: how far apart they grow.
const allPoints = computed(() => [...props.points, ...(props.compare || [])])

const scales = computed(() => {
  const ns = allPoints.value.map((p) => p.n)
  const vals = allPoints.value.map((p) => Math.max(1, p.value))
  const minN = Math.min(...ns)
  const maxN = Math.max(...ns)
  const minV = Math.min(...vals)
  const maxV = Math.max(...vals, minV + 1)
  const logMinV = Math.log(minV)
  const logMaxV = Math.log(maxV)

  const x = (n) => PAD + ((n - minN) / (maxN - minN || 1)) * (W - PAD * 2)
  const y = (v) =>
    H - PAD - ((Math.log(Math.max(1, v)) - logMinV) / (logMaxV - logMinV || 1)) * (H - PAD * 2)

  return { x, y }
})

function toPath(points) {
  const { x, y } = scales.value
  return points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${x(p.n).toFixed(1)} ${y(p.value).toFixed(1)}`).join(' ')
}

const pathD = computed(() => toPath(props.points))
const comparePathD = computed(() => (props.compare ? toPath(props.compare) : null))
</script>

<template>
  <svg :viewBox="`0 0 ${W} ${H}`" class="w-full" role="img" :aria-label="label">
    <line :x1="PAD" :y1="H - PAD" :x2="W - PAD" :y2="H - PAD" stroke="var(--ui-border-accented)" stroke-width="1" />
    <line :x1="PAD" :y1="PAD" :x2="PAD" :y2="H - PAD" stroke="var(--ui-border-accented)" stroke-width="1" />
    <path
      v-if="comparePathD"
      :d="comparePathD"
      fill="none"
      :stroke="compareColor"
      stroke-width="2"
      stroke-dasharray="4 3"
    />
    <circle
      v-for="(p, i) in compare || []"
      :key="`c${i}`"
      :cx="scales.x(p.n)"
      :cy="scales.y(p.value)"
      r="2.5"
      :fill="compareColor"
    />
    <path :d="pathD" fill="none" :stroke="color" stroke-width="2" />
    <circle v-for="(p, i) in points" :key="i" :cx="scales.x(p.n)" :cy="scales.y(p.value)" r="3" :fill="color" />
    <text
      v-for="(p, i) in points"
      :key="`t${i}`"
      :x="scales.x(p.n)"
      :y="H - PAD + 14"
      font-size="9"
      fill="var(--ui-text-dimmed)"
      text-anchor="middle"
    >{{ p.n }}</text>
  </svg>
</template>
