# Correct, but scans forward from every day instead of letting the stack
# remember which days are still unresolved.
def solve(temps):
    n = len(temps)
    answer = Array()
    for i in range(n):
        answer.append(0)
    for i in range(n):
        here = temps.get(i)
        for j in range(i + 1, n):
            if temps.get(j) > here:
                answer.set(i, j - i)
                break
    return answer
