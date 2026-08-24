# Pattern: Bit Manipulation

## Problem

**Single Number.** Every element appears twice except one. Find the loner — in linear time and **constant** space.

## The naive approach

Count occurrences with a hash map, then find the one with count 1.

**Complexity:** O(n) time but **O(n) space** — and the constant-space requirement is the entire point of the problem. The naive version in this folder goes further and rescans for each element, giving O(n²); its curve makes the contrast visible.

## The key insight

**XOR is self-inverse and order-independent**, and those two facts together are the whole solution.

- `x ^ x = 0` — a value XORed with itself vanishes.
- `x ^ 0 = x` — zero is the identity.
- XOR is commutative and associative — **order does not matter.**

So XOR the entire array together. Every duplicated pair annihilates to 0 regardless of where the two copies sat, and the survivor is XORed against a pile of zeros, leaving itself.

```
[4, 1, 2, 1, 2]  →  4^1^2^1^2  =  4^(1^1)^(2^2)  =  4^0^0  =  4
```

The regrouping in the middle is legal *only* because XOR is commutative and associative — that's why "order-independent" isn't a footnote, it's the mechanism.

The general lesson: XOR is the tool for **pairing and cancellation**. When a problem says "everything appears twice except…", XOR is almost certainly the intended route.

Bit tricks worth knowing beyond this one:

| Trick | Meaning |
|---|---|
| `x & (x - 1)` | clear the lowest set bit (Brian Kernighan's popcount loop) |
| `x & (-x)` | isolate the lowest set bit (used by Fenwick trees) |
| `x & (x - 1) == 0` | is `x` a power of two? |
| `x >> 1` / `x << 1` | divide / multiply by 2 |
| `a ^ b ^ b == a` | XOR as a reversible transform |

## The optimal approach

```python
def solve(nums):
    result = 0
    for i in range(len(nums)):
        result ^= nums.get(i)     # pairs cancel, the loner survives
    return result
```

**Complexity:** O(n) time, **O(1) space** — one integer, no matter how large the input.

## Where else this pattern shows up

- **Missing Number** — XOR all indices and all values; everything pairs except the absent one. (Compare [`cyclic-sort`](../cyclic-sort/PATTERN.md), which solves it differently.)
- **Single Number II** (one loner, rest appear three times) — XOR can't pair threes, so count bits mod 3 per position instead.
- **Single Number III** (two loners) — XOR everything to get `a^b`, take any set bit to split the array into two groups, then XOR each.
- **Counting Bits** — `dp[i] = dp[i >> 1] + (i & 1)`, DP over bits.
- **Sum of Two Integers** — addition via XOR (sum without carry) and AND-shift (the carry).
- **Bitmask DP** — a whole family built on integers-as-sets; see [`dp-bitmask`](../dp-bitmask/PATTERN.md).

## Trade-offs / when NOT to use this

Bit tricks are **narrow**. XOR solves cancellation problems beautifully and tells you nothing about ordering, magnitude, or anything else. The moment the problem says "appears three times" instead of twice, the trick evaporates and you're counting bits by position.

They're also **hard to read**. `x & (x - 1)` is opaque to anyone who hasn't seen it; in production code that deserves a comment naming the intent, not the mechanics.

And be careful with language semantics: Python integers are arbitrary-precision with no overflow, so bit tricks that rely on 32-bit wraparound (common in C/Java solutions) behave differently here. Negative numbers in particular use two's complement of unbounded width, which surprises people porting solutions across languages.
