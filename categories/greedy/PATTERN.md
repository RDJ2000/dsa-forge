# Pattern: Greedy

## Problem

**Jump Game.** Each element of `nums` is the maximum jump length from that index. Starting at index 0, can you reach the last index?

## The naive approach

Try every jump length from every position and recurse — O(2ⁿ). Or memoise it into O(n²) dynamic programming, asking "is index `i` reachable?" for each `i`.

Both work. Both compute far more than the question needs: they determine *how* you get somewhere, when all that was asked is *whether* you can.

## The key insight

Track a single number: **the furthest index reachable so far.**

You never need to know which jump got you there, or what route was taken. If index `i` is within reach, then every jump available *from* `i` is also available — so reach can only grow, and the best possible reach after seeing indices `0..i` is all the state that matters.

The whole algorithm becomes: walk forward; if you ever stand at an index beyond your reach, a wall has been hit and no route exists. Otherwise extend the reach.

That works because of an **exchange argument** — the thing that separates a valid greedy from a plausible-looking wrong one. Informally: if any solution reaches the end, then the always-take-the-furthest-reach solution also does, because its reach dominates every alternative at every step. You can always "exchange" another solution's choice for the greedy one without making things worse.

**This is the discipline the whole pattern rests on.** Greedy is the easiest technique to apply and the easiest to apply *wrongly*: a locally optimal choice is only safe if you can argue it never forecloses a better global outcome. Coin change with US denominations works greedily; with coins `[1, 3, 4]` and target `6`, greedy takes `4+1+1 = 3` coins while the optimum is `3+3 = 2`. Same shape, wrong answer, no warning.

If you can't state why the exchange holds, you probably need [`dp-1d`](../dp-1d/PATTERN.md).

## The optimal approach

```python
def solve(nums):
    reach = 0
    for i in range(len(nums)):
        if i > reach:            # standing past the furthest reachable point
            return False         # a wall — nothing beyond here is reachable
        jump = i + nums.get(i)
        if jump > reach:
            reach = jump         # greedily extend
    return True
```

**Complexity:** O(n) time, O(1) space — one integer of state, versus O(n) for the DP version and O(2ⁿ) for the brute force.

## Where else this pattern shows up

- **Jump Game II** (fewest jumps) — same reach tracking, plus a "current level ends here" boundary; it's really a BFS in disguise.
- **Best Time to Buy and Sell Stock** — track the minimum price seen; every later price is a candidate sale.
- **Non-overlapping Intervals / Meeting Rooms** — sort by **end time** and take greedily. Sorting by start here is the classic wrong answer; contrast with [`merge-intervals`](../merge-intervals/PATTERN.md), which *does* sort by start.
- **Gas Station** — if total gas ≥ total cost a solution exists, and the start is just past wherever the running tank dips lowest.
- **Task Scheduler / Huffman coding** — greedy driven by a heap.

## Trade-offs / when NOT to use this

Greedy is O(n) or O(n log n) and O(1) space when it works, which makes it very tempting. The cost is that **correctness is not obvious from the code** — a wrong greedy runs fast and returns confident nonsense, and small test cases often pass.

Reach for DP instead when a choice's consequences depend on future choices in a way you can't bound locally, or when you need the actual optimal *construction* rather than a yes/no or a value.

Practical guard: before committing to greedy, spend thirty seconds trying to construct a counterexample. If you can't, sketch the exchange argument. If neither happens quickly, write the DP — it's slower to run and much faster to trust.
