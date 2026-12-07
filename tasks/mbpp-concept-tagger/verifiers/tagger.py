"""What every mbpp-concept-tagger verifier checks: the final reply's last <answer> block holds one
"<file>: <concepts>" line per solution file, as SKILL.md states. The rules are the student's
(submissions/mbpp-concept-tagger/src/plugin/tagger.py, concepts), its Concept enum written as the names in order."""

import ast
import json
import re
import warnings
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CONCEPTS = ["loop", "comprehension", "conditional", "recursion", "dict_or_set", "lambda", "regex", "class_def",
            "exception", "import"]  # the student's contract.Concept, in order
DICT_OR_SET_CALLS = {"dict", "set", "frozenset", "Counter", "defaultdict", "OrderedDict"}


def _call_name(node):
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def concepts(code):
    """The student's concepts: the concepts code meets, in CONCEPTS' order."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(code)
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
            found.add("loop")
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            found.add("comprehension")
            if isinstance(node, (ast.SetComp, ast.DictComp)):
                found.add("dict_or_set")
        elif isinstance(node, (ast.If, ast.IfExp)):
            found.add("conditional")
        elif isinstance(node, (ast.Dict, ast.Set)) or isinstance(node, ast.Call) and _call_name(node) in DICT_OR_SET_CALLS:
            found.add("dict_or_set")
        elif isinstance(node, ast.Lambda):
            found.add("lambda")
        elif isinstance(node, ast.ClassDef):
            found.add("class_def")
        elif isinstance(node, (ast.Try, ast.TryStar, ast.Raise)):
            found.add("exception")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            found.add("import")
            names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module]
            if "re" in names:
                found.add("regex")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == node.name:
                    found.add("recursion")
                    break
    return [concept for concept in CONCEPTS if concept in found]


def answer(case):
    """EXPECTED: one "<file>: <concepts, comma separated>" line per .py file in name order, "none" for no concept."""
    return [f"{path.name}: {', '.join(concepts(path.read_text(encoding='utf-8'))) or 'none'}"
            for path in sorted((FILES / case).glob("*.py"))]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, case):
    """Whether each file's line names exactly its concepts, in the skill's order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(case)
    got = [" ".join(line.split()) for line in lines]
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines for {len(want)} files: {got!r}"}
    for line, right in zip(got, want):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {want!r}"}
