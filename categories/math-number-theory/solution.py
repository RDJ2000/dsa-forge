def solve(limit):
    if limit < 3:
        return 0
    is_prime = Array()
    for _ in range(limit):
        is_prime.append(True)
    is_prime.set(0, False)
    is_prime.set(1, False)
    p = 2
    while p * p < limit:
        if is_prime.get(p):
            # Start at p*p: every smaller multiple already has a smaller
            # prime factor and was struck out by it.
            multiple = p * p
            while multiple < limit:
                is_prime.set(multiple, False)
                multiple += p
            Counter.mark(f"struck multiples of {p}, starting at {p * p}")
        p += 1
    total = 0
    for i in range(limit):
        if is_prime.get(i):
            total += 1
    return total
