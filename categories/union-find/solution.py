def solve(n, edges):
    parent = Array()
    rank = Array()
    for i in range(n):
        parent.append(i)      # each node starts as its own root
        rank.append(0)

    def find(x):
        # Path compression: every node touched is re-pointed straight at the
        # root, so the same walk is never paid for twice.
        root = x
        while parent.get(root) != root:
            root = parent.get(root)
        while parent.get(x) != root:
            nxt = parent.get(x)
            parent.set(x, root)
            x = nxt
        return root

    components = n
    for e in range(len(edges)):
        a, b = edges.get(e)
        ra = find(a)
        rb = find(b)
        if ra == rb:
            continue          # already connected — this edge closes a cycle
        # Union by rank: hang the shorter tree under the taller one.
        if rank.get(ra) < rank.get(rb):
            ra, rb = rb, ra
        parent.set(rb, ra)
        if rank.get(ra) == rank.get(rb):
            rank.set(ra, rank.get(ra) + 1)
        components -= 1
        Counter.mark(f"merged {a} and {b} — {components} component(s) left")
    return components
