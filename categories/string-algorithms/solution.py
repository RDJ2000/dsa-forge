def solve(text, pattern):
    m = len(pattern)
    if m == 0:
        return 0
    # Failure table: lps[i] = length of the longest proper prefix of
    # pattern[0..i] that is also a suffix. This is what lets the search
    # never move backwards in `text`.
    lps = Array()
    for _ in range(m):
        lps.append(0)
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps.set(i, length)
            i += 1
        elif length != 0:
            length = lps.get(length - 1)   # fall back within the pattern
        else:
            lps.set(i, 0)
            i += 1
    Counter.mark("failure table built — the search will never rewind `text`")

    ti = 0
    pi = 0
    while ti < len(text):
        if text[ti] == pattern[pi]:
            ti += 1
            pi += 1
            if pi == m:
                return ti - m
        elif pi != 0:
            pi = lps.get(pi - 1)           # reuse the matched prefix
        else:
            ti += 1
    return -1
