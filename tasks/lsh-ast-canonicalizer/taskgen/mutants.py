"""No-degenerate check: each mutant is canonical.py with one rule skipped or misapplied; print, per case, how many of its
files the mutant gets wrong (a crash counts as wrong). Usage: python mutants.py <task folder>."""

import importlib.util
import sys
from pathlib import Path

T = Path(sys.argv[1])
SRC = (T / "verifiers/canonical.py").read_text()
CLASS_BIND = (
    "            kept.add(node.name)\n",
    "            index = token_after(at(node.lineno, node.col_offset))\n            bind(scope, node.name, names[index + 1][0])\n",
)
MUTANTS = {
    "class bodies visible to methods": [('if scope.kind != "class" and', "if")],
    "comprehensions share the function's scope": [('inner = Scope("comprehension", scope)', "inner = scope")],
    "every comprehension iterable in the outer scope": [
        ("([generator.iter] if number else [])", "[]"),
        ("            visit(node.generators[0].iter, scope)\n", "            visit_all([generator.iter for generator in node.generators], scope)\n")],
    "first comprehension iterable inside it": [
        ('            visit(node.generators[0].iter, scope)\n            inner = Scope("comprehension", scope)\n',
         '            inner = Scope("comprehension", scope)\n            visit(node.generators[0].iter, inner)\n')],
    ":= binds in the comprehension": [('while target.kind == "comprehension":', "while False:")],
    "global ignored": [('scope.declared[name] = "global" if isinstance(node, ast.Global) else "nonlocal"',
                        'scope.declared.update({name: "nonlocal"} if isinstance(node, ast.Nonlocal) else {})')],
    "nonlocal ignored": [('scope.declared[name] = "global" if isinstance(node, ast.Global) else "nonlocal"',
                          'scope.declared.update({name: "global"} if isinstance(node, ast.Global) else {})')],
    "default values in the function's scope": [
        ("        visit_all(arguments.defaults + arguments.kw_defaults, scope)\n", ""),
        ("        visit_all(body, inner)\n", "        visit_all(arguments.defaults + arguments.kw_defaults, inner)\n        visit_all(body, inner)\n")],
    "class names renamed": [CLASS_BIND],
    "dunder names renamed": [(r' or re.fullmatch(r"__[A-Za-z0-9_]+__", name)', "")],
    "built-in names never renamed": [("if owner is None or", "if owner is None or name in vars(__import__('builtins')) or")],
    "class-body names (methods, fields) kept": [("if owner is None or", 'if owner is None or owner.kind == "class" or')],
    "except ... as not renamed": [("            if node.name:\n                index", "            if False:\n                index")],
    "annotation without a value binds nothing": [
        ("        elif isinstance(node, ast.Name):",
         "        elif isinstance(node, ast.AnnAssign) and node.value is None:\n            visit(node.annotation, scope)\n"
         "            appear(scope, node.target.id, at(node.target.lineno, node.target.col_offset))\n"
         "        elif isinstance(node, ast.Name):")],
    "keyword names renamed": [
        ("        elif isinstance(node, ast.Name):",
         "        elif isinstance(node, ast.keyword) and node.arg:\n            appear(scope, node.arg, at(node.lineno, node.col_offset))\n"
         "            visit(node.value, scope)\n        elif isinstance(node, ast.Name):")],
    "attributes renamed": [
        ("        elif isinstance(node, ast.Name):",
         "        elif isinstance(node, ast.Attribute):\n            visit(node.value, scope)\n"
         "            line, column = at(node.end_lineno, node.end_col_offset)\n"
         "            appear(scope, node.attr, (line, column - len(node.attr)))\n        elif isinstance(node, ast.Name):")],
    "func and var numbered together": [
        ('    for kind in ("func", "var"):\n', '    for kind in ("both",):\n'),
        ('if (kind == "func") == variable[0].bound[variable[1]]', ""),
        ('numbers.update({variable: f"{kind}_{number}" for number, (_, variable) in enumerate(ordered)})',
         'numbers.update({variable: f"{\'func\' if variable[0].bound[variable[1]] else \'var\'}_{number}" for number, (_, variable) in enumerate(ordered)})')],
    "numbered by first binding, not first appearance": [
        ("        scope.bound[name] = scope.bound.get(name, False) or is_def\n",
         "        scope.bound[name] = scope.bound.get(name, False) or is_def\n        BINDS.add((position, name))\n"),
        ("        first[variable] = min(first.get(variable, counts), counts)\n",
         "        if (position, name) in BINDS:\n            first[variable] = min(first.get(variable, counts), counts)\n"),
        ("    first = {}  # (scope, name)", "    first = {}  # (scope, name)"),
        ("class Scope:", "BINDS = set()\n\n\nclass Scope:")],
    "global/nonlocal names counted where each is written": [
        ("appear(scope, name, names[index + offset][0], (start, name))", "appear(scope, name, names[index + offset][0])")],
    "UTF-8 byte offsets used as columns": [("        return line, len(lines[line - 1].encode()[:offset].decode())\n", "        return line, offset\n")],
    "unparsed instead of edited in place": [('    return "".join(lines)', '    return ast.unparse(ast.parse("".join(lines))) + "\\n"')],
}


def load(src, name):
    path = T / f"verifiers/_{name}.py"
    path.write_text(src)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        path.unlink()


CASES = sorted(p.name for p in (T / "use-cases/files").iterdir())
FILES = {c: sorted((T / "use-cases/files" / c).glob("*.py")) for c in CASES}
base = load(SRC, "canonical_base")
want = {p: base.canonical(p.read_text(encoding="utf-8")) for c in CASES for p in FILES[c]}
weak = 0
for name, edits in MUTANTS.items():
    src = SRC
    for old, new in edits:
        assert src.count(old) == 1, (name, old)
        src = src.replace(old, new)
    mod = load(src, "canonical_mut")
    row = []
    for c in CASES:
        wrong = 0
        for p in FILES[c]:
            try:
                wrong += mod.canonical(p.read_text(encoding="utf-8")) != want[p]
            except Exception:
                wrong += 1
        row.append(wrong)
    tag = "ALL" if all(row) else "some" if any(row) else "NONE"
    weak += tag != "ALL"
    print(f"{tag:4} {name}: {row}")
print("every mutant changes every case" if not weak else f"{weak} mutants miss some case")
