"""rewrite-8's own: write a student's contract.py into a task's verifiers/ with only the given names (and the names
they use), slimconfig's Output base dropped. python3 trim_contract.py <student contract.py> <out> <name> ..."""

import ast
import re
import sys
from pathlib import Path

source = Path(sys.argv[1]).read_text(encoding="utf-8")
tree = ast.parse(source)
defined = {}
for node in tree.body:
    if isinstance(node, ast.ClassDef):
        defined[node.name] = node
    elif isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name):
                defined[target.id] = node
wanted, todo = set(), list(sys.argv[3:])
while todo:
    name = todo.pop()
    if name in wanted:
        continue
    wanted.add(name)
    todo += [n.id for n in ast.walk(defined[name]) if isinstance(n, ast.Name) and n.id in defined]
lines = source.splitlines()
body = []
for node in tree.body:
    if node in {defined[name] for name in wanted}:
        start = node.lineno - 1 - len(getattr(node, "decorator_list", []))
        body += ["", ""] + lines[start : node.end_lineno]
text = "\n".join(body)
text = re.sub(r"\((Output)\):", ":", text)
imports = [line for line in ("from dataclasses import dataclass", "from enum import Enum, StrEnum", "from typing import Annotated")]
used = [line for line in imports if any(re.search(rf"\b{word}\b", text) for word in line.split("import ")[1].split(", "))]
used = [re.sub(r"Enum, StrEnum", "StrEnum" if "StrEnum" in text and not re.search(r"\(Enum\)", text) else "Enum" if "StrEnum" not in text else "Enum, StrEnum", line) for line in used]
header = '"""The student\'s contract.py, cut to the types the copied solver uses, as plain dataclasses."""\n\n'
Path(sys.argv[2]).write_text(header + "\n".join(used) + "\n" + text.rstrip() + "\n", encoding="utf-8")
print("kept:", ", ".join(sorted(wanted)))
