# The naive approach from PATTERN.md, kept runnable so its growth curve can
# be measured against the optimal one rather than just asserted.
#
# It is CORRECT — that's the point. A wrong solution teaches nothing about
# complexity. This restarts the scan from every index, so each of n starting
# points re-walks up to n characters: O(n^2), and the chart shows it.
def solve(s):
    best = 0
    for start in range(len(s)):
        seen = HashSet()
        length = 0
        for end in range(start, len(s)):
            ch = s[end]
            if seen.has(ch):
                break
            seen.add(ch)
            length += 1
        if length > best:
            best = length
    return best
