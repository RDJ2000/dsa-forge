# Pattern: Math & Number Theory

## Problem

**Count Primes.** How many prime numbers are strictly less than `n`?

## The naive approach

Test each number for primality by trial division up to its square root.

**Complexity:** O(n√n). It's correct and it treats every number as an isolated question — asking "is 91 prime?" from scratch, having already learned that 7 divides 14, 21, 28, 35…

## The key insight

**Stop asking whether numbers are prime. Start crossing out what can't be.**

The Sieve of Eratosthenes inverts the problem: assume everything is prime, then for each prime you find, strike out all its multiples. Whatever survives is prime, and you never test anything.

Two details carry the efficiency:

**Start striking at `p²`, not `2p`.** Every smaller multiple of `p` — `2p`, `3p`, up to `(p-1)p` — has a factor smaller than `p`, so it was already struck when that smaller prime was processed. Starting at `p²` avoids redoing that work entirely.

**Stop the outer loop at `√n`.** Any composite `c < n` has a factor ≤ `√c` ≤ `√n`, so it will have been struck by the time you pass `√n`. Continuing further finds nothing new.

Together these give **O(n log log n)** — the sum of `n/p` over primes `p < n`. That's so close to linear that the measured curve here classifies as O(n), which is honest at these input sizes.

The transferable idea is **batch computation over a range**: when you need a property for *every* value up to `n`, computing them together is often dramatically cheaper than computing each independently. The same shift underlies precomputing factorials for combinatorics, or smallest-prime-factor tables for fast factorisation.

## The optimal approach

```python
def solve(limit):
    if limit < 3:
        return 0
    is_prime = Array()
    for _ in range(limit):
        is_prime.append(True)
    is_prime.set(0, False)
    is_prime.set(1, False)

    p = 2
    while p * p < limit:                 # stop at √limit
        if is_prime.get(p):
            multiple = p * p             # smaller multiples already struck
            while multiple < limit:
                is_prime.set(multiple, False)
                multiple += p
        p += 1

    return sum(1 for i in range(limit) if is_prime.get(i))
```

**Complexity:** O(n log log n) time, O(n) space for the sieve.

## Other tools in this category

- **GCD by Euclid** — `gcd(a, b) = gcd(b, a % b)`. O(log min(a,b)); and `lcm(a,b) = a // gcd(a,b) * b` (divide before multiplying to avoid overflow in fixed-width languages).
- **Modular arithmetic** — `(a + b) % m`, `(a * b) % m` distribute, so take the modulus early and often. Division needs the *modular inverse*: when `m` is prime, `a⁻¹ ≡ a^(m-2) (mod m)` by Fermat's little theorem.
- **Fast exponentiation** — `a^b` in O(log b) by squaring and halving the exponent.
- **Combinatorics** — precompute factorials and inverse factorials mod `p`, then `C(n,k)` is O(1) per query.
- **Digit manipulation** — `n % 10` for the last digit, `n // 10` to drop it.

## Where else this pattern shows up

- **Ugly Number II / Super Ugly Number** — generate rather than test.
- **Happy Number** — cycle detection on a numeric transform; see [`fast-slow-pointers`](../fast-slow-pointers/PATTERN.md).
- **Fraction to Recurring Decimal** — a hash map spots the repeating remainder.
- **Excel Column Title** — base conversion with a 1-indexed twist.
- **Pow(x, n)** — fast exponentiation, watching for negative exponents.

## Trade-offs / when NOT to use this

The sieve needs **O(n) memory** and a known upper bound. To test one large number for primality you don't want a sieve at all — use trial division to √n, or Miller-Rabin for very large values.

Segmented sieves handle ranges too large for memory. And if you only need the primes up to a few thousand, the difference between approaches is irrelevant — reach for the sieve when the range is large *and* you need all of it.

The recurring trap in this category is **overflow** in fixed-width languages; Python's arbitrary-precision integers hide it, which makes solutions that work here fail when ported to C++ or Java.
