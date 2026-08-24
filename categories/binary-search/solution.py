def solve(nums, target):
    low = 0
    high = len(nums) - 1
    while low <= high:
        mid = (low + high) // 2        # no overflow concern in Python
        value = nums.get(mid)
        if value == target:
            return mid
        if value < target:
            Counter.mark(f"{value} < {target} — the whole left half is out, {high - mid} candidates left")
            low = mid + 1
        else:
            Counter.mark(f"{value} > {target} — the whole right half is out, {mid - low} candidates left")
            high = mid - 1
    return -1
