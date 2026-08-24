import json
import sys
from runtime import Array, HashMap, HashSet, Stack, Deque, Heap, Counter

RUNTIME_NAMES = {
    "Array": Array,
    "HashMap": HashMap,
    "HashSet": HashSet,
    "Stack": Stack,
    "Deque": Deque,
    "Heap": Heap,
    "Counter": Counter,
}


def wrap_arg(v):
    # counted=False: the input isn't space the algorithm chose to use, so
    # measured space reflects *extra* space — the standard definition.
    if isinstance(v, list):
        return Array(v, counted=False)
    return v


def deserialize(args):
    return [wrap_arg(a) for a in args]


def normalize(v):
    if isinstance(v, Array):
        return [normalize(x) for x in v.to_list()]
    if isinstance(v, (list, tuple)):
        return [normalize(x) for x in v]
    return v


def run_tests(solve, tests):
    for t in tests:
        Counter.reset()
        args = deserialize(t["args"])
        try:
            got = solve(*args)
        except Exception as e:
            return {
                "passed": False,
                "failing": t,
                "got": None,
                "error": f"{type(e).__name__}: {e}",
            }
        got_n = normalize(got)
        expect_n = normalize(t["expect"])
        if got_n != expect_n:
            return {"passed": False, "failing": t, "got": got_n, "error": None}
    return {"passed": True}


MAX_TRACE_EVENTS = 500


def run_trace(solve, tests):
    """Replays the first test case with tracing on, for the live-diagram
    animation. Uses the smallest, most illustrative input rather than the
    scaling sizes, so every operation (and every Counter.mark note) is
    visible without an overwhelming step count.

    sys.setprofile is installed only for this run: it records calls into and
    returns from the solution's own functions (for the call-stack panel) and
    would be pure overhead on the scaling runs, which never trace.
    """
    t = tests[0]
    Counter.reset()
    Counter.trace_enabled = True
    args = deserialize(t["args"])
    sys.setprofile(Counter.profile)
    try:
        solve(*args)
    except Exception:
        return []
    finally:
        sys.setprofile(None)
        Counter.trace_enabled = False
    return Counter.trace[:MAX_TRACE_EVENTS]


def run_scaling(solve, generator_src, sizes):
    points = []
    for n in sizes:
        scope = {"n": n}
        exec(generator_src, scope, scope)
        args = deserialize(scope["args"])
        Counter.reset()
        solve(*args)
        points.append({
            "n": n,
            "ops": Counter.ops,
            "space": Counter.peak_space,
        })
    return points


def load_solve(source):
    """Compiles a solution under a known filename (not the default
    "<string>") so Counter._user_frame can pick it out of the stack — that's
    what makes line highlighting and locals capture possible."""
    scope = dict(RUNTIME_NAMES)
    exec(compile(source, Counter.SOURCE_FILENAME, "exec"), scope, scope)
    return scope.get("solve")


def execute(source, tests_json, scaling_json, naive_source=None):
    tests = json.loads(tests_json)
    scaling = json.loads(scaling_json)

    solve = load_solve(source)
    if solve is None:
        return json.dumps({
            "tests": {"passed": False, "failing": None, "got": None,
                       "error": "No solve() function defined."},
            "points": [],
        })

    test_result = run_tests(solve, tests)
    if not test_result["passed"]:
        return json.dumps({"tests": test_result, "points": []})

    points = run_scaling(solve, scaling["generator"], scaling["sizes"])
    trace = run_trace(solve, tests)

    result = {"tests": test_result, "points": points, "trace": trace}

    # Optional second run of a deliberately slower-but-correct solution, so
    # the two growth curves can be shown diverging. A naive version that
    # fails its tests is an authoring bug, not a lesson — report it rather
    # than silently plotting nonsense.
    if naive_source:
        naive_solve = load_solve(naive_source)
        if naive_solve is not None:
            naive_tests = run_tests(naive_solve, tests)
            if naive_tests["passed"]:
                result["naive"] = {
                    "points": run_scaling(naive_solve, scaling["generator"], scaling["sizes"]),
                }
            else:
                result["naive"] = {"error": naive_tests.get("error") or "naive solution failed its tests"}

    return json.dumps(result)
