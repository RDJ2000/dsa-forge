# Correct, but re-derives every subproblem from scratch — exponential.
def solve(nums):
    n = len(nums)

    def best(i):
        if i >= n:
            return 0
        rob = nums.get(i) + best(i + 2)
        skip = best(i + 1)
        return rob if rob > skip else skip

    return best(0)
