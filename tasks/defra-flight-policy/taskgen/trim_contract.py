"""Writes a task's verifiers/contract.py holding only the names its solver imports from the student's contract.py, with
every top-level name they need, and no slimconfig: `Output` bases are dropped, so the dataclasses are plain.

Usage: python3 trim_contract.py <student contract.py> <task verifiers/contract.py> <Name> [<Name> ...]"""

import ast
import sys
from pathlib import Path

source_path, target_path, *wanted = sys.argv[1:]
source = Path(source_path).read_text(encoding="utf-8")
tree = ast.parse(source)
defined = {}
for node in tree.body:
    if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
        defined[node.name] = node
    elif isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name):
                defined[target.id] = node
    elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        defined[node.target.id] = node

keep, todo = set(), list(wanted)
while todo:
    name = todo.pop()
    if name in keep or name == "Output":
        continue
    if name not in defined:
        raise SystemExit(f"{name} is not defined at the top of {source_path}")
    keep.add(name)
    todo += [n.id for n in ast.walk(defined[name]) if isinstance(n, ast.Name) and n.id in defined]

lines = source.splitlines()
blocks = []
for node in tree.body:
    if node in {defined[name] for name in keep}:
        start = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", []))])
        text = "\n".join(lines[start - 1 : node.end_lineno])
        blocks.append(text.replace("(Output):", ":"))
body = "\n\n\n".join(blocks)
imports = []
if "@dataclass" in body:
    imports.append("from dataclasses import dataclass")
if "(Enum)" in body:
    imports.append("from enum import Enum")
if "Annotated[" in body:
    imports.append("from typing import Annotated")
Path(target_path).write_text(
    '"""The types of the student\'s contract.py that the solver uses, copied unchanged but for slimconfig\'s Output base."""\n\n'
    + "\n".join(imports) + "\n\n\n" + body + "\n",
    encoding="utf-8",
)
