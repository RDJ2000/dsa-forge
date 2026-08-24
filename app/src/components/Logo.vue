<script setup>
// The mark: a three-node tree (the DSA half) whose root is struck into a
// spark (the forge half). Deliberately built from three big primitives so it
// still reads at 16px in a browser tab, where anything finer turns to mush.
defineProps({
  size: { type: Number, default: 32 },
  wordmark: { type: Boolean, default: false },
})
</script>

<template>
  <span class="inline-flex items-center gap-2.5">
    <svg
      :width="size"
      :height="size"
      viewBox="0 0 40 40"
      fill="none"
      role="img"
      aria-label="dsa-forge"
      class="shrink-0"
    >
      <!-- edges, drawn first so the nodes sit on top of them -->
      <path
        d="M20 15 L11 27 M20 15 L29 27"
        stroke="currentColor"
        stroke-width="2.2"
        stroke-linecap="round"
        class="text-primary/45"
      />
      <!-- child nodes: outlined, the "cold" half of the structure -->
      <circle cx="11" cy="29" r="4.6" fill="none" stroke="currentColor" stroke-width="2.2" class="text-primary/70" />
      <circle cx="29" cy="29" r="4.6" fill="none" stroke="currentColor" stroke-width="2.2" class="text-primary/70" />
      <!-- root: solid and hot -->
      <circle cx="20" cy="12" r="5.4" fill="currentColor" class="text-primary" />
      <!-- the spark coming off the strike -->
      <path
        d="M33 4.5c.35 2.6.9 3.15 3.5 3.5-2.6.35-3.15.9-3.5 3.5-.35-2.6-.9-3.15-3.5-3.5 2.6-.35 3.15-.9 3.5-3.5Z"
        fill="currentColor"
        class="text-primary"
      />
    </svg>
    <span v-if="wordmark" class="text-base font-semibold tracking-tight text-highlighted">
      dsa<span class="text-primary">-</span>forge
    </span>
  </span>
</template>
