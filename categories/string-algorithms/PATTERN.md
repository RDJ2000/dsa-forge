# Pattern: String Algorithms (KMP)

## Problem

**Find the index of the first occurrence** of `pattern` in `text`, or `-1`.

## The naive approach

For every start position, compare characters until mismatch or full match.

**Complexity:** O(n·m) worst case. On `text = "aaaaaaaab"`, `pattern = "aaab"`, every start matches three characters before failing on the fourth — and then the text pointer **rewinds** and does it all again one position later.

That rewind is the waste. When `"aaa"` matched and then failed, you already know the next three characters of the text. Restarting throws that away.

> This folder ships no naive comparison chart: the naive version uses only plain string indexing, which the instrumented runtime doesn't count, so its measured curve would be a meaningless flat line. Better no chart than a false one.

## The key insight

**The text pointer never moves backwards.** When a mismatch happens, slide the *pattern* forward by as much as is provably safe — and the pattern itself tells you how much.

The precomputed **failure table** (`lps`, "longest proper prefix that is also a suffix") answers: *after matching `k` characters and then failing, how many of those `k` are still usable?*

Take `pattern = "ababc"` and suppose the first four characters (`abab`) matched, then `c` failed. Naively you'd restart one position later. But `abab` ends with `ab`, which is also how the pattern *starts* — so those two characters are already matched. Resume comparing from index 2 of the pattern, without re-reading any text.

```
lps for "ababc":
  a  b  a  b  c
  0  0  1  2  0
        ↑     ↑
        "a" is both prefix and suffix of "aba"
              no prefix/suffix overlap once 'c' joins
```

The table is built by matching the pattern **against itself** — the same fall-back logic, applied one string earlier.

Because the text pointer only advances, the scan is O(n). Building the table is O(m). Total **O(n + m)** — linear, with no rewinding ever.

## The optimal approach

```python
def solve(text, pattern):
    m = len(pattern)
    if m == 0:
        return 0

    lps = Array()                        # failure table
    for _ in range(m):
        lps.append(0)
    length, i = 0, 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps.set(i, length)
            i += 1
        elif length != 0:
            length = lps.get(length - 1) # fall back within the pattern
        else:
            lps.set(i, 0)
            i += 1

    ti = pi = 0
    while ti < len(text):
        if text[ti] == pattern[pi]:
            ti += 1                      # ti NEVER decreases
            pi += 1
            if pi == m:
                return ti - m
        elif pi != 0:
            pi = lps.get(pi - 1)         # reuse the matched prefix
        else:
            ti += 1
    return -1
```

**Complexity:** O(n + m) time, O(m) space for the table.

## Other tools in this category

- **Rabin-Karp** — a rolling hash gives O(n+m) average; ideal for *multi*-pattern search, but needs a verification step against hash collisions.
- **Z-algorithm** — for each position, the longest substring starting there that is also a prefix. Often simpler to reason about than KMP, same power.
- **Manacher's** — all palindromic substrings in O(n), by exploiting mirror symmetry.
- **Suffix array / automaton** — heavy machinery for repeated substring queries over one fixed text. Advanced, and rarely needed outside competitive programming.

## Where else this pattern shows up

- **Repeated Substring Pattern** — `s` is a repetition iff `n % (n - lps[n-1]) == 0`. A one-line consequence of the table.
- **Shortest Palindrome** — run KMP on `s + "#" + reverse(s)`.
- **Longest Happy Prefix** — literally the last entry of the failure table.
- **Multi-pattern search** — Aho-Corasick is KMP generalised onto a [`trie`](../trie-patterns/PATTERN.md).

## Trade-offs / when NOT to use this

KMP is **hard to write correctly under pressure** and easy to get subtly wrong. In practice the language's built-in `find`/`indexOf` is already well optimised, and for typical inputs the naive scan is fine — its worst case needs a highly repetitive text to trigger.

Reach for KMP when the worst case genuinely bites (long repetitive strings), when you need streaming search without buffering the whole text, or when the *failure table itself* is what the problem wants — which, as the examples above show, is more often than the matching.

For searching many patterns at once, build an Aho-Corasick automaton instead of running KMP once per pattern.
