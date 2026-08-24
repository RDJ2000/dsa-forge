# Pattern: Concurrency Primitives

## Problem

**Bounded buffer (producer–consumer).** Producers add items, consumers remove them, and the buffer holds at most `capacity`. A producer facing a full buffer must wait; a consumer facing an empty one must wait.

> The runnable version drives an **explicit interleaving** (`"P"`/`"C"` schedule) rather than real threads. That's deliberate: a real race is non-deterministic and can't be replayed step by step, which is exactly what the live execution view needs. Watch where it logs `block-full` / `block-empty` — those are the points a real implementation would `wait()`.

## The naive approach

Share a list between threads and guard nothing. It appears to work, then corrupts under load.

Even `count += 1` is not atomic — it's read, add, write. Two threads interleaving those steps both read the same value and one increment vanishes. The failure is **rare, load-dependent, and unreproducible**, which is what makes concurrency bugs expensive: your tests pass.

## The key insight

**Identify the invariant, then make every state change that could break it atomic.**

Here the invariant is `0 ≤ len(buffer) ≤ capacity`, plus "no item is consumed twice or lost." Any operation touching `buffer` must be indivisible with respect to that invariant.

Two distinct needs, and conflating them is the classic error:

- **Mutual exclusion (a lock/mutex)** — only one thread inside the critical section. Protects the invariant.
- **Condition signalling (a condition variable)** — a thread waits *until a predicate becomes true*. A lock alone can't express "wait until not full"; spinning on the lock burns CPU and, worse, holds it.

The pairing works because `wait()` **atomically releases the lock and sleeps**, then reacquires it on wake. Without that atomicity you'd have a lost-wakeup race: check the predicate, and before you sleep another thread signals — you sleep forever.

Always wait in a **`while` loop, never an `if`**:

```python
with not_full:
    while len(buffer) == capacity:     # while, NOT if
        not_full.wait()
    buffer.append(item)
    not_empty.notify()
```

Two reasons. *Spurious wakeups* are permitted by most implementations. And with several waiters, another thread may consume the condition between the signal and your wake — so the predicate must be re-checked, not assumed.

## The core primitives

| Primitive | Use |
|---|---|
| **Mutex / Lock** | One thread in the critical section |
| **Condition variable** | Wait for a predicate; `notify` / `notify_all` |
| **Semaphore** | Count a resource — a bounded buffer is two semaphores (`empty_slots`, `filled_slots`) |
| **Read-write lock** | Many readers or one writer; wins when reads dominate |
| **Atomic / CAS** | Lock-free updates to a single word |
| **Barrier** | All N threads wait until all arrive |

## Where else this pattern shows up

- **Thread pool** — a bounded work queue is exactly this problem, plus shutdown handling.
- **Design Bounded Blocking Queue / Print in Order / Fizz Buzz Multithreaded** — the standard interview set.
- **Dining Philosophers** — deadlock avoidance via lock ordering.
- **Channels (Go), actors (Erlang, and Rust's actor ecosystem)** — message passing instead of shared memory, which sidesteps most of this by construction.

## Trade-offs / when NOT to use this

**Deadlock** is the standing hazard: two threads each holding what the other needs. The reliable defence is a **global lock ordering** — always acquire in the same sequence — plus holding locks for as short a time as possible.

Locks also **serialise**. A coarse lock around a hot structure means your parallel program runs at one core's speed while burning the rest on contention. Finer-grained locks improve throughput and multiply deadlock risk.

Lock-free algorithms via CAS avoid blocking but are genuinely hard to get right — the ABA problem, memory ordering, and reclamation are all traps. Correct lock-free code is a specialist skill; reach for it only with measurements proving locks are the bottleneck.

**Prefer message passing where you can.** Shared mutable state is the source of the difficulty; channels and actors remove it rather than manage it.

**Build target:** this is one of the `builds/` items — and the one closest to your Rust interests. Implementing a bounded blocking queue with real threads, then again with channels, makes the trade concrete in a way no single-threaded simulation can.
