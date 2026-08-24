# Pattern: Rate Limiting

## Problem

**Sliding-window rate limiter.** Allow at most `limit` events in any window of `window` time units. Given a stream of timestamps, decide allow/deny for each.

## The naive approach

Keep every timestamp ever seen; on each request, scan them all and count how many fall inside the window.

**Complexity:** O(n) per request, O(n²) overall, and memory grows forever. Both problems come from the same mistake: **keeping data that can never affect an answer again.**

## The key insight

**Once a timestamp falls out of the window, it is irrelevant forever** — time only moves forward, so it can never re-enter.

That makes a **deque** exactly right. Timestamps arrive in increasing order, so the deque stays sorted for free:

- **Evict from the front** — drop everything older than `now - window`.
- **Count** — the deque's size *is* the number of events in the window, so the check is O(1).
- **Append to the back** — if allowed.

The complexity argument is the familiar amortised one: there's a `while` loop inside the per-request path, which looks like it could be O(n) each time. It can't be — **each timestamp is pushed once and popped at most once**, so total eviction work across the entire stream is bounded by `n`. Amortised O(1) per request. (Same shape as [`sliding-window`](../sliding-window/PATTERN.md) and [`stack-patterns`](../stack-patterns/PATTERN.md) — the pattern recurs.)

Memory is bounded by `limit`, not by `n`: you never store more than `limit` live timestamps, because once that many are in the window everything else is denied and not recorded.

## The optimal approach

```python
def solve(limit, window, timestamps):
    recent = Deque()                       # timestamps still inside the window
    allowed = Array()
    for i in range(len(timestamps)):
        now = timestamps.get(i)
        # evict everything that has aged out
        while not recent.empty() and recent.peek_front() <= now - window:
            recent.pop_front()
        if len(recent) < limit:
            recent.push_back(now)
            allowed.append(True)
        else:
            allowed.append(False)          # denied — deliberately NOT recorded
    return allowed
```

**Complexity:** amortised O(1) per request. O(limit) space for the deque (the O(n) measured here is the output array, not the limiter's state).

## The family of algorithms

| Algorithm | State | Behaviour |
|---|---|---|
| **Fixed window** | one counter + window id | Cheapest. Flawed: allows `2 × limit` across a boundary — `limit` at the end of one window, `limit` at the start of the next. |
| **Sliding log** | every timestamp | Exact, but O(n) memory. This is the naive version. |
| **Sliding window counter** | deque of timestamps | The implementation above — exact, bounded memory. |
| **Token bucket** | `tokens`, `last_refill` | Tokens accrue at a fixed rate up to a cap; each request spends one. **Allows bursts** up to the bucket size, which is often what you actually want. |
| **Leaky bucket** | queue | Smooths output to a constant rate; no bursts at all. |

**Token bucket is the most used in practice** because it's O(1) in both time and memory — just two numbers, with tokens computed lazily from elapsed time rather than refilled on a timer — and because burst tolerance matches real traffic better than strict smoothing.

## Where else this pattern shows up

- **Logger Rate Limiter / Design Hit Counter** — the same deque-of-timestamps structure.
- **Sliding Window Maximum** — a monotonic deque; different invariant, same evict-from-the-front skeleton.
- **API gateways, login throttling, DDoS mitigation, database connection pools.**

## Trade-offs / when NOT to use this

Rate limiting is where **distributed systems** intrude on the algorithm. A single-node deque is trivially correct; across ten nodes each holding its own state you enforce `10 × limit`. Fixing that needs shared state (Redis with atomic increments) and buys you a network round-trip on the hot path, plus a decision about what happens when that store is unreachable — fail open (allow, risking overload) or fail closed (deny, risking an outage).

Clock skew matters too: with timestamps from different machines, "now" isn't universally agreed, and events can appear out of order — which quietly breaks the deque's sortedness assumption.

**Build target:** this is one of the `builds/` items. Implement token bucket alongside this sliding window and compare their burst behaviour on the same trace — that contrast is the real lesson, and it's not visible from either implementation alone.
