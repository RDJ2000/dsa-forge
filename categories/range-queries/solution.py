def solve(nums, queries):
    # Fenwick tree: index i covers a block whose length is the lowest set bit
    # of i. That layout lets both update and prefix-sum touch only O(log n)
    # cells, by walking the set bits of the index.
    n = len(nums)
    tree = Array()
    for _ in range(n + 1):
        tree.append(0)

    def add(i, delta):
        i += 1
        while i <= n:
            tree.set(i, tree.get(i) + delta)
            i += i & (-i)              # jump to the next block that covers i

    def prefix(i):
        # sum of nums[0..i]
        total = 0
        i += 1
        while i > 0:
            total += tree.get(i)
            i -= i & (-i)              # strip the lowest set bit
        return total

    for i in range(n):
        add(i, nums.get(i))
    Counter.mark("tree built - every update and query now costs O(log n)")

    out = Array()
    for q in range(len(queries)):
        lo, hi = queries.get(q)
        out.append(prefix(hi) - (prefix(lo - 1) if lo > 0 else 0))
    return out
