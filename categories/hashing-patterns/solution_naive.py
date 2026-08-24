# Correct, but re-scans the prefix for every element instead of remembering it.
def solve(nums, target):
    n = len(nums)
    for i in range(n):
        a = nums.get(i)
        for j in range(i + 1, n):
            if a + nums.get(j) == target:
                return [i, j]
    return [-1, -1]
