---
name: canonicalize-snippet
description: Rename a Python file's own variables and functions, scope by scope, to var_0, var_1, ... and func_0, func_1, ..., so copied code can be compared, and save the result beside it.
---

# Canonicalize a Python file

Renaming every variable and function to a neutral name in a fixed order makes two pieces of code that differ only in their names line up. Use Python's `ast` module (the Python you are given has it; nothing else is needed) to find the names, their scopes and where they are written, then replace each renamed name at its place in the original text.

What gets renamed is each **variable**: one name in one scope, following Python's own scoping rules. The same name bound in two different functions is two variables and gets two different new names; a name read in a nested function that refers to the enclosing function's variable is that same variable and gets its new name.

## Scopes

A scope is the module, the body of each `def`, `async def` and `lambda`, the body of each `class`, and each comprehension (list, set and dict comprehensions and generator expressions).

A name is bound in a scope if, in that scope's own code, it is assigned (also `+=`, and annotated assignments, one without a value like `count: int` included), deleted, a `for` or comprehension target, bound by `with ... as`, `except ... as`, `:=` or a `match` capture, a parameter of that `def` or `lambda` (`self`, `*args` and `**kwargs` included), or the name of a `def` or `async def` written in that scope. Python's rules decide which scope some code belongs to:

- A `def`'s name, its decorators, its parameters' default values and its annotations belong to the scope around the `def`; only its parameters and body belong to the function. The same holds for a `lambda`'s default values.
- A comprehension's targets, conditions and result belong to the comprehension, except the iterable of its first `for`, which belongs to the scope around it. A `:=` inside a comprehension binds its name in the nearest scope around it that is not a comprehension.
- A name declared `global` in a scope is the module's variable there (assigning to it binds the module's variable); a name declared `nonlocal` is the variable of the nearest enclosing function that binds it.

A plain name in a scope refers to that scope's variable if the scope binds it (and does not declare it `global` or `nonlocal`); otherwise to the variable of the nearest enclosing function or comprehension scope that binds it, skipping class bodies (a class body's names are not visible inside its methods); otherwise to the module's variable if the module binds it. If nothing binds it, it is a built-in or undefined name and keeps its text. So a built-in name that a scope binds (say a parameter named `type`) is a variable there and is renamed, while a call to the built-in `type(...)` in another function keeps its text.

## Which names are renamed

Every variable is renamed at every place it appears as a plain name, also where it is only read and in `global` and `nonlocal` statements, with these exceptions, which keep their text everywhere:

- Class names, and names that an import anywhere in the file brings in (the alias after `as`, else the imported name, or the first part of a dotted module).
- Dunder names, two underscores, letters, digits or underscores, and two underscores, like `__init__` or `__name__`.

Only plain names change. An attribute after a dot (`self.items`, `shop.add(...)`) and a keyword name in a call (`price=1.0`) keep their text even when the same word is a variable, so a method's `def` is renamed while calls to it through a dot are not. Strings and f-string text stay as they are, apart from the plain names inside f-string braces.

## Variables and functions

- A variable that its scope binds with `def` or `async def` (a method in a class body included) is a function. It becomes `func_` and a number.
- Every other variable becomes `var_` and a number.

## Numbering

Functions and variables are numbered separately, each from 0, in the order in which each variable first appears anywhere in the file, reading top to bottom and, within a line, left to right. Every appearance counts, also one where the name is only read: a function called before its `def` is numbered by that call. An appearance counts where the name is written, except that names in a `global` or `nonlocal` statement count where the statement starts, several of them going in A to Z order of their names.

If the file is not valid Python, or it already uses a name like `var_3` or `func_0` for something that is not renamed, stop and say so instead of saving anything.

## Output format

For each Python file you are given, save a new file beside it, named after it with `_canonical` before `.py` (`homework.py` becomes `homework_canonical.py`). It holds the original text with each renamed name replaced where it is written, and every other character exactly as it was: comments (also where they mention a name), docstrings and other strings, spacing, quotes, blank lines and line breaks. Leave the original files unchanged.
