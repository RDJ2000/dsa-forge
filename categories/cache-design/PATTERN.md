# Pattern: Cache Design (LRU / LFU)

## Problem

**LRU Cache.** Fixed capacity. `get(key)` and `put(key, value)` must both be **O(1)**, and when full, the *least recently used* entry is evicted.

## The naive approach

A hash map plus an array of keys ordered by recency. Lookup is O(1), but "move this key to the front" requires shifting elements — **O(n)** per access. Since every `get` is also a recency update, the cache degrades exactly when it's used most.

> The runnable version here deliberately takes that O(n) route, because a `Deque` can't splice from the middle. Watch the trace: `touch()` rebuilds the recency order every access. The real design below removes that.

## The key insight

**Two structures, each covering the other's weakness.**

- A **hash map** gives O(1) lookup by key but knows nothing about order.
- A **doubly-linked list** gives O(1) insertion and removal *at a known node* but can't find anything.

Combine them: the map stores `key → node pointer`, and the list holds recency order (head = most recent, tail = least). Now:

- `get(key)` — map finds the node in O(1); unlink it and re-insert at the head in O(1).
- `put` when full — the tail *is* the least recently used, so evict in O(1).

The crucial detail is why the list must be **doubly** linked. To unlink a node you need its predecessor. In a singly-linked list finding that predecessor is an O(n) walk — which reintroduces the exact problem you were solving. The `prev` pointer is the entire reason the design works.

The transferable idea: **when one structure can't give you every operation in the required bound, use two and keep them in sync.** The cost is the discipline of updating both on every mutation; forget one and they silently diverge.

*(In Python, `OrderedDict` already is this pairing, with `move_to_end` and `popitem(last=False). In an interview you're usually expected to build it.)*

## The design

```
map: key -> node          list:  head ⇄ [k3] ⇄ [k1] ⇄ [k2] ⇄ tail
                                  most recent        least recent

get(k):   node = map[k]; unlink(node); push_front(node); return node.value
put(k,v): if k in map:  update value, move to front
          else:         if full: evict tail (and delete from map)
                        create node, push_front, map[k] = node
```

Use **sentinel head and tail nodes**. They remove every empty/single-element special case from `unlink` and `push_front` — the two functions where off-by-one bugs live.

**Complexity:** O(1) for both operations. O(capacity) space.

## LFU: the harder sibling

LFU evicts the *least frequently* used. O(1) needs three pieces: `key → (value, freq)`, `freq → doubly-linked list of keys at that frequency`, and a running `min_freq`. On access, move the key from its frequency list to the next one up; if its old list empties and it held `min_freq`, increment `min_freq`. Eviction takes the tail of the `min_freq` list.

Notice the shape is the same — several structures kept in lockstep so that every required operation lands on something O(1).

## Where else this pattern shows up

- **LRU Cache / LFU Cache** — the canonical interview pair.
- **Insert Delete GetRandom O(1)** — hash map plus array, with swap-to-end deletion. Same "two structures" trick.
- **Max Stack / Min Stack** — an auxiliary stack carries the running extreme.
- **Real systems** — CPU caches, database buffer pools, CDN edge caches, `functools.lru_cache`. Redis approximates LRU by sampling rather than tracking exactly, because exact recency metadata costs memory at scale.

## Trade-offs / when NOT to use this

LRU assumes **recency predicts reuse**. That fails badly on a scan: reading a large table once evicts everything useful while caching data you'll never touch again. Real systems mitigate this with segmented LRU (ARC, 2Q) or by admitting scan-resistant policies.

LFU has the opposite failure — it protects historically hot keys long after they've gone cold, so it needs aging or windowing.

Every policy also costs memory *per entry* for its bookkeeping (two pointers per node here), which is a real consideration when caching millions of small values.

**Build target:** this is one of the `builds/` items. Implementing a real LRU with sentinel nodes — and then an LFU — is worth doing from scratch; it's the shortest path from interview exercise to the storage-layer thinking you're actually after.
