---
name: ast-shingles
description: Compute the AST k-shingles of a Python file (runs of k consecutive syntax node types, with counts) for near-duplicate code detection, and save them as shingles.csv.
---

# AST shingles of a Python file

To find near-duplicate code (copied solutions, forked scripts with renamed variables), each file is turned into a profile of its syntax rather than its text: the sequence of its syntax tree's node types, cut into overlapping runs of `k` (shingles). Two files with many shingles in common have similar structure, whatever their names and formatting.

## The node sequence

1. Parse the file, exactly as it is, with Python 3.13's `ast` module (`ast.parse`).
2. Walk the tree depth-first in preorder: a node, then each of its children in turn, in the order `ast.iter_child_nodes` gives them, which is the order of the node's fields, not the order of the text. So a function's decorators come after its body, all of a dict's keys come before all of its values, and a conditional expression `a if test else b` gives its test before `a`.
3. Write down each node's class name (`Module`, `FunctionDef`, `arguments`, `arg`, `Name`, `Constant`, `BinOp`, `Add`, `Compare`, `Eq`, `alias`, `keyword`, `comprehension`, ...). Every node counts, operators like `Add` and `Eq` and helper nodes like `arguments` and `alias` included, except the contexts `Load`, `Store` and `Del`, which are left out.

## The shingles

A shingle is `k` consecutive entries of the node sequence: a sequence of `n` names has `n - k + 1` of them, starting at each position in turn (none when `n < k`). Count how many times each distinct shingle occurs. List the distinct shingles in the order of their first occurrence in the sequence.

## Output format

Save `shingles.csv` in the working folder: a header line `shingle,count`, then one line per distinct shingle, in order of first occurrence: its `k` node names separated by single spaces, a comma, and how many times it occurs. For example, with `k` = 2:

```
shingle,count
Module Assign,1
Assign Name,1
Name Constant,1
```
