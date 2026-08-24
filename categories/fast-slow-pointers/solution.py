def solve(nums):
    # Treat the array as a linked list: index i points to nums[i]. With n+1
    # values in 1..n, two indices share a target, so the list must cycle —
    # and the cycle's entrance is the duplicated value.
    slow = nums.get(0)
    fast = nums.get(nums.get(0))
    while slow != fast:                 # phase 1: meet somewhere in the cycle
        slow = nums.get(slow)
        fast = nums.get(nums.get(fast))
    Counter.mark(f"pointers met at {slow} — inside the cycle, not yet its entrance")

    finder = 0
    while finder != slow:               # phase 2: walk both at equal speed
        finder = nums.get(finder)
        slow = nums.get(slow)
    Counter.mark(f"cycle entrance is {finder} — that's the duplicate")
    return finder
