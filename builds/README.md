# Builds

From-scratch implementations of the real data structures behind the systems-flavored DSA phase (weeks 20–22). This is the track that carries most of the "interesting" weight in this whole system — instead of solving problems *about* these structures, build the real thing.

Planned:

- **B+Tree** (weeks 20–22) — feeds directly into BurrowDB's storage layer.
- **LRU / LFU cache** (weeks 20–22) — a real fixed-capacity cache with O(1) get/put, not just the interview version.
- **LSM Tree + WAL** (weeks 20–22) — feeds BurrowDB.
- **Consistent hashing ring** (weeks 20–22) — the kind used for sharding/load distribution.
- **Rate limiter** (weeks 20–22) — token bucket or sliding-window-counter, tie back to the Sliding Window pattern (`categories/sliding-window/`).

One subfolder per build, in whatever language fits the target (Rust for anything feeding BurrowDB/Astrum, otherwise whatever's fastest to iterate in). Each build gets its own README: what it does, what invariant it's supposed to hold, and how it was tested against that invariant — not just "it compiles."
