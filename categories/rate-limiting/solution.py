def solve(limit, window, timestamps):
    # Keep only the events still inside the window. Each event is pushed once
    # and popped at most once, so the inner while is amortised O(1).
    recent = Deque()
    allowed = Array()
    for i in range(len(timestamps)):
        now = timestamps.get(i)
        while not recent.empty() and recent.peek_front() <= now - window:
            recent.pop_front()
            Counter.mark(f"dropped an event older than {window} — it can never matter again")
        if len(recent) < limit:
            recent.push_back(now)
            allowed.append(True)
        else:
            allowed.append(False)
    return allowed
