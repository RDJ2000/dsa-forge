def solve(nums):
    n = len(nums)
    results = Array()
    chosen = Stack()

    def explore(i):
        if i == n:
            results.append(list(chosen._d))   # a complete decision path
            return
        # Decision 1: skip nums[i]
        explore(i + 1)
        # Decision 2: take it — then undo, so the next branch starts clean
        chosen.push(nums.get(i))
        explore(i + 1)
        chosen.pop()

    explore(0)
    Counter.mark(f"every element was a take/skip choice — {len(results)} = 2^{n} leaves")
    return results
