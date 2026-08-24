def solve(compatible, n):
    # compatible[p * n + t] == 1 means person p can do task t.
    # State = which subset of tasks is already assigned, packed into an int.
    # The number of assigned bits tells you which person we're placing, so
    # the person index needs no separate dimension.
    size = 1 << n
    ways = Array()
    ways.append(1)                        # empty set: one way to assign nobody
    for _ in range(size - 1):
        ways.append(0)

    for mask in range(size):
        count = ways.get(mask)
        if count == 0:
            continue
        person = bin(mask).count("1")     # people 0..person-1 already placed
        if person == n:
            continue
        for task in range(n):
            bit = 1 << task
            if mask & bit:
                continue                  # task already taken
            if compatible.get(person * n + task) == 1:
                nxt = mask | bit
                ways.set(nxt, ways.get(nxt) + count)
        Counter.mark(f"mask {bin(mask)} -> person {person} placed; state is the SET, not the order")
    return ways.get(size - 1)
