"""Plausible mistakes in labelling: each the student's rules with one rule skipped or misread."""
import ast
import re
import warnings

import tagger

MISTAKES = ["comprehension counts as loop", "if in comprehension counts", "only dict literals",
            "import re not also import", "dict/set comprehension not dict_or_set"]


def wrong(code, mistake):
    found = set(tagger.concepts(code))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(code)
    nodes = list(ast.walk(tree))
    comps = [n for n in nodes if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp))]
    if mistake == "comprehension counts as loop" and comps:
        found.add("loop")
    if mistake == "if in comprehension counts" and any(g.ifs for c in comps for g in c.generators):
        found.add("conditional")
    if mistake == "only dict literals":
        literal = any(isinstance(n, (ast.Dict, ast.Set, ast.SetComp, ast.DictComp)) for n in nodes)
        if not literal:
            found.discard("dict_or_set")
    if mistake == "regex needs plain import re":
        if not re.search(r"^\s*import re\s*$", code, re.M):
            found.discard("regex")
    if mistake == "recursion via any call of the name":
        names = {n.name for n in nodes if isinstance(n, ast.FunctionDef)}
        for n in nodes:
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in names:
                found.add("recursion")
    if mistake == "import re not also import" and "regex" in found:
        found.discard("import")
    if mistake == "dict/set comprehension not dict_or_set":
        other = any(isinstance(n, (ast.Dict, ast.Set)) or isinstance(n, ast.Call) and tagger._call_name(n) in tagger.DICT_OR_SET_CALLS
                    for n in nodes)
        if not other:
            found.discard("dict_or_set")
    return [c for c in tagger.CONCEPTS if c in found]
