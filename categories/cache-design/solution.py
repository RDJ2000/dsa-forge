def solve(capacity, ops):
    # Recency order lives in a Deque (front = most recent); the HashMap gives
    # O(1) lookup. A real LRU uses a doubly-linked list so eviction is O(1);
    # this keeps the same contract with the structures available here.
    store = HashMap()
    order = Deque()
    hits = Array()

    def touch(key):
        # Move `key` to the front by rebuilding around it.
        staging = Deque()
        while not order.empty():
            k = order.pop_front()
            if k != key:
                staging.push_back(k)
        order.push_front(key)
        while not staging.empty():
            order.push_back(staging.pop_front())

    for i in range(len(ops)):
        op = ops.get(i)
        if op[0] == "put":
            key, value = op[1], op[2]
            if store.has(key):
                store.set(key, value)
                touch(key)
            else:
                if len(store) >= capacity:
                    evicted = order.pop_back()      # least recently used
                    store.remove(evicted)
                    Counter.mark(f"at capacity — evicted {evicted}, the coldest key")
                store.set(key, value)
                order.push_front(key)
        else:
            key = op[1]
            if store.has(key):
                hits.append(store.get(key))
                touch(key)
            else:
                hits.append(-1)
    return hits
