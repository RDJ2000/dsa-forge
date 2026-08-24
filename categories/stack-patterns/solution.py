def solve(temps):
    n = len(temps)
    answer = Array()
    for _ in range(n):
        answer.append(0)
    pending = Stack()             # indices still waiting for a warmer day
    for day in range(n):
        today = temps.get(day)
        while not pending.empty() and temps.get(pending.peek()) < today:
            earlier = pending.pop()
            answer.set(earlier, day - earlier)
            Counter.mark(f"day {earlier} finally resolved by day {day}")
        pending.push(day)
    return answer
