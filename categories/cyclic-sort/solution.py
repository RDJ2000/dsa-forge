def solve(nums):
    n = len(nums)
    i = 0
    while i < n:
        value = nums.get(i)
        # Every value in 0..n-1 belongs at its own index. Swap it home;
        # anything out of range (here: n) has no home and is left alone.
        if value < n and value != i:
            other = nums.get(value)
            nums.set(value, value)
            nums.set(i, other)
            Counter.mark(f"sent {value} home to index {value}")
        else:
            i += 1
    for i in range(n):
        if nums.get(i) != i:
            Counter.mark(f"index {i} never received its value — {i} is missing")
            return i
    return n
