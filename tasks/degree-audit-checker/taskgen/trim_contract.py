"""Writes a student's contract.py into a task's verifiers/ with only the names the solver uses (and what they need),
and `from slimconfig import Output` replaced by a plain base class, so a task env never needs slimconfig:
python3 trim_contract.py <student contract.py> <out contract.py> <name> [<name> ...]"""

import ast
import sys
from pathlib import Path

source = Path(sys.argv[1]).read_text(encoding="utf-8")
tree = ast.parse(source)
defined = {}
for node in tree.body:
    names = [node.name] if isinstance(node, (ast.ClassDef, ast.FunctionDef)) else [
        t.id for t in getattr(node, "targets", [getattr(node, "target", None)]) if isinstance(t, ast.Name)]
    for name in names:
        defined[name] = node
wanted, todo = set(), list(sys.argv[3:])
while todo:
    name = todo.pop()
    if name in wanted:
        continue
    if name not in defined:
        raise SystemExit(f"{name} is not defined in {sys.argv[1]}")
    wanted.add(name)
    todo += [n.id for n in ast.walk(defined[name]) if isinstance(n, ast.Name) and n.id in defined]
kept = [node for node in tree.body if node in {defined[n] for n in wanted}]
lines = source.splitlines()
head = ['"""The student\'s contract.py, cut to the types the copied solver uses; slimconfig\'s Output is a plain base."""', "",
        "from dataclasses import dataclass", "from enum import Enum", "from typing import Annotated", "", "",
        "class Output:", '    """slimconfig\'s Output base, which only adds JSON Schema and building: a plain base here."""']
body = []
for node in kept:
    start = node.lineno - 1 - len(getattr(node, "decorator_list", []))
    body += ["", ""] + lines[start:node.end_lineno]
text = "\n".join(head + body).rstrip() + "\n"
modules = {"dataclass": "dataclasses", "Enum": "enum", "Annotated": "typing"}
for name, module in modules.items():
    if text.count(name) == 1:
        text = text.replace(f"from {module} import {name}\n", "")
Path(sys.argv[2]).write_text(text, encoding="utf-8")
print("kept:", ", ".join(sorted(wanted)))
