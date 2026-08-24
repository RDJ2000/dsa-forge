<script setup>
// Soft color blobs sitting behind a surface. On true AMOLED black there's
// nothing for a glass panel's backdrop-blur to diffuse, so the glass reads
// flat — these give it something to frost against. Used behind the page and
// again inside the fullscreen sheet, which is opaque and therefore hides the
// page's own glow.
defineProps({
  absolute: { type: Boolean, default: false },
})
</script>

<template>
  <div
    class="pointer-events-none overflow-hidden"
    :class="absolute ? 'absolute inset-0' : 'fixed inset-0'"
    aria-hidden="true"
  >
    <div class="absolute -top-32 -left-32 h-[34rem] w-[34rem] rounded-full bg-primary/15 blur-[140px]" />
    <div class="absolute top-[45%] -right-40 h-[30rem] w-[30rem] rounded-full bg-success/10 blur-[140px]" />
    <div class="absolute bottom-[-10rem] left-[20%] h-[28rem] w-[28rem] rounded-full bg-primary/10 blur-[140px]" />
  </div>
</template>
