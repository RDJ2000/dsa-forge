# Pattern: Consistent Hashing

## Problem

**Distribute keys across `N` nodes**, such that adding or removing a node moves as few keys as possible.

## The naive approach

`node = hash(key) % N`.

Simple, perfectly balanced, and **catastrophic under change**. Go from 4 nodes to 5 and the modulus changes for *every* key — roughly `1 - 1/N` of all keys relocate. For a cache, that's a near-total miss storm the instant you scale out; for a sharded database, it's a full reshuffle.

The problem isn't the hash. It's that `N` appears in the mapping at all, so every key's answer depends on the total node count.

## The key insight

**Hash nodes and keys into the same circular space, and let each key belong to the first node clockwise from it.**

Map both into `[0, 2³²)` and treat it as a ring that wraps. A key's owner is the next node position at or after the key's position.

Now consider removing a node. Only the keys that landed between that node and its predecessor need a new home — they move to the *next* node clockwise. **Every other key is untouched**, because its owner's position never changed. Adding a node is the mirror image: it steals only the arc between itself and its predecessor.

Instead of `1 - 1/N` of keys moving, roughly **`1/N`** do. That's the entire point.

One problem remains: with only `N` random points on the ring, the arcs are wildly uneven — one node can own a huge span while another owns almost nothing, and removing a node dumps its *entire* load onto a single neighbour.

The fix is **virtual nodes**: hash each physical node to many points (typically 100–200). Load evens out by averaging over many small arcs, and when a node leaves, its many arcs are inherited by many *different* successors rather than one unlucky neighbour. This is what makes the technique usable in practice.

## The approach

```python
# Build: every node gets `replicas` points on the ring, kept sorted.
ring = sorted((hash_point(node, r), node)
              for node in nodes for r in range(replicas))

# Lookup: binary search for the first point >= the key's position,
# wrapping to index 0 if the key sits past the last point.
def owner(key):
    target = hash_point(key)
    idx = bisect_left(positions, target)
    return owners[idx % len(owners)]
```

**Complexity:** lookup **O(log(N · replicas))** via binary search on the sorted ring. Space O(N · replicas). Adding or removing a node touches O(replicas) ring entries and relocates ~`1/N` of keys.

The wraparound is the classic bug: a key hashing past the highest ring point belongs to the *first* node, not to "nothing found".

## Where else this pattern shows up

- **Amazon Dynamo / Cassandra / Riak** — partitioning, with each key replicated to the next few distinct physical nodes clockwise.
- **memcached / Redis Cluster clients** — avoiding a full cache flush on topology change.
- **CDN edge routing, sharded load balancers.**
- **Rendezvous (HRW) hashing** — the alternative: score every node with `hash(key, node)` and take the max. O(N) per lookup but no ring, no virtual nodes, and even better distribution. Simpler to implement correctly; worse asymptotics.
- **Jump consistent hash** — O(log N), no memory at all, but nodes can only be added or removed at the end.

## Trade-offs / when NOT to use this

If your node set is **fixed**, plain modulo is simpler, faster, and perfectly balanced — consistent hashing solves a problem you don't have.

Balance is **probabilistic**, not guaranteed. Even with virtual nodes, expect meaningful variance in load; systems that need strict balance add explicit rebalancing or bounded-load variants.

It also says nothing about **replication or consistency**. "Which node owns this key" is one question; keeping replicas in sync, handling failover, and surviving partitions are entirely separate problems that this does not address.

And heterogeneous hardware needs weighting — a node with twice the capacity should get twice the virtual nodes, which is easy to forget.

**Build target:** this is one of the `builds/` items. Implement the ring with virtual nodes and then *measure* key movement when adding a node — confirming the `1/N` claim empirically is far more convincing than reading it, and it directly informs the sharding layer of a storage system.
