def solve(n, edges):
    # A DAG gives a safe evaluation order for free: process nodes in
    # topological order and every predecessor is already final.
    indegree = Array()
    for _ in range(n):
        indegree.append(0)
    adj = HashMap()
    for e in range(len(edges)):
        a, b = edges.get(e)
        if not adj.has(a):
            adj.set(a, Array())
        adj.get(a).append(b)
        indegree.set(b, indegree.get(b) + 1)

    queue = Deque()
    for i in range(n):
        if indegree.get(i) == 0:
            queue.push_back(i)

    longest = Array()
    for _ in range(n):
        longest.append(0)

    best = 0
    while not queue.empty():
        node = queue.pop_front()
        here = longest.get(node)
        if here > best:
            best = here
        if adj.has(node):
            outs = adj.get(node)
            for k in range(len(outs)):
                nxt = outs.get(k)
                if here + 1 > longest.get(nxt):
                    longest.set(nxt, here + 1)
                indegree.set(nxt, indegree.get(nxt) - 1)
                if indegree.get(nxt) == 0:
                    queue.push_back(nxt)
        Counter.mark(f"node {node} finalised at {here} — all its predecessors were done first")
    return best
