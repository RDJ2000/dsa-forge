# Pattern: Merge Intervals

## Problem

**Merge Intervals.** Given a collection of intervals `[start, end]`, merge all that overlap and return the non-overlapping result.

## The naive approach

Compare every interval against every other, merge any overlapping pair, and repeat until a full pass changes nothing.

**Complexity:** O(n²) per pass and possibly several passes — merging two intervals can create a new one that now overlaps a third. It's fiddly to get right precisely because the answer keeps shifting under you.

## The key insight

**Sort by start time, and overlap becomes a local property.**

Once intervals are ordered by start, any interval that could overlap the one you're currently building must be the *very next one*. Nothing further ahead can reach back: its start is ≥ the next one's start, so if the next one doesn't overlap, none after it will either.

That collapses a global pairwise problem into a single left-to-right pass holding one piece of state — the interval currently being extended.

The overlap test is also simpler than it first looks. Having sorted by start, you know `next.start >= current.start`, so the only question left is whether `next.start <= current.end`. You never need to compare starts.

```
current:  ├──────────┤
next:          ├───────────┤     next.start <= current.end  → merge, end = max(ends)
next:                  ├────┤    next.start >  current.end  → emit current, start fresh
```

Note `end = max(current.end, next.end)` — not simply `next.end`. A short interval can sit entirely inside a long one, and blindly taking its end would *shrink* the merged range.

## The optimal approach

```python
def solve(intervals):
    n = len(intervals)
    if n == 0:
        return []
    ordered = sorted(intervals.to_list(), key=lambda pair: pair[0])
    merged = Array()
    current = list(ordered[0])
    for idx in range(1, n):
        nxt = ordered[idx]
        if nxt[0] <= current[1]:          # overlaps — absorb it
            if nxt[1] > current[1]:       # max(), not assignment: nxt may nest inside
                current[1] = nxt[1]
        else:                             # gap — current is final
            merged.append(list(current))
            current = list(nxt)
    merged.append(list(current))          # the last one never hits a gap
    return merged
```

**Complexity:** O(n log n) dominated by the sort; the merge pass itself is O(n). O(n) space for the output. The measured curve here shows the linear pass — Python's `sorted` isn't instrumented, so what you're watching is the merge, not the sort.

## Where else this pattern shows up

- **Insert Interval** — the list is already sorted, so you skip straight to the pass: O(n).
- **Non-overlapping Intervals** (minimum removals) — sort by **end** instead and take greedily; see [`greedy`](../greedy/PATTERN.md).
- **Meeting Rooms II** — how many rooms are needed? A min-heap of end times, or a sweep line over start/end events.
- **Interval List Intersections** — two sorted lists walked with two pointers.
- **Employee Free Time** — merge everyone's busy intervals, then read off the gaps.

## Trade-offs / when NOT to use this

**Sort by start to merge; sort by end to schedule.** Getting this backwards is the classic error — "maximum non-overlapping intervals" is a greedy problem that needs end-sorted order, and start-sorting it gives confidently wrong answers.

Be explicit about whether touching intervals count as overlapping: `[1,4]` and `[4,5]` merge under `<=` but not under `<`. Both are defensible; the problem statement decides, and this is worth checking out loud in an interview.

If intervals stream in and must be queried live, re-sorting each time is wasteful — an interval tree or an ordered map gives O(log n) insertion with queryable overlap.
