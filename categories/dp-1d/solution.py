def solve(nums):
    # Only the previous two answers ever matter, so the whole table collapses
    # to two rolling variables — O(1) space instead of O(n).
    take = 0      # best if we rob up to here INCLUDING this house
    skip = 0      # best if we rob up to here EXCLUDING this house
    for i in range(len(nums)):
        value = nums.get(i)
        new_take = skip + value          # robbing here forbids the previous
        new_skip = take if take > skip else skip
        take, skip = new_take, new_skip
    Counter.mark("answer = best of (robbed the last house, skipped it)")
    return take if take > skip else skip
