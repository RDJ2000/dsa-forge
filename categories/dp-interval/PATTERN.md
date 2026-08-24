# Pattern: DP — Interval

## Problem

**Longest Palindromic Subsequence.** Find the length of the longest subsequence of `s` that reads the same forwards and backwards. (A *subsequence* may skip characters; it needn't be contiguous.)

## The naive approach

Generate every subsequence and test each for palindromicity — O(2ⁿ · n).

## The key insight

**The state is a range `[i..j]`, and the answer for a range is built from strictly shorter ranges inside it.**

That's what separates interval DP from the linear kind. In [`dp-1d`](../dp-1d/PATTERN.md) the state is a single position and you sweep left to right. Here the state is a *pair of endpoints*, and the natural recurrence shrinks the range from both sides:

- If `s[i] == s[j]`, those two characters can both join the palindrome, wrapping whatever is best inside: `best(i+1, j-1) + 2`.
- Otherwise at least one of them is unusable, so drop one and take the better: `max(best(i+1, j), best(i, j-1))`.

The genuinely important part is the **iteration order**. You cannot loop `i` then `j` in the obvious way, because `best(i, j)` needs `best(i+1, j-1)` — a range that is *shorter*, not one that is earlier. So you must iterate by **length**: solve every range of length 2, then every range of length 3, and so on. By the time a length-`L` range is computed, every shorter range it depends on is already final.

```
length 1:  [0,0] [1,1] [2,2] [3,3]      ← base: single chars are palindromes
length 2:  [0,1] [1,2] [2,3]
length 3:  [0,2] [1,3]
length 4:  [0,3]                        ← the answer
```

Anyone who has written interval DP with the wrong loop order has watched it produce confident, wrong numbers — nothing errors, the table is simply read before it's written.

## The optimal approach

```python
def solve(s):
    n = len(s)
    if n == 0:
        return 0
    best = Array()                       # flattened: best[i][j] -> best[i*n + j]
    for _ in range(n * n):
        best.append(0)
    for i in range(n):
        best.set(i * n + i, 1)           # base: one character

    for length in range(2, n + 1):       # ← by LENGTH, not by index
        for i in range(n - length + 1):
            j = i + length - 1
            if s[i] == s[j]:
                inner = best.get((i + 1) * n + (j - 1)) if length > 2 else 0
                best.set(i * n + j, inner + 2)
            else:
                a = best.get((i + 1) * n + j)
                b = best.get(i * n + (j - 1))
                best.set(i * n + j, a if a > b else b)
    return best.get(n - 1)
```

**Complexity:** O(n²) time and O(n²) space — every `(i, j)` pair is computed once. Interval DP with a *split point* (below) is O(n³).

## Where else this pattern shows up

- **Matrix Chain Multiplication** — the archetype: try every split `k` inside `[i..j]`, giving the O(n³) shape.
- **Burst Balloons** — the trick is to iterate over the balloon burst **last** in a range, not first, which makes the subranges independent.
- **Palindrome Partitioning II** — minimum cuts, using a precomputed is-palindrome table.
- **Longest Palindromic Substring** — the contiguous cousin; expand-around-centre solves it in O(n²) with O(1) space.
- **Minimum Score Triangulation / Stone Game** — same range-splitting skeleton.

## Trade-offs / when NOT to use this

O(n²) space is the immediate constraint: at n = 10,000 the table is 10⁸ cells, which is out of reach. Unlike row-based grid DP, interval DP usually **cannot** be space-compressed, because a range depends on ranges that aren't in any single adjacent row.

If a problem looks interval-shaped but the ranges never actually interact — if each is independent — you don't need this at all. And if the contiguous version will do, expand-around-centre or a sliding window is dramatically cheaper than filling an n² table.
