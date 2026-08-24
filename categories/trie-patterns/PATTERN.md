# Pattern: Trie (Prefix Tree)

## Problem

**Count words with a given prefix.** Given a dictionary of words and a prefix, how many words start with it?

## The naive approach

Scan every word and compare its first `|p|` characters.

**Complexity:** O(n · |p|) **per query**. For a single query that's genuinely fine — and worth being honest about: this folder ships no naive comparison, because on one lookup a linear scan is competitive and a chart showing otherwise would be a lie. The trie earns its keep across **many** queries, and when the shape of the question is prefix-based.

## The key insight

Words that share a prefix should share **storage**.

A trie is a tree where each *edge* is a character and each *path from the root* spells a prefix. `apple`, `app`, and `apply` don't store `a-p-p` three times — they walk the same three nodes and only diverge after.

Two consequences follow, and the second is the one people miss:

1. **Lookup cost stops depending on dictionary size.** Finding a prefix is a walk of `|p|` edges. Whether the dictionary holds 100 words or 100 million, the walk is the same length. That's O(|p|), not O(n · |p|).

2. **Prefix answers can be precomputed during insertion.** Every node maintains a counter incremented as each word passes through. By the time insertion finishes, every node already knows how many words run through it — so the *query* is a pure walk with no counting at all.

Point 2 is the pattern: a trie isn't just compressed storage, it's a place to **hang aggregate information at prefix boundaries**.

## The optimal approach

```python
def solve(words, prefix):
    children = HashMap()      # node id -> HashMap(char -> child id)
    counts = HashMap()        # node id -> words passing through
    children.set(0, HashMap())
    counts.set(0, 0)
    next_id = 1

    for w in range(len(words)):
        node = 0
        for ch in words.get(w):
            edges = children.get(node)
            if not edges.has(ch):          # first word to take this branch
                edges.set(ch, next_id)
                children.set(next_id, HashMap())
                counts.set(next_id, 0)
                next_id += 1
            node = edges.get(ch)
            counts.set(node, counts.get(node) + 1)   # aggregate on the way down

    node = 0                               # query: just walk
    for ch in prefix:
        edges = children.get(node)
        if not edges.has(ch):
            return 0                       # prefix isn't in the trie at all
        node = edges.get(ch)
    return counts.get(node)
```

**Complexity:** build O(total characters); query **O(|p|)**, independent of the dictionary size. Space O(total characters) worst case, much less when prefixes overlap heavily.

## Where else this pattern shows up

- **Implement Trie (insert / search / startsWith)** — the canonical exercise; note `search` needs an `is_word` flag, since reaching a node doesn't mean a word ends there.
- **Word Search II** — a grid DFS that walks the trie in lockstep, pruning the instant the current path stops being any word's prefix. This is the killer application: one traversal tests thousands of words at once.
- **Autocomplete** — walk to the prefix node, then collect the subtree beneath it.
- **Longest Common Prefix** — descend while each node has exactly one child.
- **Maximum XOR of Two Numbers** — a *binary* trie over bits, greedily taking the opposite bit at each level.

## Trade-offs / when NOT to use this

Memory is the real cost. A node per character with a map of children carries substantial overhead — a plain hash set of words is far smaller and gives O(1) exact lookup. **Only reach for a trie when queries are genuinely prefix-shaped**; for "is this exact word present?", a set wins outright.

If the word set is fixed and you only need exact membership, a sorted array with binary search is more compact still. And a trie built once but queried once is wasted construction — the build cost is amortised across many queries or it isn't paid back.
