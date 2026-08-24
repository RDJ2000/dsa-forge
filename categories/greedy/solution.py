def solve(nums):
    # Track only the furthest index reachable so far. No need to know WHICH
    # jump got us there — reachability is all that matters.
    reach = 0
    for i in range(len(nums)):
        if i > reach:
            Counter.mark(f"index {i} is beyond reach {reach} — a wall, stop")
            return False
        jump = i + nums.get(i)
        if jump > reach:
            reach = jump
    return True
