---
name: tag-python-concepts
description: Tag Python solution files with the programming concepts they use (loops, comprehensions, recursion, regex and more) by a fixed syntactic rubric.
---

# Tag Python solutions with concepts

The person gives you a folder of Python solution files, one problem per `.py` file, and wants each tagged with the
programming concepts it uses. Every concept is decided by the code's syntax alone, so a tag is a fact anyone can
check by reading the code; Python's `ast` module shows the syntax exactly. Tag a file with every concept whose rule
its code meets, and no other.

## The rubric

- **loop**: a `for` or `while` statement. A comprehension or generator expression is not a loop.
- **comprehension**: a list, set or dict comprehension, or a generator expression.
- **conditional**: an `if`/`elif` statement or a conditional expression `a if c else b`. An `if` clause inside a
  comprehension does not count.
- **recursion**: a function that calls itself by its plain name inside its own `def` (`self.name(...)` does not
  count).
- **dict_or_set**: a dict or set literal (`{}`, `{k: v}`, `{a, b}`), a dict or set comprehension, or a call to
  `dict`, `set`, `frozenset`, `Counter`, `defaultdict` or `OrderedDict`, by plain name or as an attribute (such as
  `collections.Counter`).
- **lambda**: a lambda expression.
- **regex**: the code imports the `re` module (`import re`, `import re as x`, or `from re import ...`).
- **class_def**: a `class` statement.
- **exception**: a `try` or `raise` statement.
- **import**: any `import` or `from ... import` statement, including one that imports `re`.

A file may meet none of the rules.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per `.py` file sorted by
file name, then `</answer>` on a line of its own. Each line is the file name, a colon and a space, then its concepts
in the rubric's order (loop, comprehension, conditional, recursion, dict_or_set, lambda, regex, class_def,
exception, import), separated by a comma and a space, or `none` when it meets no rule. For example:

```
<answer>
area.py: none
count_words.py: loop, dict_or_set, import
</answer>
```
