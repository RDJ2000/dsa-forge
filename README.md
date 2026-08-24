# dsa-forge

A long-haul (3–6 month) DSA prep system, built around one idea: **learn the pattern from a good worked example first, then drill variants** — not "solve 500 random problems and hope patterns emerge."

Interest is carried by the systems-building track (`builds/`), not gamification: the hardest, most differentiating category here is systems-flavored DSA (LRU/LFU, rate limiters, consistent hashing, concurrency primitives, LSM trees/WAL) — and instead of just solving problems about them, you implement the real thing, feeding directly into [BurrowDB](../) and Project Astrum.

## How a topic works

Every topic folder (e.g. `categories/sliding-window/`) has:

- **`PATTERN.md`** — one canonical exemplar problem, solved with full reasoning: naive approach and why it's tempting, the key insight, the optimal approach annotated line by line, complexity trade-offs, and where else the pattern shows up. Read this *before* attempting anything else in the topic — see `TEMPLATE.md` for the format.
- **`compare-contrast/`** — pairs of similar-looking problems with *different* optimal solutions, or one lookalike where the pattern doesn't apply. This is the actual interview skill: recognizing which pattern fits. Shared comparisons (e.g. Sliding Window vs. Two Pointers) live once, in whichever topic wrote them first, and are linked from the other side rather than duplicated.
- **`reps/`** — your own dated attempts. One file per sitting, not per problem — a rep can cover several problems in one session.
- **`journal.md`** — a short teach-back writeup after you've done a few reps. Forces the Feynman pass. These compound into portfolio material over time.

## The catalog

[`categories/catalog.json`](categories/catalog.json) is the single source of truth for the taxonomy: every pattern's slug, display title, roadmap phase, one-line summary, the **tell** (how you recognize it in an interview), and its related patterns. The app reads this to render the whole tree grouped by roadmap phase — a pattern appears the moment it's listed, even before any content exists for it.

Each pattern's **status is derived from disk**, never tracked by hand (a status field would just go stale):

| Status | Means |
|---|---|
| `runnable` | has `solution.py` + `problem.json` — the live execution view works |
| `exemplar` | has `PATTERN.md` — prose only, still worth reading |
| `planned` | listed in the catalog, nothing written yet |

**All 31 are currently `runnable`** — each has a worked `PATTERN.md`, an instrumented `solution.py`, and a `problem.json`. Nine also ship a `solution_naive.py` whose growth curve is plotted against the real one. A naive comparison is only included where it's *honest*: some patterns (trie, KMP) do their work in uninstrumented Python, so a chart would show a meaningless flat line rather than a real contrast.

Adding a pattern = add an entry to `catalog.json` and create `categories/<slug>/`. Folders are flat and slugs are routable, so DP sub-patterns live as `dp-1d`, `dp-knapsack`, … rather than nested — grouping is expressed in the catalog's `phase` field, not the filesystem.

## Why pattern-first, not data-structure-first

The first draft of this tree organized by data structure (arrays, trees, graphs...), with techniques like Sliding Window filed as a sub-topic of "arrays." That's backwards for how the method actually works: in an interview, you don't think "this is an array problem," you think "this smells like a sliding window." Filing by data structure hides that recognition step instead of training it. So the top-level categories below are patterns — data structure is metadata (tagged inside each `PATTERN.md`), not the folder hierarchy.

## Category tree (31 patterns)

> The table below is a reading aid. [`categories/catalog.json`](categories/catalog.json) is authoritative — update that, not this.


| Category | Core patterns covered |
|---|---|
| `two-pointers` | Converging pairs/triplets on sorted input, same-direction partitioning |
| `sliding-window` | Fixed-size window, variable-size (shrink-on-violation), monotonic deque |
| `fast-slow-pointers` | Cycle detection, middle-of-list, palindrome checks |
| `linked-list-patterns` | In-place reversal (whole list, sublist, k-group), plus construction/merge problems (merge two sorted lists, add two numbers, copy list with random pointer) |
| `merge-intervals` | Overlap merge/insert, interval scheduling |
| `cyclic-sort` | Missing/duplicate detection when values are in range 1..n |
| `hashing-patterns` | Frequency counting, prefix-sum + hashmap, grouping |
| `stack-patterns` | Monotonic stack, expression parsing, matching/nesting |
| `top-k-heap` | K largest/smallest, two heaps (running median), merge-K |
| `binary-search` | Classic search on sorted data, binary search on the answer space |
| `tree-bfs-dfs` | Level-order, pre/in/post DFS, BST properties, path problems |
| `trie-patterns` | Prefix search, autocomplete, word search |
| `graph-bfs-dfs` | Traversal/components, topo sort, shortest paths, MST — plus advanced (flow, bipartite matching, SCC) as optional stretch |
| `union-find` | Dynamic connectivity, Kruskal's MST, cycle detection |
| `backtracking` | Subsets/permutations/combinations, constraint satisfaction, pruning |
| `greedy` | Interval/activity selection, exchange-argument problems |
| `dp-1d` · `dp-2d-grid` · `dp-knapsack` · `dp-interval` · `dp-tree` · `dp-bitmask` · `dp-graphs` | Dynamic Programming, split seven ways — see below |
| `bit-manipulation` | XOR tricks, bitmasking, counting bits |
| `math-number-theory` | GCD/LCM, primes/sieve, modular arithmetic, combinatorics |
| `string-algorithms` | KMP, Z-function, Rabin-Karp, palindrome techniques, suffix arrays/automaton (optional/advanced) |
| `range-queries` | Segment tree, Fenwick tree, sparse table — optional/advanced, toughest-bar territory |
| `cache-design` · `rate-limiting` · `consistent-hashing` · `concurrency-primitives` | Systems-flavored DSA — each also a from-scratch `builds/` target |

**Dynamic Programming carries its own phase** rather than being a minor bucket — it's too heavily weighted at hard bars to bury. Each of its seven sub-patterns is a separate top-level slug with its own `PATTERN.md`, because the *recognition* step differs enough between them (spotting an interval DP is a different skill from spotting a knapsack) to warrant separate exemplars.

## Known gaps (deliberate)

A coverage analysis against NeetCode 150 and Grokking's ~24 patterns (2026-08-24) found this tree at or above parity with both. Two gaps were fixed as a result (`linked-list-patterns` broadened beyond reversal, suffix structures restored under `string-algorithms`). Two more were identified and **deliberately left out**, not forgotten:

- **Probabilistic/randomized structures** (reservoir sampling, bloom filters, skip lists) — real gap for a systems-leaning "toughest bar" target, skipped for now to keep the tree tighter. Revisit if reps start surfacing these.
- **Basic computational geometry** — rare outside specific companies, lowest priority.
- **OOD/LLD design questions** (parking lot, elevator system) — a different skill from DSA entirely, not a missing pattern. Would be a separate track, not a folder here.

## Roadmap (24 weeks)

| Weeks | Phase | Categories |
|---|---|---|
| 1–3 | Array/string/hash foundations | Two Pointers, Sliding Window, Hashing Patterns, Cyclic Sort |
| 4 | Stacks | Stack Patterns |
| 5 | Linked lists | Fast & Slow Pointers, Linked List Patterns |
| 6–7 | Heaps & search | Top-K/Heap, Merge Intervals, Binary Search |
| 8–9 | Trees & tries | Tree BFS/DFS, Trie Patterns |
| 10–11 | Graphs | Graph BFS/DFS, Union-Find |
| 12–13 | Backtracking & greedy | Backtracking, Greedy |
| 14–17 | Dynamic Programming | All DP subfolders — heaviest single block |
| 18 | Bit manipulation & math | Bit Manipulation, Math & Number Theory (light, folded in as needed) |
| 19 | String algorithms | String Algorithms |
| 20–22 | Systems-flavored DSA + builds | Cache design, rate limiting, consistent hashing, concurrency — plus real **builds**: B+Tree, LSM tree/WAL, LRU/LFU, consistent-hashing ring, rate limiter. The differentiator section. |
| 23–24 | Synthesis + advanced/optional | Range Queries, graph advanced (flow/bipartite/SCC), mixed mock-interview problems combining patterns, system design pairing, retro |

**Checkpoint:** around week 6–8, once the method's proven out, decide whether `tracker.md` graduates into a small app. Not committed yet — revisit then.

## The app

`app/` is a small Vue 3 + Nuxt UI companion app that turns a pattern's content into something you can *run*, not just read. It reuses [BigO](../bigo)'s proven execution engine (instrumented Python data structures, a Pyodide worker, least-squares growth-curve fitting) as a library, with no game/slot-filling layer — this is a measurement and visualization tool for your own study, not a puzzle.

For a topic to become runnable in the app, add two files alongside its `PATTERN.md`:

- **`solution.py`** — a `solve(...)` function written against the instrumented types (`Array`, `HashMap`, `HashSet`, `Stack`, `Deque`, `Heap`) instead of raw Python built-ins, so every operation is counted. Call `Counter.mark("why this matters")` at the moments your `PATTERN.md` reasoning cares about — that note surfaces in the live diagram synced to the exact execution step, which is what makes the explanation "live" rather than static prose. Every traced event also records **which line of this file caused it** (`Counter._current_line` walks the stack to the frame belonging to the compiled solution), so the live view can highlight the executing line — no annotation needed on your part.
- **`problem.json`** — `tests` (correctness cases), `scaling` (a generator + input sizes to measure at), and `expected` (`{ time, space }` complexity, checked against what's actually measured). Optionally `visualize: { sequence, pointers }` — name the local holding the input and the locals acting as indices into it, and the live view draws the input as cells with those pointers marked and the span between them shaded. This is what makes sliding-window and two-pointer patterns legible; it's declared rather than inferred because a wrong guess here is worse than no diagram.
- **`solution_naive.py`** *(optional)* — a **correct but deliberately slower** version of the same problem. It's run on the same inputs and plotted as a dashed second curve, with the concrete multiplier at the largest `n`. A naive version that fails its tests is reported as an authoring error rather than silently plotted; a *wrong* solution teaches nothing about complexity.

Run it: `npm install && npm run dev` from `app/`, or `npm run dev --prefix dsa-forge/app` from the repo root. `categories/sliding-window/` has a complete example to copy from.

Routes: `/` is the landing page, `/patterns` the catalog, `/pattern/<slug>` an individual pattern.

**The live-execution view** (the "Watch live execution" button, after a run) opens a fullscreen sheet laid out as bento compartments:

| Panel | Shows |
|---|---|
| Code | Your `solution.py`, with the line that caused the current step highlighted |
| Data trace | The chronological operation log; click any row to jump straight to that step |
| Variables | Scalar locals (`left`, `right`, `best`…), flashing when they change, plus the running op count |
| Sequence | The input as cells with pointers marked and the window shaded — when `visualize` is declared |
| Memory | Live contents of every tracked structure — real cells, keys, and values |
| Call stack | Recursion depth and the current call path — shown only when the solution actually recurses |
| Why this step matters | The `Counter.mark()` note in force, pinned beside the controls |

Step with **Prev/Next** (or `←`/`→`), play/pause with `space`, scrub, jump to the next authored insight, or change speed (0.5×/1×/2×). Complexity charts stay inline on the pattern page rather than in the sheet — they're glanceable results, not something you step through.

**Why the variables panel matters:** the instrumented structures only see operations on themselves. `left` and `right` in a sliding window are plain Python locals — the whole lesson, and invisible to the counter. They're captured by walking to the solution's own stack frame (the same walk that produces line numbers) and reading `f_locals`, so no annotation is needed when authoring. It only runs while tracing, so the scaling runs stay fast.

## Deploying

The app is a static SPA — Python runs client-side in the visitor's browser via Pyodide, so there is no server component and nothing to pay for beyond hosting.

[`vercel.json`](vercel.json) at the repo root is already configured. **Set Vercel's Root Directory to `dsa-forge`** (this folder), *not* `dsa-forge/app` — the app imports pattern content from `categories/`, which sits outside `app/`, so a narrower root would build with an empty catalog.

```
Root Directory     dsa-forge
Build Command      cd app && npm install && npm run build   (from vercel.json)
Output Directory   app/dist                                  (from vercel.json)
```

The `rewrites` rule sends every path to `index.html` so client-side routes like `/pattern/dp-knapsack` survive a hard refresh — without it those 404 on Vercel while working fine in dev.

First visit downloads the Pyodide runtime (~10 MB) from a CDN before anything can execute; it is cached afterwards.

To check the production build locally:

```bash
cd app && npm run build && npm run preview
```

## Verifying content

```bash
python scripts/verify.py                    # all patterns
python scripts/verify.py two-pointers dp-1d # just these
```

`runtime.py` and `harness.py` are plain Python — nothing in them needs Pyodide — so this runs the **exact code path the browser does**: correctness tests, the scaling runs, the trace, and the naive comparison. It then classifies the measured curves and checks them against each `problem.json`'s `expected`, so a solution whose complexity has silently regressed fails here rather than looking fine in the UI. It also flags a `visualize` block naming locals the trace never captured, which would otherwise be a silent no-op.

Run it after touching any `solution.py`, `problem.json`, or the instrumented runtime. `cd app && npm run check` does the same job for Vue templates.

## Tracking

`tracker.md` tracks **patterns**, not problems solved — each pattern has a last-practiced date, a next-due date (spaced repetition), and a self-rated confidence. "Sliding window: 12 reps, last seen 9 days ago, due for review" is the unit of progress here, not a problem counter.

## Retros

`retros/` holds a short reflection at the end of each phase (roughly monthly) — what patterns are solid, what's still shaky, whether the pacing needs adjusting.
