# Pattern: Backtracking

## Problem

**Subsets.** Given an array of distinct integers, return every possible subset (the power set).

## The naive approach

You cannot beat exponential here — there genuinely are 2ⁿ subsets, so any correct answer must produce 2ⁿ outputs. The naive framing isn't slower, it's *clumsier*: building subsets by index arithmetic, or by repeatedly copying and extending lists, produces code that doesn't generalise to any of the harder problems in this family.

The value of backtracking isn't speed on this problem. It's a **reusable shape** that extends to permutations, N-Queens, Sudoku, and word search without changing structure.

## The key insight

Every combinatorial problem is a **tree of decisions**, and the solution is a walk over that tree.

For subsets, each element poses one binary question: *take it, or skip it?* With `n` elements you get a binary tree of depth `n`, and its 2ⁿ leaves are exactly the 2ⁿ subsets. The recursion isn't a loop replacement — it *is* the tree.

The word "backtracking" names the discipline that makes it work:

```python
choose(x)        # mutate shared state
explore(...)     # recurse deeper
un_choose(x)     # restore it — THIS is the backtrack
```

One mutable path is shared across the entire traversal, and every branch must leave it exactly as it found it. Forgetting the undo is the defining bug of this pattern: results bleed between branches, and the failure looks like "some answers have extra elements" rather than a crash.

The other half is **pruning**. If a partial path already violates a constraint, abandon it immediately rather than completing it and testing at the leaf. In N-Queens, rejecting a bad placement at depth 2 discards an entire subtree of arrangements. Pruning is what makes exponential search practical on real inputs, even though it never improves the worst case.

## The optimal approach

```python
def solve(nums):
    n = len(nums)
    results = Array()
    chosen = Stack()

    def explore(i):
        if i == n:                      # a full decision path = one subset
            results.append(list(chosen))
            return
        explore(i + 1)                  # decision: skip nums[i]
        chosen.push(nums.get(i))        # decision: take it
        explore(i + 1)
        chosen.pop()                    # BACKTRACK — restore for the caller

    explore(0)
    return results
```

**Complexity:** O(2ⁿ) time — 2ⁿ leaves, each producing a subset copy. O(2ⁿ) space for the output; O(n) for the recursion depth and the path. The measured curve is genuinely exponential, which is why the scaling sizes here are 4–12 rather than the hundreds used elsewhere.

## Where else this pattern shows up

- **Permutations** — the choice is "which unused element comes next?", so a `used` set replaces the take/skip pair.
- **Combination Sum** — recurse *without* advancing the index to allow reuse; prune when the running total exceeds the target.
- **N-Queens** — the canonical pruning problem: track attacked columns and diagonals in sets so validity is O(1) instead of a board scan.
- **Word Search** — grid DFS with backtracking, mark-and-unmark on the board itself. Pairs beautifully with a [`trie`](../trie-patterns/PATTERN.md) for the multi-word version.
- **Palindrome Partitioning** — choose each cut point, recurse on the remainder.

## Trade-offs / when NOT to use this

Exponential is exponential. Backtracking is right when you must **enumerate** solutions, or when `n` is small enough that pruning tames the search.

If you only need a **count** or an **optimum** — not the solutions themselves — overlapping subproblems usually mean dynamic programming is the correct tool, converting exponential into polynomial. The signal to switch: distinct decision paths reaching the *same state*. Backtracking re-explores that state every time; DP solves it once. When the state is "which subset have I used" and `n ≤ ~20`, [`dp-bitmask`](../dp-bitmask/PATTERN.md) is the direct upgrade.

Watch recursion depth too — Python's default limit is 1000 frames, and a deep search will hit it.
