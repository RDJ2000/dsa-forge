// The catalog (categories/catalog.json) is the source of truth for which
// patterns exist and how they're grouped; the filesystem only supplies each
// one's content. That split means a pattern shows up in the app — with its
// real title, phase, and a "planned" badge — the moment it's listed, rather
// than only once someone has written a PATTERN.md for it.
import catalog from '../../../categories/catalog.json'

const markdownFiles = import.meta.glob('../../../categories/*/PATTERN.md', {
  query: '?raw',
  import: 'default',
  eager: true,
})
const solutionFiles = import.meta.glob('../../../categories/*/solution.py', {
  query: '?raw',
  import: 'default',
  eager: true,
})
// Optional: a correct-but-slower version, run alongside the real one so the
// two growth curves can be shown diverging.
const naiveFiles = import.meta.glob('../../../categories/*/solution_naive.py', {
  query: '?raw',
  import: 'default',
  eager: true,
})
const problemFiles = import.meta.glob('../../../categories/*/problem.json', {
  eager: true,
})

const md = (slug) => markdownFiles[`../../../categories/${slug}/PATTERN.md`] ?? null
const py = (slug) => solutionFiles[`../../../categories/${slug}/solution.py`] ?? null
const naive = (slug) => naiveFiles[`../../../categories/${slug}/solution_naive.py`] ?? null

function problem(slug) {
  const mod = problemFiles[`../../../categories/${slug}/problem.json`]
  return mod ? (mod.default ?? mod) : null
}

/**
 * How far along a pattern is, derived from what's on disk rather than
 * tracked by hand — a status field in the catalog would just go stale.
 *   runnable — has a solution + problem, so the live view works
 *   exemplar — prose only, still worth reading
 *   planned  — listed in the catalog, nothing written yet
 */
function statusOf(slug) {
  if (py(slug) && problem(slug)) return 'runnable'
  if (md(slug)) return 'exemplar'
  return 'planned'
}

export const phases = catalog.phases

/** Every catalog pattern, in catalog order, with its derived status. */
export function listPatterns() {
  return catalog.patterns.map((p) => ({ ...p, status: statusOf(p.slug) }))
}

/** Catalog patterns grouped by phase, phases in roadmap order, empties dropped. */
export function listByPhase() {
  const all = listPatterns()
  return catalog.phases
    .map((phase) => ({
      ...phase,
      patterns: all.filter((p) => p.phase === phase.id),
    }))
    .filter((phase) => phase.patterns.length > 0)
}

export function getPattern(slug) {
  const entry = catalog.patterns.find((p) => p.slug === slug)
  if (!entry) return null

  const related = (entry.related || [])
    .map((s) => catalog.patterns.find((p) => p.slug === s))
    .filter(Boolean)
    .map((p) => ({ slug: p.slug, title: p.title, status: statusOf(p.slug) }))

  return {
    ...entry,
    status: statusOf(slug),
    phase: catalog.phases.find((ph) => ph.id === entry.phase) ?? null,
    related,
    markdown: md(slug),
    solution: py(slug),
    naive: naive(slug),
    problem: problem(slug),
  }
}
