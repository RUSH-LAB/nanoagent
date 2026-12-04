---
name: tag-concepts
description: Labels MBPP code snippets with syntactic programming concepts. Use when asked to annotate solutions with concept tags.
---

# Tag concepts

## Task

For each task id given in order, you receive a code snippet. Examine the snippet's code and label it with every programming concept whose syntactic rule it meets, and no other. If a snippet meets none of the rules, its concepts list is empty.

## Concepts and Rules

Apply each rule independently to the entire code (including all statements, expressions, and imports). Each concept may be listed at most once per snippet.

- **loop**: Presence of a `for` or `while` statement. Comprehensions do not count.
- **comprehension**: A list, set, or dict comprehension, or a generator expression.
- **conditional**: An `if`/`elif` statement or a conditional expression `a if c else b`. An `if` clause inside a comprehension does not count.
- **recursion**: A function that calls itself by its plain name inside its own `def`. Attribute calls like `self.name(...)` do not count.
- **dict_or_set**: A dict or set literal (`{}`, `{k: v}`, `{a, b}`), a dict or set comprehension, or a call to `dict`, `set`, `frozenset`, `Counter`, `defaultdict`, or `OrderedDict` (also when accessed as an attribute, e.g. `collections.Counter`).
- **lambda**: A lambda expression.
- **regex**: The code imports the `re` module (`import re`, `import re as x`, or `from re import ...`).
- **class_def**: A `class` statement.
- **exception**: A `try` or `raise` statement.
- **import**: Any `import` or `from ... import` statement.

## Labeling Rules

- Process the task ids in the exact order they are given.
- For each snippet, produce exactly one label containing the task id and the list of concepts that apply.
- Do not add concepts that are not clearly present according to the rules.
- The concepts list must not contain duplicates.

## Workflow

- Read the code snippet for each task id.
- Determine which of the ten concept rules match the code.
- Record the applicable concepts for each snippet, keeping them in the order listed above when multiple apply.

After all snippets are processed, assemble the complete set of labels.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "labels": [
    {
      "task_id": <a whole number: an MBPP test-split task id, 11 to 510>,
      "concepts": [
        "<one of loop, comprehension, conditional, recursion, dict_or_set, lambda, regex, class_def, exception, import>"
      ]
    }
  ]
}
```

Its fields:

- `labels` (list): One label per task id, in the order given
  - `task_id` (whole number): An MBPP test-split task id, 11 to 510
  - `concepts` (list): Every concept whose rule the code meets, each once

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
