<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  computeStateAtStep,
  structOrder,
  describeEvent,
  latestNote,
  totalOpCounts,
  localsAtStep,
  callStackAtStep,
  hasRecursion,
  noteIndices,
} from '../lib/traceState'
import { highlightLine } from '../lib/highlightPython'
import StructureBox from './StructureBox.vue'
import SequenceView from './SequenceView.vue'

const props = defineProps({
  trace: { type: Array, required: true }, // [{ struct, op, line, locals, ...values }]
  source: { type: String, default: '' }, // solution.py, for the line highlight
  visualize: { type: Object, default: null }, // { sequence, pointers } from problem.json
})

const BASE_STEP_MS = 550
const speed = ref(1)

// Opens on step 1 rather than 0: step 0 is a legitimately empty state
// (nothing has executed yet), which reads as "broken" the moment the sheet
// opens. Step 1 already has a line highlighted and variables in scope.
const index = ref(props.trace.length ? 1 : 0)
const playing = ref(false)
let timer = null

const structs = computed(() => structOrder(props.trace))
const state = computed(() => computeStateAtStep(props.trace, index.value))
const note = computed(() => latestNote(props.trace, index.value))
const totals = computed(() => totalOpCounts(props.trace))

const currentEvent = computed(() => (index.value === 0 ? null : props.trace[index.value - 1]))
const currentLine = computed(() => currentEvent.value?.line ?? null)

const locals = computed(() => localsAtStep(props.trace, index.value))
const callStack = computed(() => callStackAtStep(props.trace, index.value))
const showCallStack = computed(() => hasRecursion(props.trace))
const notes = computed(() => noteIndices(props.trace))

// Ops executed so far — the running cost, climbing as you step. Cheap to
// derive and it keeps the app's central claim (cost is measured, not
// asserted) visible during playback, not just in the charts afterwards.
const opsSoFar = computed(() => {
  let n = 0
  for (let i = 0; i < index.value; i++) {
    const e = props.trace[i]
    if (e.struct && e.op !== 'init') n += 1
  }
  return n
})

// The sequence for the overlay. A string input (sliding window's `s`) shows
// up as a scalar local; an array input is an instrumented Array, which the
// locals capture deliberately skips — so fall back to that structure's live
// cells. Every problem declaring `visualize` has exactly one input sequence,
// so the first Array is unambiguous.
const sequenceValue = computed(() => {
  if (!props.visualize?.sequence) return null
  const local = locals.value.find((l) => l.name === props.visualize.sequence)
  if (local && typeof local.value === 'string') return local.value

  const firstArray = structs.value.find((id) => state.value[id]?.type === 'Array')
  return firstArray ? state.value[firstArray].cells : null
})
const pointerValues = computed(() =>
  (props.visualize?.pointers || [])
    .map((name) => locals.value.find((l) => l.name === name))
    .filter(Boolean)
    .map((l) => ({ name: l.name, value: l.value }))
)

const codeLines = computed(() => props.source.split('\n').map(highlightLine))

const TONE_CLASS = {
  keyword: 'text-primary',
  builtin: 'text-success',
  string: 'text-warning',
  number: 'text-warning',
  comment: 'text-dimmed',
  punctuation: 'text-dimmed',
  plain: 'text-default',
}

// Ops per structure up to the current step (the live count), as opposed to
// `totals`, which is the whole-trace denominator.
const opCounts = computed(() => {
  const counts = {}
  for (let i = 0; i < index.value; i++) {
    const e = props.trace[i]
    if (!e.struct || e.op === 'init') continue
    counts[e.struct] = (counts[e.struct] || 0) + 1
  }
  return counts
})

function isActive(structId) {
  return currentEvent.value?.struct === structId
}

/* ---------- playback ---------- */

function stop() {
  playing.value = false
  if (timer) {
    clearTimeout(timer)
    timer = null
  }
}
function tick() {
  if (index.value >= props.trace.length) return stop()
  index.value += 1
  timer = setTimeout(tick, BASE_STEP_MS / speed.value)
}
function play() {
  if (index.value >= props.trace.length) index.value = 0
  playing.value = true
  tick()
}
function toggle() {
  playing.value ? stop() : play()
}
function restart() {
  stop()
  index.value = props.trace.length ? 1 : 0
}
function stepNext() {
  stop()
  if (index.value < props.trace.length) index.value += 1
}
function stepPrev() {
  stop()
  if (index.value > 0) index.value -= 1
}

// Long traces make stepping to the next authored insight tedious — this
// jumps straight to the next Counter.mark(), wrapping back to the first.
function nextInsight() {
  stop()
  const next = notes.value.find((s) => s > index.value)
  index.value = next ?? notes.value[0] ?? index.value
}

function onKey(e) {
  if (e.key === 'ArrowRight') {
    e.preventDefault()
    stepNext()
  } else if (e.key === 'ArrowLeft') {
    e.preventDefault()
    stepPrev()
  } else if (e.key === ' ') {
    e.preventDefault()
    toggle()
  }
}

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => {
  stop()
  window.removeEventListener('keydown', onKey)
})

watch(() => props.trace, () => restart())

/* ---------- keep the active row / line in view ---------- */

const logEl = ref(null)
const codeEl = ref(null)

watch(index, async () => {
  await nextTick()
  logEl.value?.querySelector('[data-active="true"]')?.scrollIntoView({ block: 'nearest' })
  codeEl.value?.querySelector('[data-active="true"]')?.scrollIntoView({ block: 'nearest' })
})
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col gap-3">
    <!-- Bento: code + its player on the left, inspector panels on the right.
         The player sits under the code it drives rather than spanning the
         full width, and the right column scrolls as one — its panels have
         natural height, so a long trace extends the column instead of
         crushing the Steps list to zero. -->
    <div class="grid min-h-0 flex-1 gap-3 lg:grid-cols-2 xl:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)]">
      <!-- Left column: code, then the playback controls beneath it -->
      <div class="flex min-h-0 min-w-0 flex-col gap-3">
      <!-- Code, with the executing line highlighted -->
      <section class="flex min-h-0 flex-1 flex-col rounded-2xl bg-white/[0.03] p-4 ring-1 ring-white/10">
        <header class="mb-3 flex shrink-0 items-center justify-between">
          <h3 class="text-xs tracking-wide text-dimmed uppercase">Code</h3>
          <span v-if="currentLine" class="font-mono text-xs text-primary">line {{ currentLine }}</span>
        </header>
        <div ref="codeEl" class="min-h-0 flex-1 overflow-auto">
          <div
            v-for="(line, i) in codeLines"
            :key="i"
            :data-active="currentLine === i + 1"
            class="flex gap-3 rounded px-2 py-0.5 font-mono text-sm leading-relaxed transition-colors"
            :class="currentLine === i + 1 ? 'bg-primary/15 ring-1 ring-primary/40' : ''"
          >
            <span
              class="w-7 shrink-0 select-none text-right text-xs leading-relaxed"
              :class="currentLine === i + 1 ? 'text-primary' : 'text-dimmed/60'"
            >{{ i + 1 }}</span>
            <span class="whitespace-pre"><span
              v-for="(tok, j) in line"
              :key="j"
              :class="TONE_CLASS[tok.tone]"
            >{{ tok.text }}</span></span>
          </div>
        </div>
      </section>

        <!-- Player: explanation + scrubber + transport, directly under the
             code it drives. shrink-0 so the code panel above absorbs slack. -->
        <div
          class="flex shrink-0 flex-col gap-2 rounded-2xl bg-black/80 px-4 py-3 ring-1 ring-white/15 backdrop-blur-2xl"
        >
          <section
            v-if="note"
            class="rounded-xl bg-primary/10 px-3 py-2 ring-1 transition-colors"
            :class="currentEvent?.op === 'note' ? 'ring-primary' : 'ring-primary/25'"
          >
            <h3 class="mb-0.5 text-xs tracking-wide text-primary/70 uppercase">Why this step matters</h3>
            <p class="text-sm text-default">{{ note }}</p>
          </section>

          <USlider v-model="index" :min="0" :max="trace.length" :step="1" @change="stop" />

          <div class="flex flex-wrap items-center justify-center gap-2">
            <UButton icon="i-lucide-rotate-ccw" color="neutral" variant="ghost" square :disabled="index === 0" @click="restart">
              <span class="sr-only">Restart</span>
            </UButton>
            <UButton icon="i-lucide-chevron-left" color="neutral" variant="subtle" :disabled="index === 0" @click="stepPrev">
              Prev
            </UButton>
            <UButton :icon="playing ? 'i-lucide-pause' : 'i-lucide-play'" color="primary" @click="toggle">
              {{ playing ? 'Pause' : 'Play' }}
            </UButton>
            <UButton
              trailing-icon="i-lucide-chevron-right"
              color="neutral"
              variant="subtle"
              :disabled="index === trace.length"
              @click="stepNext"
            >
              Next
            </UButton>

            <span class="mx-1 h-6 w-px bg-white/10" />

            <UButton
              icon="i-lucide-lightbulb"
              color="neutral"
              variant="subtle"
              :disabled="!notes.length"
              :title="notes.length ? 'Jump to the next authored insight' : 'This solution has no Counter.mark() notes'"
              @click="nextInsight"
            >
              Insight
            </UButton>

            <div class="flex items-center gap-1 rounded-lg p-0.5 ring-1 ring-white/10">
              <button
                v-for="s in [0.5, 1, 2]"
                :key="s"
                type="button"
                class="rounded-md px-2 py-1 font-mono text-xs transition-colors"
                :class="speed === s ? 'bg-primary/20 text-primary' : 'text-dimmed hover:text-default'"
                @click="speed = s"
              >{{ s }}x</button>
            </div>
          </div>
          <p class="text-center text-xs text-dimmed">
            <kbd class="font-mono">←</kbd> / <kbd class="font-mono">→</kbd> step ·
            <kbd class="font-mono">space</kbd> play
          </p>
        </div>
      </div>

      <!-- Right column: panels sit fixed and each scrolls internally. The
           column's own overflow is a safety valve — on a short viewport the
           fixed panels plus the Steps floor can exceed the available height,
           and scrolling beats clipping. -->
      <div class="flex min-h-0 min-w-0 flex-col gap-3 overflow-y-auto pr-1">
        <!-- Variables: the scalars the instrumented structures never see -->
        <section class="shrink-0 rounded-2xl bg-white/[0.03] p-4 ring-1 ring-white/10">
          <header class="mb-3 flex items-center justify-between">
            <h3 class="text-xs tracking-wide text-dimmed uppercase">Variables</h3>
            <span class="font-mono text-xs text-dimmed">{{ opsSoFar }} ops so far</span>
          </header>
          <div v-if="!locals.length" class="py-3 text-center text-sm text-dimmed">
            No scalar variables in scope yet.
          </div>
          <div v-else class="flex flex-wrap gap-2">
            <div
              v-for="l in locals"
              :key="l.name"
              class="flex items-baseline gap-2 rounded-lg px-2.5 py-1.5 font-mono text-sm ring-1 transition-colors"
              :class="l.changed ? 'bg-primary/20 text-primary ring-primary' : 'text-toned ring-white/10'"
            >
              <span class="text-dimmed">{{ l.name }}</span>
              <span>{{ typeof l.value === 'string' ? JSON.stringify(l.value) : l.value }}</span>
            </div>
          </div>

          <!-- Sequence + pointer overlay, when problem.json declares one -->
          <div v-if="sequenceValue" class="mt-4 border-t border-white/10 pt-3">
            <SequenceView :sequence="sequenceValue" :pointers="pointerValues" />
          </div>
        </section>

        <!-- Memory: live contents of every tracked structure -->
        <section class="shrink-0 rounded-2xl bg-white/[0.03] p-4 ring-1 ring-white/10">
          <header class="mb-3 flex items-center justify-between">
            <h3 class="text-xs tracking-wide text-dimmed uppercase">Memory</h3>
            <span class="font-mono text-xs text-dimmed">{{ structs.length }} tracked</span>
          </header>
          <div v-if="!structs.length" class="py-3 text-center text-sm text-dimmed">
            No tracked structures in this run.
          </div>
          <div v-else class="grid gap-3 sm:grid-cols-2">
            <StructureBox
              v-for="id in structs"
              :key="id"
              :struct-id="id"
              :state="state[id]"
              :active="isActive(id)"
              :current-event="currentEvent"
              :ops="opCounts[id] || 0"
            />
          </div>
        </section>

        <!-- Call stack: only shown when the solution actually recurses -->
        <section v-if="showCallStack" class="shrink-0 rounded-2xl bg-white/[0.03] p-4 ring-1 ring-white/10">
          <header class="mb-3 flex items-center justify-between">
            <h3 class="text-xs tracking-wide text-dimmed uppercase">Call stack</h3>
            <span class="font-mono text-xs text-dimmed">depth {{ callStack.length }}</span>
          </header>
          <div v-if="!callStack.length" class="py-3 text-center text-sm text-dimmed">empty</div>
          <ol v-else class="flex max-h-40 flex-col-reverse gap-1 overflow-y-auto">
            <li
              v-for="(f, i) in callStack"
              :key="i"
              class="rounded-md px-2 py-1 font-mono text-xs ring-1"
              :class="i === callStack.length - 1 ? 'bg-primary/15 text-primary ring-primary/40' : 'text-toned ring-white/10'"
              :style="{ marginLeft: `${i * 0.75}rem` }"
            >
              {{ f.func }}({{ Object.entries(f.args).map(([k, v]) => `${k}=${typeof v === 'string' ? JSON.stringify(v) : v}`).join(', ') }})
            </li>
          </ol>
        </section>

        <!-- Steps: fixed box, scrolled internally, so Variables and Memory
             stay put while the trace moves. flex-1 claims the leftover
             height, and min-h is the floor that keeps it from collapsing —
             without it, the shrink-0 panels above take the whole budget and
             this list gets squeezed to zero. -->
        <section class="flex min-h-[15rem] flex-1 flex-col rounded-2xl bg-white/[0.03] p-4 ring-1 ring-white/10">
          <header class="mb-3 flex shrink-0 items-center justify-between">
            <h3 class="text-xs tracking-wide text-dimmed uppercase">Steps</h3>
            <span class="font-mono text-xs text-dimmed">{{ index }} / {{ trace.length }}</span>
          </header>
          <ol ref="logEl" class="min-h-0 flex-1 space-y-0.5 overflow-y-auto pr-1">
            <li
              v-for="(e, i) in trace"
              :key="i"
              :data-active="i === index - 1"
              class="flex cursor-pointer items-baseline gap-2 rounded px-2 py-1 font-mono text-xs transition-colors"
              :class="i === index - 1
                ? 'bg-primary/15 text-primary ring-1 ring-primary/40'
                : i < index
                  ? 'text-toned hover:bg-white/5'
                  : 'text-dimmed/50 hover:bg-white/5'"
              @click="stop(); index = i + 1"
            >
              <span class="w-6 shrink-0 text-right opacity-60">{{ i + 1 }}</span>
              <span v-if="e.line" class="w-8 shrink-0 opacity-60">L{{ e.line }}</span>
              <span class="truncate">
                <template v-if="e.op === 'note'">— {{ e.text }}</template>
                <template v-else-if="e.op === 'call' || e.op === 'return'">{{ describeEvent(e) }}</template>
                <template v-else>{{ e.struct }} · {{ describeEvent(e) }}</template>
              </span>
            </li>
          </ol>
        </section>
      </div>
    </div>
  </div>
</template>
