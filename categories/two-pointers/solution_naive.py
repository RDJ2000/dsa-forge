# Correct, but ignores the sortedness entirely and checks every pair.
def solve(nums, target):
    n = len(nums)
    for i in range(n):
        a = nums.get(i)
        for j in range(i + 1, n):
            if a + nums.get(j) == target:
                return [i, j]
    return [-1, -1]
