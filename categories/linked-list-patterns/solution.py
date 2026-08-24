def solve(a, b):
    merged = Array()
    i = 0
    j = 0
    # Each step commits the smaller head — neither list is ever re-examined.
    while i < len(a) and j < len(b):
        if a.get(i) <= b.get(j):
            merged.append(a.get(i))
            i += 1
        else:
            merged.append(b.get(j))
            j += 1
    Counter.mark("one list is exhausted — the rest of the other is already sorted, append wholesale")
    while i < len(a):
        merged.append(a.get(i))
        i += 1
    while j < len(b):
        merged.append(b.get(j))
        j += 1
    return merged
