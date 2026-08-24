def solve(s):
    n = len(s)
    if n == 0:
        return 0
    # best[i][j] flattened: best answer for the substring s[i..j].
    best = Array()
    for _ in range(n * n):
        best.append(0)
    for i in range(n):
        best.set(i * n + i, 1)           # every single character is a palindrome
    # Grow by interval LENGTH: a range's answer needs its shorter ranges first.
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            if s[i] == s[j]:
                inner = best.get((i + 1) * n + (j - 1)) if length > 2 else 0
                best.set(i * n + j, inner + 2)
            else:
                drop_left = best.get((i + 1) * n + j)
                drop_right = best.get(i * n + (j - 1))
                best.set(i * n + j, drop_left if drop_left > drop_right else drop_right)
        Counter.mark(f"all ranges of length {length} solved — longer ranges can now use them")
    return best.get(0 * n + (n - 1))
