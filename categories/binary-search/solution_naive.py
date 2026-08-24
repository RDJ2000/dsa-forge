# Correct, but scans linearly — ignoring that the input is sorted.
def solve(nums, target):
    for i in range(len(nums)):
        if nums.get(i) == target:
            return i
    return -1
