"""Checks that no spreadsheet-recalc case is degenerate: each plausible mistake, the student's formula.py or recalc.py
with a text edit, changes at least one case's answer. Run from tasks/spreadsheet-recalc/verifiers."""

import importlib
import inspect
import re
import sys
import types
from pathlib import Path

sys.path.insert(0, ".")
import sheet  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
ARGS = {case: eval(f"({re.search(r'expected[(](.*)[)]', inspect.getsource(m)).group(1)})")  # noqa: S307
        for case, m in MODULES.items()}
SOURCES = {name: Path(f"{name}.py").read_text(encoding="utf-8") for name in ("formula", "recalc")}


def load(edits):
    """Fresh formula and recalc modules with the edits ({module: [(old, new)]}) applied; returns recalc."""
    saved = {name: sys.modules.get(name) for name in SOURCES}
    built = {}
    for name in ("formula", "recalc"):
        text = SOURCES[name]
        for old, new in edits.get(name, []):
            if old not in text:
                raise SystemExit(f"edit target missing in {name}: {old!r}")
            text = text.replace(old, new)
        module = types.ModuleType(name)
        sys.modules[name] = module
        exec(compile(text, f"{name}.py", "exec"), module.__dict__)  # noqa: S102 (the verifier's own code, edited)
        built[name] = module
    for name, module in saved.items():
        sys.modules[name] = module
    return built["recalc"]


def mistake(name, **edits):
    wrong = load(edits)
    right = sheet.Sheet
    sheet.Sheet = wrong.Sheet
    changed = [case for case in CASES if sheet.expected(*ARGS[case]) != MODULES[case].EXPECTED]
    sheet.Sheet = right
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


ELSE_LEFT_OUT = '''def references(node: Node) -> set[str]:
    if isinstance(node, Call) and node.name == "IF":
        node = Call("IF", node.arguments[:2])
    return _references(node)


def _references(node: Node) -> set[str]:'''

results = [
    mistake("^ grouped right to left", formula=[(
        "self.expression(PRECEDENCE[token[1]] + 1)",
        'self.expression(PRECEDENCE[token[1]] + (0 if token[1] == "^" else 1))')]),
    mistake("unary minus looser than ^", formula=[(
        "return Unary(token[1], self.unary())", 'return Unary(token[1], self.expression(PRECEDENCE["^"]))')]),
    mistake("an IF branch not taken left out of the cycle check", formula=[
        ("def references(node: Node) -> set[str]:", ELSE_LEFT_OUT)]),
    mistake("text that looks like a number used as one", recalc=[(
        '''    if value.kind == "text":
        return error(VALUE)
    return value


def as_boolean''', '''    if value.kind == "text":
        return number(Fraction(value.payload)) if NUMBER_LITERAL.fullmatch(value.payload) else error(VALUE)
    return value


def as_boolean''')]),
    mistake("half-even rounding", recalc=[("math.floor(abs(value) * scale + Fraction(1, 2))", "round(abs(value) * scale)")]),
    mistake("rounding in binary floating point", recalc=[("math.floor(abs(value) * scale + Fraction(1, 2))",
                                                          "round(float(abs(value)) * float(scale))")]),
    mistake("IFERROR not catching #CIRC!", recalc=[('return self.evaluate(arguments[1]) if first.kind == "error" else first',
                                                    'return self.evaluate(arguments[1]) if first.kind == "error" and first.payload != CIRC else first')]),
    mistake("booleans in ranges counted as numbers", recalc=[(
        '''                    if value.kind == "number":
                        found.append(value.payload)''', '''                    if value.kind in ("number", "boolean"):
                        found.append(as_number(value).payload)''')]),
    mistake("a single cell argument coerced like an operand", recalc=[("isinstance(argument, Ref | Range)",
                                                                      "isinstance(argument, Range)")]),
    mistake("AVERAGE of no numbers is 0", recalc=[("if found else error(DIV0)", "if found else number(0)")]),
    mistake("text ranked below numbers", recalc=[('RANK = {"number": 0, "text": 1', 'RANK = {"number": 1, "text": 0')]),
    mistake("fractional powers computed", recalc=[("    if right.denominator != 1:\n        return error(NUM)\n", "")]),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
