"""Use case 001 of lsh-ast-canonicalizer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/lsh-ast-canonicalizer/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'canonical_code': 'import os\n'
                   '\n'
                   'class Box:\n'
                   '\n'
                   '    def __init__(var_0, var_1):\n'
                   '        var_0.item = var_1\n'
                   '\n'
                   '    def func_0(var_0):\n'
                   '        return var_0.item\n'
                   '\n'
                   'def func_1(var_2):\n'
                   '    return Box(var_2)\n'
                   'var_3 = [1, 2, 3]\n'
                   'var_4 = [func_1(var_5) for var_5 in var_3]\n'
                   'var_6 = [var_7.get() for var_7 in var_4]\n'
                   'print(var_6, os.getcwd())',
 'variables': [{'original': 'self', 'canonical': 'var_0'},
               {'original': 'item', 'canonical': 'var_1'},
               {'original': 'x', 'canonical': 'var_2'},
               {'original': 'items', 'canonical': 'var_3'},
               {'original': 'handles', 'canonical': 'var_4'},
               {'original': 'i', 'canonical': 'var_5'},
               {'original': 'values', 'canonical': 'var_6'},
               {'original': 'h', 'canonical': 'var_7'}],
 'functions': [{'original': 'get', 'canonical': 'func_0'}, {'original': 'wrap', 'canonical': 'func_1'}],
 'node_count': 79}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    # Expected correct answer (from the task)
    EXPECTED = {
        "canonical_code": "import os\n\nclass Box:\n\n    def __init__(var_0, var_1):\n        var_0.item = var_1\n\n    def func_0(var_0):\n        return var_0.item\n\ndef func_1(var_2):\n    return Box(var_2)\nvar_3 = [1, 2, 3]\nvar_4 = [func_1(var_5) for var_5 in var_3]\nvar_6 = [var_7.get() for var_7 in var_4]\nprint(var_6, os.getcwd())",
        "variables": [
            {"original": "self", "canonical": "var_0"},
            {"original": "item", "canonical": "var_1"},
            {"original": "x", "canonical": "var_2"},
            {"original": "items", "canonical": "var_3"},
            {"original": "handles", "canonical": "var_4"},
            {"original": "i", "canonical": "var_5"},
            {"original": "values", "canonical": "var_6"},
            {"original": "h", "canonical": "var_7"},
        ],
        "functions": [
            {"original": "get", "canonical": "func_0"},
            {"original": "wrap", "canonical": "func_1"},
        ],
        "node_count": 79,
    }

    # The source snippet (given in the case)
    source = "import os\n\nclass Box:\n    def __init__(self, item):\n        self.item = item\n\n    def get(self):\n        return self.item\n\ndef wrap(x):\n    return Box(x)\n\nitems = [1, 2, 3]\nhandles = [wrap(i) for i in items]\nvalues = [h.get() for h in handles]\nprint(values, os.getcwd())"

    # Helper functions mirroring verifier/checks.py
    def token(name, text):
        return re.search(rf"(?<![\w.]){re.escape(name)}(?!\w)", text) is not None

    def numbering_problem(renames, prefix):
        for index, rename in enumerate(renames):
            if rename["canonical"] != f"{prefix}_{index}":
                return f"{prefix} renames must be numbered {prefix}_0, {prefix}_1, ... in order; found {rename['canonical']}"
            if not rename["original"].isidentifier():
                return f"{rename['original']!r} is not an identifier"
        return None

    def shape_problem(value):
        for renames, prefix in ((value.get("variables", []), "var"), (value.get("functions", []), "func")):
            problem = numbering_problem(renames, prefix)
            if problem:
                return problem
        originals = [rename["original"] for rename in value.get("variables", []) + value.get("functions", [])]
        if len(set(originals)) != len(originals):
            return "an identifier is renamed twice"
        if not value.get("canonical_code", "").strip():
            return "canonical_code must not be blank"
        if value.get("node_count", 0) < 1:
            return "node_count must be positive"
        for rename in value.get("variables", []) + value.get("functions", []):
            if not token(rename["canonical"], value.get("canonical_code", "")):
                return f"{rename['canonical']} does not appear in canonical_code"
        return None

    # Read answer.json
    answer_path = Path(workspace) / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "answer.json missing"}

    try:
        with open(answer_path, "r", encoding="utf-8") as f:
            answer = json.load(f)
    except json.JSONDecodeError:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "refused to answer"}

    # Check required fields
    required = ["canonical_code", "variables", "functions", "node_count"]
    missing = [field for field in required if field not in answer]
    if missing:
        return {"correct": False, "reason": f"missing field(s): {', '.join(missing)}"}

    # Shape and source-token checks (same as verify_output)
    problem = shape_problem(answer)
    if problem:
        return {"correct": False, "reason": problem}

    for rename in answer["variables"] + answer["functions"]:
        if not token(rename["original"], source):
            return {"correct": False, "reason": f"{rename['original']!r} does not occur in the source"}

    # Compare exactly with EXPECTED
    for field in EXPECTED:
        if answer[field] != EXPECTED[field]:
            return {"correct": False, "reason": f"differs from the reference in {field}"}

    return {"correct": True, "reason": "matches the reference canonicalization"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
