# Pattern: DP — Knapsack Family

## Problem

**Partition Equal Subset Sum**, reduced to its core: given `nums` and a `target`, is some subset's sum exactly `target`?

## The naive approach

Enumerate all 2ⁿ subsets and sum each.

**Complexity:** O(2ⁿ). Again the tell is repetition: many different subsets reach the same running total, and each one re-explores the remaining items independently. The number of distinct *states* — (items considered, total reached) — is only `n × target`.

## The key insight

**The state is (which items you've considered, what capacity remains).** Everything in this family is a variation on that pair.

For subset-sum the "value" is just reachability, so the table is boolean: `reachable[t]` means "some subset of the items seen so far sums to `t`." Start with `reachable[0] = True` — the empty subset always sums to zero — and fold items in one at a time.

The famous detail is the **loop direction**, and it is the entire difference between two different problems:

```python
for total in range(target, value - 1, -1):    # DESCENDING → 0/1 knapsack
```

Iterating **downwards** means that when you read `reachable[total - value]`, that cell has not yet been touched during *this* item's pass — so it reflects the state *before* this item existed. The item is used at most once.

Iterate **upwards** and `reachable[total - value]` may already include this same item, so it can feed into itself repeatedly — which is precisely **unbounded knapsack** (unlimited copies). Same three lines of code; one character of difference; two different problems.

That's the thing to internalise here. Not the recurrence — the direction.

## The optimal approach

```python
def solve(nums, target):
    reachable = Array()
    reachable.append(True)                 # sum 0: the empty subset
    for _ in range(target):
        reachable.append(False)

    for i in range(len(nums)):
        value = nums.get(i)
        # DESCENDING: each item contributes at most once
        for total in range(target, value - 1, -1):
            if reachable.get(total - value):
                reachable.set(total, True)
    return reachable.get(target)
```

**Complexity:** O(n · target) time, O(target) space after collapsing the 2D table to one row.

## Where else this pattern shows up

- **0/1 Knapsack** — the general form; store the best *value* per capacity instead of a boolean.
- **Coin Change** (fewest coins) — unbounded, so iterate **ascending**; store a minimum count rather than reachability.
- **Coin Change II** (count combinations) — unbounded, but the loop *nesting* matters: items outer, totals inner counts combinations; swapping them counts permutations. Another one-line distinction with a different answer.
- **Target Sum** — assigning ± signs reduces to subset-sum by algebra.
- **Last Stone Weight II** — disguised as a simulation; it's really "split into two subsets with minimal difference."

## Trade-offs / when NOT to use this

The complexity is **pseudo-polynomial**: O(n · target) is polynomial in the target's *value*, not in its number of bits. A target of 10⁹ makes the table impossible even with a handful of items. Knapsack is NP-hard, and this algorithm is only practical because the capacity is usually small.

It also requires **integer** capacities — the table is indexed by them. Fractional weights break the formulation entirely (though the *fractional* knapsack variant is solvable greedily, which is a nice contrast with [`greedy`](../greedy/PATTERN.md)).

If items can be taken fractionally, greedy by value-density is optimal and this whole apparatus is unnecessary. It's the indivisibility that forces DP.
