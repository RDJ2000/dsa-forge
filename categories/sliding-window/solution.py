def solve(s):
    last_seen = HashMap()
    left = 0
    best = 0
    for right in range(len(s)):
        ch = s[right]
        if last_seen.has(ch):
            prev = last_seen.get(ch)
            if prev >= left:
                Counter.mark(f"'{ch}' repeats inside the window — jump left past its last position, don't restart")
                left = prev + 1
        last_seen.set(ch, right)
        if right - left + 1 > best:
            best = right - left + 1
    Counter.mark("left only ever moved forward, across the whole run — that's the amortized O(n) argument")
    return best
