# Pattern: Hashing Patterns

## Problem

**Two Sum.** Given an array `nums` (in any order) and a `target`, return the indices of the two numbers adding up to `target`.

## The naive approach

For each `i`, scan every later `j` looking for a partner. Tempting because it's a direct translation of the question, and it needs no extra memory.

**Complexity:** O(n²) time, O(1) space. The waste is specific and worth naming: by the time you're at index `i`, you have *already looked at* every element before it — and then you throw that knowledge away and look again.

## The key insight

Reframe the search. Instead of asking *"which later element pairs with me?"* — which forces a forward scan — ask **"has my partner already gone past?"**

At index `i` holding value `v`, the partner you need is exactly `target - v`. That's not a search: it's one specific value. A hash map answers "have I seen this exact value, and where?" in O(1), so the question becomes a single lookup instead of a scan.

The general shape: **trade memory for the ability to answer a membership or count question instantly**, converting a nested scan into one pass.

## The optimal approach

```python
def solve(nums, target):
    seen = HashMap()          # value -> index we saw it at
    for i in range(len(nums)):
        value = nums.get(i)
        need = target - value
        if seen.has(need):    # has my partner already gone past?
            return [seen.get(need), i]
        seen.set(value, i)    # remember me for whoever needs me later
    return [-1, -1]
```

Checking *before* inserting is what stops an element pairing with itself when `target == 2 * value`.

**Complexity:** O(n) time — one pass, O(1) work per element. O(n) space for the map. That trade is the entire pattern.

## Where else this pattern shows up

- **Contains Duplicate / Valid Anagram** — the same "have I seen this?" question, with a set or a frequency count.
- **Group Anagrams** — group by a *derived key* (the sorted letters), rather than by the value itself.
- **Subarray Sum Equals K** — the strongest version: store running prefix sums, then "is there an earlier prefix equal to `current - k`?" turns an O(n²) subarray scan into O(n).
- **Longest Consecutive Sequence** — a set makes "does `x-1` exist?" O(1), giving O(n) without sorting.

## Trade-offs / when NOT to use this

You are spending O(n) memory. If the input is already sorted, **two pointers** solves the same problem in O(1) space — see [`two-pointers`](../two-pointers/PATTERN.md). If the values are a bounded permutation of `1..n`, **cyclic sort** does it in O(1) space too.

Hash lookups are O(1) *on average*, not worst case, and hashing a large key (a long string) is not free — it costs proportional to the key's length, which matters when keys are big.
