def solve(tree):
    # Level-order layout: node i has children 2i+1, 2i+2. None = absent.
    # Each node returns a PAIR: (best if robbed, best if skipped). Returning
    # one number loses the information the parent needs to decide.
    n = len(tree)
    rob_at = HashMap()
    skip_at = HashMap()

    # Post-order by walking indices backwards: a child always has a higher
    # index than its parent, so children are solved first. No recursion.
    for node in range(n - 1, -1, -1):
        if tree.get(node) is None:
            continue
        value = tree.get(node)
        left, right = 2 * node + 1, 2 * node + 2
        lr = rob_at.get(left, 0) or 0
        ls = skip_at.get(left, 0) or 0
        rr = rob_at.get(right, 0) or 0
        rs = skip_at.get(right, 0) or 0
        # Rob here => both children must be skipped.
        rob_at.set(node, value + ls + rs)
        # Skip here => each child independently takes its own better option.
        skip_at.set(node, (lr if lr > ls else ls) + (rr if rr > rs else rs))
        Counter.mark(f"node {node}: rob={value + ls + rs}, skip={(lr if lr > ls else ls) + (rr if rr > rs else rs)}")

    if n == 0 or tree.get(0) is None:
        return 0
    r, s = rob_at.get(0, 0), skip_at.get(0, 0)
    return r if r > s else s
