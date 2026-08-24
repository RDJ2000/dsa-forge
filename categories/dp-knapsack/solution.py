def solve(nums, target):
    reachable = Array()
    reachable.append(True)               # sum 0 is always reachable
    for _ in range(target):
        reachable.append(False)
    for i in range(len(nums)):
        value = nums.get(i)
        # Descending: each item may be used at most once. Ascending would let
        # this item's own contribution feed back into itself (unbounded).
        for total in range(target, value - 1, -1):
            if reachable.get(total - value):
                reachable.set(total, True)
        Counter.mark(f"item {value} folded in — iterate DOWN to keep it 0/1")
    return reachable.get(target)
