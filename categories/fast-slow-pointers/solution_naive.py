# Correct, but compares every pair instead of exploiting the cycle.
def solve(nums):
    n = len(nums)
    for i in range(n):
        a = nums.get(i)
        for j in range(i + 1, n):
            if a == nums.get(j):
                return a
    return -1
