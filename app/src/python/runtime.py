import math
import sys
from collections import deque
import heapq


def to_trace_value(v):
    """Makes a value JSON-safe for the trace. Nested tracked structures
    become a {"__ref__": id} pointer instead of being inlined, so the
    live-diagram UI can render them as a link to another box rather than
    trying to recursively expand arbitrary nesting."""
    if isinstance(v, (Array, HashMap, HashSet, Stack, Deque, Heap)):
        return {"__ref__": v._id}
    if isinstance(v, (tuple, list)):
        return [to_trace_value(x) for x in v]
    return v


class Counter:
    ops = 0
    peak_space = 0
    _live = 0

    # Tracing powers the live-diagram animation: a chronological log of
    # operation events (which structure, which method, what values), one per
    # method call, independent of the weighted op count used for scoring.
    trace_enabled = False
    trace = []
    depth = 0
    _instance_counts = {}

    # harness.py compiles the solution under this filename so the stack walk
    # below can tell the user's frame apart from runtime.py's own.
    SOURCE_FILENAME = "<solution>"

    # Longest string local still worth showing in the variables panel; past
    # this it's data, not a variable you're tracking by eye.
    MAX_LOCAL_STR = 60

    @classmethod
    def _user_frame(cls):
        """The innermost frame belonging to the compiled solution.

        Walks up past runtime.py's own frames (Counter.tick -> HashMap.set
        -> solve). Only ever called while tracing, which runs on one small
        input — the scaling runs that dominate the op counts never pay for
        the stack walk.
        """
        frame = sys._getframe()
        while frame is not None:
            if frame.f_code.co_filename == cls.SOURCE_FILENAME:
                return frame
            frame = frame.f_back
        return None

    @classmethod
    def _snapshot(cls):
        """(line, scalar locals) for the user's frame at this instant.

        The locals are what make pointer patterns legible — `left`/`right`
        in a sliding window are the whole lesson, but they live in plain
        Python variables the instrumented structures never see. Only scalars
        are kept: the tracked structures already have their own panel, and
        anything else would be noise.
        """
        frame = cls._user_frame()
        if frame is None:
            return None, {}
        locals_ = {}
        for name, value in frame.f_locals.items():
            if name.startswith("_"):
                continue
            if isinstance(value, (bool, int, float)):
                locals_[name] = value
            elif isinstance(value, str) and len(value) <= cls.MAX_LOCAL_STR:
                locals_[name] = value
        return frame.f_lineno, locals_

    @classmethod
    def reset(cls):
        cls.ops = 0
        cls.peak_space = 0
        cls._live = 0
        cls.trace = []
        cls.depth = 0
        cls._instance_counts = {}

    @classmethod
    def register(cls, class_name):
        n = cls._instance_counts.get(class_name, 0) + 1
        cls._instance_counts[class_name] = n
        return f"{class_name}#{n}"

    @classmethod
    def tick(cls, k=1, struct=None, op=None, **extra):
        cls.ops += k
        if cls.trace_enabled and struct is not None:
            line, locals_ = cls._snapshot()
            event = {"struct": struct, "op": op, "line": line, "locals": locals_}
            for key, val in extra.items():
                event[key] = to_trace_value(val)
            cls.trace.append(event)

    @classmethod
    def log(cls, struct, op, **extra):
        """Records a trace event without counting it as a scored operation —
        for construction-time state (e.g. an Array's initial data) that the
        solution didn't cause but the live diagram still needs to show."""
        if cls.trace_enabled:
            line, locals_ = cls._snapshot()
            event = {"struct": struct, "op": op, "line": line, "locals": locals_}
            for key, val in extra.items():
                event[key] = to_trace_value(val)
            cls.trace.append(event)

    @classmethod
    def mark(cls, text):
        """A hand-authored explanation tied to this exact point in
        execution — shown in the live diagram as narration, not counted as
        an operation. Call this from a solution.py at the moments that
        matter (e.g. right where an invariant kicks in), so the exemplar's
        reasoning stays attached to the run, not just the PATTERN.md prose."""
        if cls.trace_enabled:
            line, locals_ = cls._snapshot()
            cls.trace.append(
                {"struct": None, "op": "note", "text": text, "line": line, "locals": locals_}
            )

    @classmethod
    def profile(cls, frame, event, arg):
        """sys.setprofile hook recording calls into and returns from the
        solution's own functions, so the UI can show a real call stack.

        Backtracking, tree DFS, and recursive DP are unreadable without
        depth — the data-structure ops alone don't tell you where you are in
        the recursion. Frames from runtime.py and the harness are ignored, so
        the stack only ever shows the user's own functions.
        """
        if not cls.trace_enabled or frame.f_code.co_filename != cls.SOURCE_FILENAME:
            return
        if event == "call":
            cls.depth += 1
            args = {}
            for name, value in frame.f_locals.items():
                if isinstance(value, (bool, int, float)):
                    args[name] = value
                elif isinstance(value, str) and len(value) <= cls.MAX_LOCAL_STR:
                    args[name] = value
            cls.trace.append({
                "struct": None,
                "op": "call",
                "func": frame.f_code.co_name,
                "depth": cls.depth,
                "line": frame.f_lineno,
                "args": args,
                # At the moment of the call, the arguments *are* the locals —
                # without this the variables panel is blank on the very first
                # step, which reads as broken rather than as "nothing yet".
                "locals": dict(args),
            })
        elif event == "return":
            final_locals = {}
            for name, value in frame.f_locals.items():
                if name.startswith("_"):
                    continue
                if isinstance(value, (bool, int, float)):
                    final_locals[name] = value
                elif isinstance(value, str) and len(value) <= cls.MAX_LOCAL_STR:
                    final_locals[name] = value
            cls.trace.append({
                "struct": None,
                "op": "return",
                "func": frame.f_code.co_name,
                "depth": cls.depth,
                "line": frame.f_lineno,
                "value": to_trace_value(arg) if isinstance(arg, (bool, int, float, str)) else None,
                "locals": final_locals,
            })
            cls.depth = max(0, cls.depth - 1)

    @classmethod
    def alloc(cls, k=1):
        cls._live += k
        if cls._live > cls.peak_space:
            cls.peak_space = cls._live

    @classmethod
    def free(cls, k=1):
        cls._live -= k


class Array:
    def __init__(self, data=None, counted=True):
        """`counted=False` marks this as *input*, not space the algorithm
        allocated. The harness wraps every list argument in an Array, and
        charging those to peak_space would make space complexity read O(n)
        for every array problem — including the ones whose entire lesson is
        that they need only O(1) *extra* space. Anything the solution builds
        itself still counts."""
        self._id = Counter.register("Array")
        self._d = list(data or [])
        if counted:
            Counter.alloc(len(self._d))
        if self._d:
            Counter.log(self._id, "init", value=self._d)

    def get(self, i):
        v = self._d[i]
        Counter.tick(struct=self._id, op="get", index=i, value=v)
        return v

    def set(self, i, v):
        Counter.tick(struct=self._id, op="set", index=i, value=v)
        self._d[i] = v

    def append(self, v):
        Counter.tick(struct=self._id, op="append", value=v)
        Counter.alloc()
        self._d.append(v)

    def __len__(self):
        return len(self._d)

    def to_list(self):
        return list(self._d)


class HashMap:
    def __init__(self):
        self._id = Counter.register("HashMap")
        self._d = {}

    def get(self, k, default=None):
        v = self._d.get(k, default)
        Counter.tick(struct=self._id, op="get", key=k, value=v, hit=k in self._d)
        return v

    def set(self, k, v):
        Counter.tick(struct=self._id, op="set", key=k, value=v)
        if k not in self._d:
            Counter.alloc()
        self._d[k] = v

    def has(self, k):
        result = k in self._d
        Counter.tick(struct=self._id, op="has", key=k, hit=result)
        return result

    def remove(self, k):
        Counter.tick(struct=self._id, op="remove", key=k)
        if k in self._d:
            Counter.free()
            del self._d[k]

    def __len__(self):
        return len(self._d)


class HashSet:
    def __init__(self):
        self._id = Counter.register("HashSet")
        self._s = set()

    def add(self, v):
        Counter.tick(struct=self._id, op="add", value=v)
        if v not in self._s:
            Counter.alloc()
        self._s.add(v)

    def has(self, v):
        result = v in self._s
        Counter.tick(struct=self._id, op="has", value=v, hit=result)
        return result

    def remove(self, v):
        Counter.tick(struct=self._id, op="remove", value=v)
        if v in self._s:
            Counter.free()
            self._s.discard(v)

    def __len__(self):
        return len(self._s)


class Stack:
    def __init__(self):
        self._id = Counter.register("Stack")
        self._d = []

    def push(self, v):
        Counter.tick(struct=self._id, op="push", value=v)
        Counter.alloc()
        self._d.append(v)

    def pop(self):
        v = self._d.pop()
        Counter.tick(struct=self._id, op="pop", value=v)
        Counter.free()
        return v

    def peek(self):
        v = self._d[-1]
        Counter.tick(struct=self._id, op="peek", value=v)
        return v

    def empty(self):
        return len(self._d) == 0

    def __len__(self):
        return len(self._d)


class Deque:
    def __init__(self):
        self._id = Counter.register("Deque")
        self._d = deque()

    def push_back(self, v):
        Counter.tick(struct=self._id, op="push_back", value=v)
        Counter.alloc()
        self._d.append(v)

    def push_front(self, v):
        Counter.tick(struct=self._id, op="push_front", value=v)
        Counter.alloc()
        self._d.appendleft(v)

    def pop_back(self):
        v = self._d.pop()
        Counter.tick(struct=self._id, op="pop_back", value=v)
        Counter.free()
        return v

    def pop_front(self):
        v = self._d.popleft()
        Counter.tick(struct=self._id, op="pop_front", value=v)
        Counter.free()
        return v

    def peek_back(self):
        v = self._d[-1]
        Counter.tick(struct=self._id, op="peek_back", value=v)
        return v

    def peek_front(self):
        v = self._d[0]
        Counter.tick(struct=self._id, op="peek_front", value=v)
        return v

    def empty(self):
        return len(self._d) == 0

    def __len__(self):
        return len(self._d)


class Heap:
    def __init__(self):
        self._id = Counter.register("Heap")
        self._h = []

    def _log_cost(self):
        n = max(1, len(self._h))
        return max(1, math.ceil(math.log2(n + 1)))

    def push(self, v):
        cost = self._log_cost()
        Counter.tick(cost, struct=self._id, op="push", value=v)
        Counter.alloc()
        heapq.heappush(self._h, v)

    def pop(self):
        cost = self._log_cost()
        v = heapq.heappop(self._h)
        Counter.tick(cost, struct=self._id, op="pop", value=v)
        Counter.free()
        return v

    def peek(self):
        v = self._h[0]
        Counter.tick(struct=self._id, op="peek", value=v)
        return v

    def empty(self):
        return len(self._h) == 0

    def __len__(self):
        return len(self._h)
