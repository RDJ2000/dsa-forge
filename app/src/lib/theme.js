// Shared glass treatment for Nuxt UI's `:ui="{ root: ... }"` slot override —
// one definition so every card/panel gets the same frosted-glass look
// instead of copy-pasted class strings drifting apart per component.
//
// On a true AMOLED-black page, a translucent panel alone barely reads as
// "glass" — there's nothing colorful behind it to blur into a frost. Two
// things make it actually visible: a brighter edge (ring) plus a thin inset
// highlight along the top, the way iOS materials catch a hairline of light,
// and the ambient glow blobs in App.vue giving backdrop-blur something to
// diffuse in the first place.
export const GLASS_ROOT =
  'bg-elevated/55 backdrop-blur-2xl backdrop-saturate-150 ring-1 ring-white/15 ' +
  'shadow-[inset_0_1px_0_rgba(255,255,255,0.09),0_20px_45px_-15px_rgba(0,0,0,0.6)]'

// Fullscreen surfaces (the live-execution sheet) can't use GLASS_ROOT: at 55%
// opacity the page behind — including its sticky header — reads straight
// through, which looks like a rendering bug rather than a material. An iOS
// fullscreen sheet is opaque; it gets its depth from its own AmbientGlow layer
// plus the glass cards floating on top of it.
export const GLASS_SHEET = 'bg-black/95 backdrop-blur-2xl backdrop-saturate-150 ring-0'
