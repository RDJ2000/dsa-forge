def solve(words, prefix):
    # Node id -> HashMap of char -> child id, plus a per-node word count.
    children = HashMap()
    counts = HashMap()
    children.set(0, HashMap())
    counts.set(0, 0)
    next_id = 1

    for w in range(len(words)):
        word = words.get(w)
        node = 0
        for ch in word:
            edges = children.get(node)
            if not edges.has(ch):
                edges.set(ch, next_id)
                children.set(next_id, HashMap())
                counts.set(next_id, 0)
                next_id += 1
            node = edges.get(ch)
            counts.set(node, counts.get(node) + 1)

    Counter.mark("every prefix was counted while inserting — the query is now a pure walk")
    node = 0
    for ch in prefix:
        edges = children.get(node)
        if not edges.has(ch):
            return 0
        node = edges.get(ch)
    return counts.get(node)
