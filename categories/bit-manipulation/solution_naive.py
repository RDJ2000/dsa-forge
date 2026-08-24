# Correct, but counts occurrences by rescanning for each element.
def solve(nums):
    n = len(nums)
    for i in range(n):
        value = nums.get(i)
        seen = 0
        for j in range(n):
            if nums.get(j) == value:
                seen += 1
        if seen == 1:
            return value
    return 0
