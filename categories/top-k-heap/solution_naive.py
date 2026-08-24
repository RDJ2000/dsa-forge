# Correct, but heaps everything instead of capping at k, so the heap grows
# with n and every push costs log n rather than log k.
def solve(nums, k):
    everything = Heap()
    for i in range(len(nums)):
        everything.push(-nums.get(i))
    result = 0
    for _ in range(k):
        result = -everything.pop()
    return result
