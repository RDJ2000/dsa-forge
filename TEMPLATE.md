# Pattern: {{pattern name}}

Copy this file to `categories/<major>/<minor>/PATTERN.md` and fill it in for the topic's canonical exemplar. See `categories/01-linear-structures/arrays-strings/PATTERN.md` for a filled-in example.

## Problem

{{Statement of the one exemplar problem for this pattern. Pick the problem that most cleanly isolates the pattern — not necessarily the most famous one.}}

## The naive approach

{{What most people reach for first, and *why* it's tempting — it's usually the direct translation of the problem statement into code.}}

**Complexity:** {{time/space}}

## The key insight

{{The one realization that unlocks the better approach. If you can't state this in 1–2 sentences, you don't understand the pattern yet — keep digging.}}

## The optimal approach

```
{{code, annotated inline with WHY each step exists, not what it does}}
```

**Complexity:** {{time/space}} — {{why, in terms of the insight above}}

## Where else this pattern shows up

- {{variant problem 1 — what changes, what stays the same}}
- {{variant problem 2}}
- {{variant problem 3}}

## Trade-offs / when NOT to use this

{{The pattern has a cost or a precondition — state it. E.g. "requires the input to be sorted" or "trades O(n) space for O(1) time".}}
