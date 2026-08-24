# Pattern: Stack Patterns (Monotonic Stack)

## Problem

**Daily Temperatures.** Given daily temperatures, return an array where each entry says how many days you must wait for a warmer day. If no warmer day ever comes, the entry is `0`.

## The naive approach

For each day, walk forward until you find a warmer temperature.

**Complexity:** O(n²) worst case — on a steadily cooling run, every day scans the whole remainder. O(n) for the output. It's the obvious reading of the question, and it recomputes the same forward scans over and over.

## The key insight

Flip the direction of the question. Instead of each day searching *forward* for its answer, let each day **resolve the days behind it**.

Keep a stack of days that are still waiting. When today arrives, any waiting day cooler than today has just found its answer — pop it and record the distance. Then today joins the stack to wait for its own warmer day.

The stack ends up **monotonic**: temperatures decrease from bottom to top. That's forced, not designed — anything that would break the ordering gets popped before today is pushed.

The complexity argument is the one worth internalizing: there's a `while` loop nested inside a `for`, which looks O(n²). It isn't. **Each day is pushed exactly once and popped at most once**, so the total number of pops across the whole run is bounded by `n` — not by `n` per iteration. The inner loop can be long on one day only by being empty on many others.

## The optimal approach

```python
def solve(temps):
    n = len(temps)
    answer = Array()
    for _ in range(n):
        answer.append(0)          # days that never warm up keep 0
    pending = Stack()             # indices still waiting for a warmer day
    for day in range(n):
        today = temps.get(day)
        # today resolves every cooler day still waiting
        while not pending.empty() and temps.get(pending.peek()) < today:
            earlier = pending.pop()
            answer.set(earlier, day - earlier)
        pending.push(day)         # now today waits its turn
    return answer
```

**Complexity:** O(n) time by the amortized argument above — verify it yourself by running the naive version and comparing the growth curves. O(n) space for the stack, which in the worst case (temperatures never rise) holds every day.

## Where else this pattern shows up

- **Next Greater Element** — the same skeleton; Daily Temperatures just reports the *distance* rather than the value.
- **Largest Rectangle in Histogram** — a monotonic *increasing* stack; popping tells you a bar's full extent.
- **Trapping Rain Water** — pops identify the basins between walls.
- **Valid Parentheses** — the non-monotonic use: a stack for nesting, where a close must match the most recent open.
- **Evaluate Reverse Polish Notation** — operands wait on the stack until an operator consumes them.

## Trade-offs / when NOT to use this

A monotonic stack answers questions of the form *"for each element, find the nearest element on one side satisfying a comparison."* If the question isn't nearest-on-one-side — say you need the nearest on *either* side, or a k-th greater element — the invariant doesn't hold and the stack stops helping.

You also give up O(1) space: worst case the stack holds the entire input. And it's genuinely easy to get wrong. Whether the comparison is `<` or `<=` decides how ties behave, and popping in the wrong order silently produces answers that look plausible — which is exactly why measuring the growth curve rather than eyeballing the loop is the honest check here.
