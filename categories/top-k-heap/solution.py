def solve(nums, k):
    # A min-heap capped at k. Its root is the weakest of the current top k,
    # so anything smaller can be rejected instantly and never stored.
    top = Heap()
    for i in range(len(nums)):
        value = nums.get(i)
        if len(top) < k:
            top.push(value)
        elif value > top.peek():
            top.pop()
            top.push(value)
            Counter.mark(f"{value} beats the weakest survivor — swap it in, heap stays size {k}")
    return top.peek()
