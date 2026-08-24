<script setup>
// Renders one tracked structure's live contents, type-specific: indexed
// cells for an Array, key→value rows for a HashMap, a LIFO column for a
// Stack, and so on. Split out of ExecutionDiagram so that file can stay
// focused on the bento layout and playback.
import { formatValue, isRef } from '../lib/traceState'

const props = defineProps({
  structId: { type: String, required: true },
  state: { type: Object, default: null },
  active: { type: Boolean, default: false },
  currentEvent: { type: Object, default: null },
  ops: { type: Number, default: 0 },
})

function displayValue(v) {
  return isRef(v) ? `→ ${formatValue(v)}` : formatValue(v)
}
function label(id) {
  return id.replace(/#(\d+)$/, ' #$1')
}
function isActiveCell(i) {
  return props.active && props.currentEvent?.index === i
}
function isActiveEntry(key) {
  return props.active && props.currentEvent?.key === key
}
function isActiveValue(v) {
  return props.active && props.currentEvent?.value === v
}
const isMiss = () => props.active && props.currentEvent?.hit === false
</script>

<template>
  <div
    class="rounded-xl bg-white/[0.03] p-3 ring-1 transition-colors"
    :class="active ? 'ring-primary/60 bg-primary/[0.07]' : 'ring-white/10'"
  >
    <div class="mb-2 flex items-center justify-between gap-2">
      <span class="font-mono text-sm" :class="active ? 'text-primary' : 'text-dimmed'">{{ label(structId) }}</span>
      <span class="font-mono text-xs text-dimmed">{{ ops }} ops</span>
    </div>

    <!-- Array -->
    <div v-if="state?.type === 'Array'" class="flex gap-1 overflow-x-auto pb-1">
      <div v-for="(cell, i) in state.cells" :key="i" class="flex shrink-0 flex-col items-center gap-0.5">
        <span class="text-xs text-dimmed">{{ i }}</span>
        <span
          class="flex h-9 min-w-9 items-center justify-center rounded-md px-1.5 font-mono text-sm ring-1"
          :class="isActiveCell(i) ? 'bg-primary/15 text-primary ring-primary' : 'text-default ring-white/10'"
        >{{ displayValue(cell) }}</span>
      </div>
      <span v-if="!state.cells.length" class="self-center text-sm text-dimmed">empty</span>
    </div>

    <!-- HashMap -->
    <div v-else-if="state?.type === 'HashMap'" class="flex flex-col gap-1">
      <div
        v-for="entry in state.entries"
        :key="entry.key"
        class="flex items-center justify-between gap-2 rounded-md px-2 py-1 font-mono text-sm ring-1"
        :class="isActiveEntry(entry.key) ? 'bg-primary/15 text-primary ring-primary' : 'text-default ring-white/10'"
      >
        <span class="truncate">{{ formatValue(entry.key) }}</span>
        <span class="shrink-0 text-dimmed">→</span>
        <span class="truncate">{{ formatValue(entry.value) }}</span>
      </div>
      <span v-if="!state.entries.length" class="text-sm text-dimmed">empty</span>
      <div
        v-if="isMiss()"
        class="flex items-center gap-2 rounded-md border border-dashed border-error px-2 py-1 font-mono text-sm text-error"
      >
        <span>{{ formatValue(currentEvent.key) }}</span><span>not found</span>
      </div>
    </div>

    <!-- HashSet -->
    <div v-else-if="state?.type === 'HashSet'" class="flex flex-wrap gap-1.5">
      <span
        v-for="v in state.values"
        :key="v"
        class="rounded-md px-2 py-1 font-mono text-sm ring-1"
        :class="isActiveValue(v) ? 'bg-primary/15 text-primary ring-primary' : 'text-default ring-white/10'"
      >{{ displayValue(v) }}</span>
      <span v-if="!state.values.length" class="text-sm text-dimmed">empty</span>
      <span
        v-if="isMiss()"
        class="rounded-md border border-dashed border-error px-2 py-1 font-mono text-sm text-error"
      >{{ formatValue(currentEvent.value) }} miss</span>
    </div>

    <!-- Stack -->
    <div v-else-if="state?.type === 'Stack'" class="flex flex-col-reverse items-start gap-1">
      <div
        v-for="(item, i) in state.items"
        :key="i"
        class="rounded-md px-3 py-1.5 font-mono text-sm ring-1"
        :class="active && i === state.items.length - 1 ? 'bg-primary/15 text-primary ring-primary' : 'text-default ring-white/10'"
      >{{ displayValue(item) }}</div>
      <span v-if="!state.items.length" class="text-sm text-dimmed">empty</span>
    </div>

    <!-- Deque -->
    <div v-else-if="state?.type === 'Deque'" class="flex items-center gap-1 overflow-x-auto pb-1">
      <span class="shrink-0 text-xs text-dimmed">front</span>
      <div
        v-for="(item, i) in state.items"
        :key="i"
        class="shrink-0 rounded-md px-3 py-1.5 font-mono text-sm ring-1"
        :class="active && (i === 0 || i === state.items.length - 1) ? 'bg-primary/15 text-primary ring-primary' : 'text-default ring-white/10'"
      >{{ displayValue(item) }}</div>
      <span v-if="!state.items.length" class="text-sm text-dimmed">empty</span>
      <span class="shrink-0 text-xs text-dimmed">back</span>
    </div>

    <!-- Heap -->
    <div v-else-if="state?.type === 'Heap'">
      <div class="flex flex-wrap gap-1.5">
        <span
          v-for="(v, i) in state.items"
          :key="i"
          class="rounded-md px-2 py-1 font-mono text-sm ring-1"
          :class="isActiveValue(v) ? 'bg-primary/15 text-primary ring-primary' : 'text-default ring-white/10'"
        >{{ displayValue(v) }}</span>
        <span v-if="!state.items.length" class="text-sm text-dimmed">empty</span>
      </div>
      <p class="mt-1.5 text-xs text-dimmed">shown sorted for clarity — a heap doesn't keep values in a line internally</p>
    </div>
  </div>
</template>
