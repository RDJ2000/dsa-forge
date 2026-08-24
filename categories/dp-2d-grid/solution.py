def solve(rows, cols):
    # Only the row above is ever needed, so one row rolls forward in place.
    row = Array()
    for _ in range(cols):
        row.append(1)                    # top row: exactly one path along it
    for r in range(1, rows):
        for c in range(1, cols):
            # paths here = paths from above + paths from the left
            row.set(c, row.get(c) + row.get(c - 1))
        Counter.mark(f"row {r} complete — the row above is no longer needed")
    return row.get(cols - 1) if cols else 0
