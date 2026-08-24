def solve(nums):
    # XOR is its own inverse (x ^ x == 0) and order-independent, so every
    # duplicated pair annihilates and only the loner survives. No memory.
    result = 0
    for i in range(len(nums)):
        result ^= nums.get(i)
    Counter.mark(f"all pairs cancelled — {result} is what's left")
    return result
