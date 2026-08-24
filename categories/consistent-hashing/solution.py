def solve(nodes, replicas, keys):
    # Build the ring: each node appears `replicas` times at pseudo-random
    # points, so removing one node scatters its load across many others
    # instead of dumping it all on a single neighbour.
    ring = []
    for i in range(len(nodes)):
        node = nodes.get(i)
        for r in range(replicas):
            # Deterministic stand-in for a real hash - reproducible across runs.
            point = (i * 7919 + r * 104729) % 1000
            ring.append((point, node))
    ring.sort()

    positions = Array()
    owners = Array()
    for p, node in ring:
        positions.append(p)
        owners.append(node)

    Counter.mark(f"ring has {len(ring)} virtual points for {len(nodes)} nodes")

    result = Array()
    for k in range(len(keys)):
        target = (keys.get(k) * 2654435761) % 1000
        # First point clockwise from the key owns it — binary search the ring.
        lo, hi = 0, len(positions) - 1
        answer = 0                                  # wrap around by default
        while lo <= hi:
            mid = (lo + hi) // 2
            if positions.get(mid) >= target:
                answer = mid
                hi = mid - 1
            else:
                lo = mid + 1
        result.append(owners.get(answer))
    return result
