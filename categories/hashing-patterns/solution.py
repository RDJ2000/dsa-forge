def solve(nums, target):
    seen = HashMap()          # value -> index we saw it at
    for i in range(len(nums)):
        value = nums.get(i)
        need = target - value
        if seen.has(need):
            Counter.mark(f"{need} was already stored — one pass, no rescan")
            return [seen.get(need), i]
        seen.set(value, i)
    return [-1, -1]
