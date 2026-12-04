---
name: infer-pattern
description: Infers one hidden classification rule from labelled samples and writes Python regex. Use when asked what matches.
---

# Infer pattern

## Task

Infer a hidden rule that accepts some strings and rejects others, and write a Python regular expression that implements that rule exactly.

## Input

You are given labelled examples: accepted strings and rejected strings. The rejected strings are near misses; each breaks one part of the rule. You are also given an identifier for the particular case. Read the examples in the message.

## Inferring the Rule

- Compare each rejected string with the accepted ones.
- Determine which specific requirement it violates: length, allowed characters, separators, optional endings, upper/lower case, and so on.
- The rule is an invented classification; do not assume it comes from an existing standard.
- Derive a single deterministic rule that fits all given examples and would naturally extend to unseen strings of the same kind.

## Writing the Regular Expression

- Write a Python regular expression using `re.fullmatch` semantics: the expression must match the whole string. Do not add `^` or `$`.
- The expression must describe the general rule, not enumerate the examples you were given.
- Use character classes, quantifiers, grouping, and alternation where appropriate.
- Keep it concise and precise.

## Constraints

- The expression must be valid Python regex.
- It must not be blank, padded, or over 120 characters.
- It must not use a quantifier directly on a group that itself contains another quantifier (for example, nested repetition like `(a+)+` or `(a*)?`).

## Checking Your Work

- Use a shell and Python to test your expression with `re.fullmatch` against all the examples you were given.
- Confirm every accepted string matches and every rejected string does not.
- If one fails, adjust the expression and test again.

## Submission

When finished, provide the identifier given in the task and the final regular expression alone, with no extra text.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of widget-code, shelf-tag, batch-ref, seat-label>",
  "pattern": "<a Python regular expression for the case's hidden rule, matched whole with re.fullmatch>"
}
```

Its fields:

- `case` (one of `widget-code`, `shelf-tag`, `batch-ref`, `seat-label`): The case the pattern is for, as the task gave it
- `pattern` (text): A Python regular expression for the case's hidden rule, matched whole with re.fullmatch
