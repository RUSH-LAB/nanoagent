---
name: canonicalize-snippet
description: Rename a Python file's own variables and functions to var_0, var_1, ... and func_0, func_1, ..., so copied code can be compared, and save the result beside it.
---

# Canonicalize a Python file

Renaming every variable and function to a neutral name in a fixed order makes two pieces of code that differ only in their names come out identical. Do it with Python's `ast` module (the Python you are given has it; nothing else is needed): parse the file, rename names on the tree, and print the tree back with `ast.unparse`.

## Which names are renamed

A name is the file's own if the file binds it somewhere: assigns to it (also `+=` and annotated assignments, also in a class body), deletes it, loops over it in a `for` or a comprehension, binds it with `with ... as`, `except ... as`, `:=` or a `match` pattern, takes it as a parameter of a `def` or a `lambda` (`self`, `*args` and `**kwargs` included), or defines it with `def` or `async def`.

Every own name is renamed, at every place it appears as a plain name, also where it is only read and in `global` and `nonlocal` statements, with these exceptions:

- Class names, and names that an import brings in (the alias after `as`, else the imported name, or the first part of a dotted module), are never renamed.
- Dunder names, two underscores, letters, digits or underscores, and two underscores, like `__init__` or `__name__`, are never renamed.

Names the file never binds keep their names: built-ins like `print` or `len` stay as they are, but a built-in name the file assigns to (say `max = 0`) is its own variable and is renamed.

Only plain names change. An attribute after a dot (`self.items`, `shop.add(...)`) and a keyword name in a call (`price=1.0`) keep their text even when the same word is an own name elsewhere, so a method's `def` is renamed while calls to it through a dot are not. Strings and f-string text stay as they are, apart from the plain names inside f-string braces.

## Variables and functions

- An own name that is defined with `def` or `async def` anywhere in the file, a method inside a class included, is a function at every place it appears. It becomes `func_` and a number.
- Every other own name is a variable. It becomes `var_` and a number.
- One original name gets one new name across the whole file: a `total` in one function and a `total` in another both become the same `var_` name.

## Numbering

Functions and variables are numbered separately, each from 0, in the order in which each name first appears anywhere in the file, reading top to bottom and, within a line, left to right. Every appearance counts, also one where the name is only read: a function called in the file before its `def` is numbered by that call. A name in a `def`, an `except ... as`, a `global` or a `nonlocal` counts where that keyword starts, and names at the same spot go in A to Z order.

If the file is not valid Python, or it already uses a name like `var_3` or `func_0` for something that is not renamed, stop and say so instead of saving anything.

## The result

For each Python file you are given, save the renamed code as a new file beside it, named after it with `_canonical` before `.py` (`homework.py` becomes `homework_canonical.py`), holding exactly the text `ast.unparse` prints for the renamed tree, with no further edits (it drops comments and normalizes spacing and quotes; that is expected). Leave the original files unchanged.
