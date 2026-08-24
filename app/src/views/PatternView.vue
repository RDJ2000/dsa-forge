<script setup>
import { computed, ref } from 'vue'
import { marked } from 'marked'
import { getPattern } from '../lib/patterns'
import { usePyodide } from '../composables/usePyodide'
import { highlightLine } from '../lib/highlightPython'
import { GLASS_ROOT, GLASS_SHEET } from '../lib/theme'
import AmbientGlow from '../components/AmbientGlow.vue'
import ComplexityPanel from '../components/ComplexityPanel.vue'
import ExecutionDiagram from '../components/ExecutionDiagram.vue'

const props = defineProps({ slug: { type: String, required: true } })

const pattern = getPattern(props.slug)
const html = pattern?.markdown ? marked.parse(pattern.markdown) : ''

const TONE_CLASS = {
  keyword: 'text-primary',
  builtin: 'text-success',
  string: 'text-warning',
  number: 'text-warning',
  comment: 'text-dimmed',
  punctuation: 'text-dimmed',
  plain: 'text-default',
}

const codeLines = computed(() => (pattern?.solution ?? '').split('\n').map(highlightLine))

const { run } = usePyodide()
const running = ref(false)
const result = ref(null)
const error = ref(null)
const diagramOpen = ref(false)

const traceSteps = computed(() => result.value?.trace?.length ?? 0)

async function runSolution() {
  if (!pattern?.solution || !pattern?.problem) return
  running.value = true
  error.value = null
  result.value = null
  diagramOpen.value = false
  try {
    result.value = await run(
      pattern.solution,
      pattern.problem.tests,
      pattern.problem.scaling,
      undefined,
      pattern.naive ?? undefined
    )
  } catch (e) {
    error.value = e.message || String(e)
  } finally {
    running.value = false
  }
}
</script>

<template>
  <div v-if="!pattern" class="text-sm text-muted">Pattern "{{ slug }}" not found.</div>

  <div v-else class="flex flex-col gap-14">
    <!-- Reading + code: code stays sticky while you read, but carries no
         height cap of its own — a fixed-height, self-scrolling sidebar is
         exactly what was clipping the live diagram, so results live outside
         this grid entirely (below) where they can use the full page width. -->
    <!-- Base track is minmax(0,1fr), not the implicit `auto`: an auto track
         refuses to shrink below its content's min-content width, so a long
         code line in the prose pushed this column wider than the viewport
         on narrow screens. -->
    <div class="grid grid-cols-[minmax(0,1fr)] gap-12 lg:grid-cols-[minmax(0,1fr)_28rem] lg:items-start 2xl:grid-cols-[minmax(0,1fr)_32rem] 2xl:gap-16">
      <div class="min-w-0 max-w-[74ch]">
        <RouterLink to="/patterns" class="text-sm text-muted hover:text-primary">← patterns</RouterLink>
        <div class="mt-3 flex flex-wrap items-center gap-3">
          <h1 class="text-3xl font-semibold tracking-tight text-highlighted">{{ pattern.title }}</h1>
          <UBadge v-if="pattern.phase" color="neutral" variant="subtle">
            {{ pattern.phase.title }} · wk {{ pattern.phase.weeks }}
          </UBadge>
        </div>
        <p v-if="pattern.summary" class="mt-2 text-[1.0625rem] leading-relaxed text-muted">
          {{ pattern.summary }}
        </p>
        <p v-if="pattern.tell" class="mt-2 text-sm text-dimmed">
          <span class="text-dimmed/70">Tell:</span> {{ pattern.tell }}
        </p>

        <!-- eslint-disable-next-line vue/no-v-html -->
        <div v-if="html" class="prose-pattern mt-7" v-html="html" />
        <UAlert
          v-else
          class="mt-7"
          color="neutral"
          variant="subtle"
          title="No exemplar written yet"
          :description="`Copy TEMPLATE.md to categories/${slug}/PATTERN.md to write the worked example for this pattern.`"
        />

        <div v-if="pattern.related.length" class="mt-8 border-t border-default pt-4">
          <h2 class="mb-2 text-xs tracking-wide text-dimmed uppercase">Related patterns</h2>
          <div class="flex flex-wrap gap-2">
            <RouterLink
              v-for="r in pattern.related"
              :key="r.slug"
              :to="`/pattern/${r.slug}`"
              class="rounded-lg px-2.5 py-1 text-sm text-toned ring-1 ring-white/10 transition-colors hover:text-highlighted hover:ring-white/25"
            >{{ r.title }}</RouterLink>
          </div>
        </div>
      </div>

      <!-- Capped to the viewport so the panel never outgrows the screen: the
           code scrolls inside its own card while the header and the Watch
           button stay pinned. Without the cap a long solution pushes "Watch
           live execution" below the fold, and because the panel is sticky
           you can't scroll down to reach it. -->
      <div
        id="run-it"
        class="flex flex-col gap-4 scroll-mt-24 lg:sticky lg:top-24 lg:max-h-[calc(100vh-9rem)]"
      >
        <template v-if="pattern.solution && pattern.problem">
          <div class="flex shrink-0 items-center justify-between">
            <h2 class="text-sm font-semibold tracking-wide text-muted uppercase">Run it</h2>
            <UButton :loading="running" color="primary" @click="runSolution">Run &amp; measure</UButton>
          </div>

          <UCard
            :ui="{
              root: `${GLASS_ROOT} flex min-h-0 flex-1 flex-col`,
              body: 'p-4 min-h-0 flex-1 overflow-auto',
            }"
            class="min-h-[8rem]"
          >
            <pre class="font-mono text-sm leading-relaxed"><code><template v-for="(line, i) in codeLines" :key="i"><span
                  v-for="(tok, j) in line"
                  :key="j"
                  :class="TONE_CLASS[tok.tone]"
                >{{ tok.text }}</span><br v-if="i < codeLines.length - 1" /></template></code></pre>
          </UCard>

          <!-- Appears only once there's a trace to replay. The diagram opens
               in a fullscreen modal rather than inline: replaying execution
               is a focused activity that wants the whole viewport (wide
               arrays/hashmaps were clipping before), and the Counter.mark()
               notes narrate it, so it doesn't need the prose beside it. -->
          <UButton
            v-if="result && result.tests.passed && traceSteps"
            icon="i-lucide-play"
            color="neutral"
            variant="subtle"
            size="lg"
            block
            class="pulse-cta shrink-0"
            @click="diagramOpen = true"
          >
            Watch live execution
            <template #trailing>
              <span class="ml-auto font-mono text-xs text-dimmed">{{ traceSteps }} steps</span>
            </template>
          </UButton>

          <UAlert v-if="error" class="shrink-0" color="error" variant="subtle" :title="error" />

          <UAlert
            v-if="result && !result.tests.passed"
            class="shrink-0"
            color="error"
            variant="subtle"
            title="Correctness check failed"
            :description="result.tests.error || `expected ${JSON.stringify(result.tests.failing?.expect)}, got ${JSON.stringify(result.tests.got)}`"
          />
        </template>

        <UAlert
          v-else
          color="neutral"
          variant="subtle"
          title="Nothing to run yet"
          :description="`Add categories/${slug}/solution.py and problem.json to measure this pattern's complexity and step through its execution.`"
        />
      </div>
    </div>

    <!-- Results: full page width, not squeezed into the sidebar, so the
         live diagram has room for wide arrays/hashmaps without clipping. -->
    <div v-if="result && result.tests.passed" id="analysis" class="flex flex-col gap-6 scroll-mt-24">
      <ComplexityPanel
        :points="result.points"
        :expected="pattern.problem.expected"
        :naive="result.naive ?? null"
      />
    </div>

    <UModal
      v-model:open="diagramOpen"
      fullscreen
      :title="`${slug} — live execution`"
      :ui="{
        overlay: 'z-40',
        content: `${GLASS_SHEET} rounded-none z-50`,
        header: 'relative z-10 min-h-0 items-center border-b border-white/10 px-5 py-2',
        title: 'text-sm font-medium',
        body: 'relative flex min-h-0 flex-1 flex-col overflow-hidden p-4 xl:p-6',
      }"
    >
      <template #body>
        <AmbientGlow absolute />
        <div class="relative mx-auto flex min-h-0 w-full max-w-[1800px] flex-1 flex-col">
          <ExecutionDiagram
            v-if="result"
            :trace="result.trace"
            :source="pattern.solution"
            :visualize="pattern.problem?.visualize ?? null"
          />
        </div>
      </template>
    </UModal>
  </div>
</template>

<style scoped>
.prose-pattern :deep(h1),
.prose-pattern :deep(h2) {
  margin-top: 1.75em;
  margin-bottom: 0.6em;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: var(--ui-text-highlighted);
}
.prose-pattern :deep(*:first-child) {
  margin-top: 0;
}
.prose-pattern :deep(h1) {
  font-size: 1.375rem;
}
.prose-pattern :deep(h2) {
  font-size: 1.1875rem;
}
.prose-pattern :deep(p),
.prose-pattern :deep(li) {
  color: var(--ui-text-toned);
  line-height: 1.75;
  font-size: 1.0625rem;
}
.prose-pattern :deep(p) {
  margin: 0.75em 0;
}
.prose-pattern :deep(ul) {
  margin: 0.6em 0;
  padding-left: 1.25em;
  list-style: disc;
}
.prose-pattern :deep(li) {
  margin: 0.35em 0;
}
.prose-pattern :deep(strong) {
  color: var(--ui-text-highlighted);
  font-weight: 600;
}
.prose-pattern :deep(code) {
  font-family: var(--font-mono);
  font-size: 0.85em;
  background: color-mix(in srgb, var(--ui-bg-elevated) 55%, transparent);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 4px;
  padding: 0.1em 0.35em;
}
.prose-pattern :deep(pre) {
  background: color-mix(in srgb, var(--ui-bg-elevated) 45%, transparent);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  padding: 0.9em 1.1em;
  overflow-x: auto;
  margin: 1em 0;
}
.prose-pattern :deep(pre code) {
  background: none;
  border: none;
  padding: 0;
}
</style>
