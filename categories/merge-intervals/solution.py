def solve(intervals):
    n = len(intervals)
    if n == 0:
        return []
    # Sorting by start is what makes a single pass sufficient: any interval
    # that could overlap the one we're building must come next.
    ordered = sorted(intervals.to_list(), key=lambda pair: pair[0])
    merged = Array()
    current = list(ordered[0])
    for idx in range(1, n):
        nxt = ordered[idx]
        if nxt[0] <= current[1]:
            Counter.mark(f"{nxt} starts before {current} ends — absorb it")
            if nxt[1] > current[1]:
                current[1] = nxt[1]
        else:
            merged.append(list(current))
            current = list(nxt)
    merged.append(list(current))
    return merged
