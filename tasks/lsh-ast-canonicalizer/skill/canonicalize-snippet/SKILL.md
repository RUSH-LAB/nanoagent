---
name: canonicalize-snippet
description: Renames user-defined identifiers in a Python snippet to var_<n> or func_<n>, keeping classes, imports, attributes, and dunders. Use when asked to canonicalize identifiers.
---

# Canonicalize snippet

## Goal

Take the given Python snippet and canonicalize its user-defined identifiers. Parse it, rename identifiers according to the rules below, unparse the modified syntax tree, and use that unparsed text exactly as the rewritten snippet.

## Identifier categories

- **Variables/parameters**: names that are bound or used as variables. This includes assignment targets, delete targets, `for` targets, `with ... as` targets, `except ... as` targets, comprehension targets, named-expression targets, function and lambda parameters, and names in `global` and `nonlocal` statements.
- **Functions**: names defined by `def` or `async def`, and every reference to those functions by a plain name. This includes methods defined inside a class body (unless dunder): the method's `def` name is renamed, while a call to it through an attribute (such as `obj.method()`) keeps the attribute name unchanged, even though the code then no longer runs.

## Renaming rules

- Rename each variable/parameter using the `var_` prefix followed by a zero-based sequence number.
- Rename each function using the `func_` prefix followed by a separate zero-based sequence number.
- Number each category independently, in order of first appearance in the source, reading top to bottom, left to right.
- Reuse the same replacement for every occurrence of the same original identifier in the same role.
- If the same original identifier is used both as a variable and as a function, keep the two roles separate: it receives one `var_` name and one `func_` name.

Do not rename:

- class names,
- imported module names, imported names, or import aliases,
- attribute names after a dot,
- keyword argument names in calls,
- built-in names,
- dunder names matching two underscores, word characters, and two underscores.

## Processing steps

1. Use Python's `ast` module to parse the snippet. The snippet is valid Python.
2. Decide which identifiers are variables and which are functions by inspecting the snippet's bindings and references.
3. Walk the AST in source order. Do not use `ast.walk` for numbering because it is not source-ordered.
4. Replace the identifier strings on the relevant nodes:
   - function definition names,
   - parameter names,
   - `Name` nodes, except those that refer to classes, imports, attributes, keyword arguments, built-ins, or dunders,
   - names inside `global` and `nonlocal` statements.
5. Leave the syntax tree structure unchanged. The same node types must appear before and after.
6. Unparse the modified tree with `ast.unparse`. Make no further edits to that output.
7. Count the AST nodes before and after renaming; the counts must be equal. Count every node, including the module node and context nodes such as load, store, and delete.

Record each distinct original identifier and its replacement, separately for variables and functions. Also record the total node count.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "canonical_code": "<the snippet with every user-defined variable and function renamed, as ast.unparse prints it>",
  "variables": [
    {
      "original": "<the identifier as written in the snippet>",
      "canonical": "<the identifier that replaced it>"
    }
  ],
  "functions": [
    {
      "original": "<the identifier as written in the snippet>",
      "canonical": "<the identifier that replaced it>"
    }
  ],
  "node_count": <a whole number: how many AST nodes the snippet has, before and after renaming>
}
```

Its fields:

- `canonical_code` (text): The snippet with every user-defined variable and function renamed, as ast.unparse prints it
- `variables` (list)
  - `original` (text): The identifier as written in the snippet
  - `canonical` (text): The identifier that replaced it
- `functions` (list)
  - `original` (text): The identifier as written in the snippet
  - `canonical` (text): The identifier that replaced it
- `node_count` (whole number): How many AST nodes the snippet has, before and after renaming

List `variables` and `functions` each in the order of their numbers (`var_0` first, then `var_1`, and so on; likewise `func_0` first), one entry per distinct identifier.
