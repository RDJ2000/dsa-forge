# Compare-contrast: Sliding Window vs. Two Pointers (converging)

Both use two indices into an array/string. They are **not** the same pattern — mixing them up is the actual failure mode to guard against.

## Sliding Window — "Longest Substring Without Repeating Characters"

- Both pointers move **in the same direction**, `left` never passes `right`.
- The window represents a *contiguous range currently being validated*.
- Use when: you're searching for the best contiguous range satisfying some condition.

## Two Pointers (converging) — "Two Sum II — Sorted Input"

- Pointers start at **opposite ends** and move toward each other.
- There is no "window" being validated — each pointer position is a direct claim ("this pair is too small/too large"), driven by the sorted-input invariant.
- Use when: the input is sorted (or can cheaply be made so) and you're searching for a pair/combination, not a contiguous range.

## The tell

Ask: "does shrinking or growing one end of a *contiguous range* make it more or less valid?" — if yes, sliding window. Ask instead: "does moving one pointer inward let me rule out a whole set of combinations at once, because of sort order?" — if yes, converging two pointers. They can look superficially similar (both "two indices, one loop") but the invariant driving pointer movement is completely different, and picking the wrong mental model leads to a broken shrink/grow condition.
