# Pattern: DP — 2D & Grid

## Problem

**Unique Paths.** On an `m × n` grid, moving only right or down, how many distinct paths lead from the top-left to the bottom-right?

## The naive approach

Recurse from the start, branching right and down, counting the paths that arrive.

**Complexity:** O(2^(m+n)) — and massively redundant, because cell `(3,3)` is reached by many different prefixes, each of which re-explores everything beneath it.

## The key insight

**Two indices in the state means a 2D table.**

The recurrence is almost embarrassingly simple once you look backwards instead of forwards. To stand on cell `(r, c)` you must have arrived from directly above or directly left — there is no other way in. So:

```
paths(r, c) = paths(r-1, c) + paths(r, c-1)
```

with the top row and left column all equal to 1 (only one straight-line route along each).

The generalisation worth carrying: when a problem involves **two sequences**, or **a position plus a resource**, or **a grid**, the state needs two indices and the table is 2D. Edit distance compares two strings — state is `(i, j)`, positions in each. Knapsack pairs an item index with remaining capacity.

The second insight is **space compression**. Each row depends only on the row immediately above it, so you never need the whole `m × n` table. Keep one row and overwrite it left to right: when computing `row[c]`, the value still sitting in `row[c]` is the row above (not yet overwritten), and `row[c-1]` is already the current row. Both operands are exactly what the recurrence wants.

```
row before:  [1, 1, 1, 1]        ← previous row
computing c=1: row[1] = row[1] + row[0]
                        ↑above    ↑left(current)
```

That drops O(m·n) space to **O(n)**.

## The optimal approach

```python
def solve(rows, cols):
    row = Array()
    for _ in range(cols):
        row.append(1)                  # top row: one path along it
    for r in range(1, rows):
        for c in range(1, cols):
            # row[c] is still the row above; row[c-1] is already updated
            row.set(c, row.get(c) + row.get(c - 1))
    return row.get(cols - 1) if cols else 0
```

**Complexity:** O(m·n) time — the measured curve is O(n²) on a square grid. **O(n) space** after compression, down from O(m·n).

## Where else this pattern shows up

- **Edit Distance** — `dp[i][j]` = cost to turn `a[..i]` into `b[..j]`; three transitions (insert, delete, replace). The canonical two-sequence DP.
- **Longest Common Subsequence** — match ⇒ diagonal + 1; mismatch ⇒ best of dropping one character from either side.
- **Minimum Path Sum / Unique Paths II** — same grid walk with weights or blocked cells.
- **Maximal Square** — `dp[i][j]` = largest square with its bottom-right corner here, from the min of three neighbours.
- **Regular Expression Matching** — a two-sequence DP with awkward transitions; a good stress test of the recipe.

## Trade-offs / when NOT to use this

The table is O(m·n) memory before compression, which matters at scale. Compression is only valid when the recurrence reaches back a bounded number of rows **and** you don't need to reconstruct the path — walking back through the choices requires the full table.

Watch the **iteration order**. Every cell's dependencies must already be final when it's computed. Row-major works here because dependencies are above and left; a recurrence that reads *right* or *below* needs the loops reversed, and getting this wrong yields plausible-looking wrong numbers rather than an error.

If the grid has cycles, or movement isn't monotonic in one direction, there's no safe evaluation order and this stops being DP — use [`graph-bfs-dfs`](../graph-bfs-dfs/PATTERN.md) or Dijkstra instead.
