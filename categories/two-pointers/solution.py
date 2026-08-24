def solve(nums, target):
    left = 0
    right = len(nums) - 1
    while left < right:
        total = nums.get(left) + nums.get(right)
        if total == target:
            Counter.mark(f"found: nums[{left}] + nums[{right}] = {target}")
            return [left, right]
        if total < target:
            Counter.mark(f"sum {total} too small — nums[{left}] can't work with anything, discard it")
            left += 1
        else:
            Counter.mark(f"sum {total} too big — nums[{right}] can't work with anything, discard it")
            right -= 1
    return [-1, -1]
