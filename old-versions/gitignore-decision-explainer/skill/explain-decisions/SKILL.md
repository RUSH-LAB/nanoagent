---
name: explain-decisions
description: Evaluates candidate paths against a supported subset of ignore-file rules and reports the final winning rule. Use it when asked whether each path is ignored or included.
---

# Explain decisions

## Task
Determine whether each candidate path is ignored or included according to the supported subset of the repository-root ignore-file rules, and which final rule decided it.

## Input
- Candidate paths are repository-relative and appear in the message.
- The repository-root ignore-file contents are inline in the message; no external data source exists.
- Strip surrounding whitespace from every line before parsing.
- Ignore blank lines, lines beginning with `#`, and a line that is exactly `!` after stripping. They are not rules and receive no rule number.

## Supported patterns
Number supported patterns from 1 in top-to-bottom order. Supported pattern types:

- Exact pattern: no `*` and no trailing `/`; matches only the exact repository-relative candidate path.
- Wildcard pattern: contains one or more `*`; each `*` matches any sequence of characters, including `/`.
- Directory pattern: ends in `/`; matches the exact candidate path with the trailing slash removed, and any candidate path beginning with that directory followed by `/`.
- Negation pattern: begins with `!`; the remainder is matched as a normal pattern. If the remainder ends in `/`, it acts as a directory negation.

## Matching and final decision
- Process supported patterns from top to bottom.
- Every pattern that matches a candidate path is considered.
- The last matching supported pattern wins.
- A normal matching pattern means the path is ignored.
- A matching negation pattern means the path is included.
- If no supported pattern matches, the path is included; this also holds when the ignore-file contents are empty.

## Winning rule
- When a supported pattern wins, it is identified by its one-based rule number and by the exact pattern line after stripping, including any leading `!` for negation.
- When no supported pattern wins, there is no winning rule number and no winning pattern.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decisions": [
    {
      "path": "<one candidate path from the input list>",
      "status": "<one of ignored, included>",
      "winning_rule": <a whole number or null: one-based pattern-only rule number that determined the result, or null where no pattern matched>,
      "winning_pattern": <text or null: the pattern that determined the result, including '!' for a negation pattern, or null where no pattern matched>
    }
  ]
}
```

Its fields:

- `decisions` (list): Exactly one decision for each candidate path in the input list, in the same order as the input list
  - `path` (text): One candidate path from the input list
  - `status` (one of `ignored`, `included`): The decision for this path
  - `winning_rule` (whole number or null): One-based pattern-only rule number that determined the result, or null where no pattern matched
  - `winning_pattern` (text or null): The pattern that determined the result, including '!' for a negation pattern, or null where no pattern matched
