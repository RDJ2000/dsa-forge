"""Run every pattern's solution.py against its problem.json, offline.

The app's runtime.py/harness.py are plain Python — nothing about them needs
Pyodide — so this executes the exact same code path the browser does:
correctness tests, the scaling runs, the trace, and the naive comparison.
That makes it possible to author a batch of patterns and know they work
before ever opening the app.

    python scripts/verify.py            # all patterns
    python scripts/verify.py two-pointers hashing-patterns
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app" / "src" / "python"))

import harness  # noqa: E402
from runtime import Counter  # noqa: E402

# Same model list the UI fits against (src/lib/classify.js). Kept in sync by
# hand; a mismatch would only affect this script's reported class, not the app.
import math

MODELS = [
    ("O(1)", lambda n: 1.0),
    ("O(log n)", lambda n: math.log2(n)),
    ("O(n)", lambda n: float(n)),
    ("O(n log n)", lambda n: n * math.log2(n)),
    ("O(n²)", lambda n: float(n * n)),
    ("O(n³)", lambda n: float(n ** 3)),
    ("O(2^n)", lambda n: float(2 ** n)),
]


def classify(points, key):
    ns = [p["n"] for p in points]
    ys = [p[key] for p in points]
    best, best_err = None, float("inf")
    for name, f in MODELS:
        fs = [f(n) for n in ns]
        num = sum(a * b for a, b in zip(fs, ys))
        den = sum(a * a for a in fs)
        c = 0.0 if den == 0 else num / den
        err = sum(abs(c * a - y) / max(y, 1) for a, y in zip(fs, ys)) / len(fs)
        if err < best_err:
            best, best_err = name, err
    return best


def verify(slug):
    folder = ROOT / "categories" / slug
    sol = folder / "solution.py"
    prob = folder / "problem.json"
    if not sol.exists() or not prob.exists():
        return slug, "SKIP", "no solution.py / problem.json"

    spec = json.loads(prob.read_text(encoding="utf-8"))
    naive_path = folder / "solution_naive.py"
    naive_src = naive_path.read_text(encoding="utf-8") if naive_path.exists() else None

    Counter.reset()
    try:
        raw = harness.execute(
            sol.read_text(encoding="utf-8"),
            json.dumps(spec["tests"]),
            json.dumps(spec["scaling"]),
            naive_src,
        )
    except Exception as exc:  # noqa: BLE001 - surface anything the harness raises
        return slug, "ERROR", f"{type(exc).__name__}: {exc}"

    result = json.loads(raw)
    tests = result.get("tests", {})
    if not tests.get("passed"):
        detail = tests.get("error") or (
            f"expected {tests.get('failing', {}).get('expect')!r}, got {tests.get('got')!r}"
        )
        return slug, "FAIL", detail

    points = result.get("points", [])
    if not points:
        return slug, "FAIL", "no scaling points produced"

    got_time = classify(points, "ops")
    got_space = classify(points, "space")
    want = spec.get("expected", {})
    notes = [f"{got_time} time, {got_space} space", f"{len(result.get('trace', []))} trace steps"]

    problems = []
    if want.get("time") and want["time"] != got_time:
        problems.append(f"time: expected {want['time']}, measured {got_time}")
    if want.get("space") and want["space"] != got_space:
        problems.append(f"space: expected {want['space']}, measured {got_space}")

    naive = result.get("naive")
    if naive:
        if naive.get("error"):
            problems.append(f"naive: {naive['error']}")
        else:
            notes.append(f"naive {classify(naive['points'], 'ops')}")

    # A visualize block naming locals that never appear is a silent no-op in
    # the UI, so check it against what the trace actually captured.
    vis = spec.get("visualize")
    if vis:
        seen = set()
        has_array = False
        for event in result.get("trace", []):
            seen.update((event.get("locals") or {}).keys())
            if str(event.get("struct") or "").startswith("Array#"):
                has_array = True
        # The sequence resolves from a string local *or* from the input
        # Array's live cells, so either source satisfies it.
        missing = [name for name in vis.get("pointers", []) if name not in seen]
        if vis.get("sequence") and vis["sequence"] not in seen and not has_array:
            missing.append(vis["sequence"])
        if missing:
            problems.append(f"visualize names never seen: {', '.join(missing)}")

    if problems:
        return slug, "MISMATCH", "; ".join(problems) + f"  [{'; '.join(notes)}]"
    return slug, "OK", "; ".join(notes)


def main():
    slugs = sys.argv[1:]
    if not slugs:
        catalog = json.loads((ROOT / "categories" / "catalog.json").read_text(encoding="utf-8"))
        slugs = [p["slug"] for p in catalog["patterns"]]

    rows = [verify(s) for s in slugs]
    width = max(len(s) for s, _, _ in rows) + 2
    counts = {}
    for slug, status, detail in rows:
        counts[status] = counts.get(status, 0) + 1
        print(f"{status:<9}{slug:<{width}}{detail}")

    print("\n" + "  ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    return 1 if counts.get("FAIL") or counts.get("ERROR") or counts.get("MISMATCH") else 0


if __name__ == "__main__":
    raise SystemExit(main())
