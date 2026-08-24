def solve(tree):
    # Level-order ("heap") layout: node i has children 2i+1 and 2i+2.
    # None marks an absent node. BFS with an explicit queue keeps depth O(w),
    # never O(n) recursion frames.
    n = len(tree)
    if n == 0 or tree.get(0) is None:
        return 0
    queue = Deque()
    queue.push_back(0)
    depth = 0
    while not queue.empty():
        level_size = len(queue)
        depth += 1
        Counter.mark(f"level {depth} holds {level_size} node(s) — the queue is exactly one level")
        for _ in range(level_size):
            node = queue.pop_front()
            for child in (2 * node + 1, 2 * node + 2):
                if child < n and tree.get(child) is not None:
                    queue.push_back(child)
    return depth
