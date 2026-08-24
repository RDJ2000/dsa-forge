def solve(grid, width):
    # Flat array + width == a 2D grid. Each land cell is a node; neighbours
    # are the four adjacent cells. Every BFS from an unvisited land cell
    # drains exactly one island.
    n = len(grid)
    height = n // width if width else 0
    visited = HashSet()
    islands = 0

    for start in range(n):
        if grid.get(start) != 1 or visited.has(start):
            continue
        islands += 1
        Counter.mark(f"cell {start} is unvisited land — island #{islands}, flood it")
        queue = Deque()
        queue.push_back(start)
        visited.add(start)
        while not queue.empty():
            cell = queue.pop_front()
            row = cell // width
            col = cell % width
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                r = row + dr
                c = col + dc
                if 0 <= r < height and 0 <= c < width:
                    nxt = r * width + c
                    if grid.get(nxt) == 1 and not visited.has(nxt):
                        visited.add(nxt)
                        queue.push_back(nxt)
    return islands
