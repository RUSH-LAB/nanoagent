"""Writes mbpp-concept-tagger's five cases: each a folder of MBPP test-split solutions, one .py file per problem
named after its function, from the student's data. Checks that every plausible mistake changes some case's answer.

    PYTHONPATH=<this folder> python3 make_cases.py <repo>
"""
import ast
import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/mbpp-concept-tagger"
sys.path[:0] = [str(TASK / "verifiers")]
import tagger  # noqa: E402
from mistakes import MISTAKES, wrong  # noqa: E402

ROWS = {row["task_id"]: row for row in json.loads((REPO / "submissions/mbpp-concept-tagger/src/plugin/data/mbpp_test_code.json").read_text())}

CASES = [
    ("001", [11, 37, 13, 28, 12],
     "I'm putting together a Python practice set from MBPP and want each solution in this folder tagged with the concepts it uses, following our rubric. Can you go through them?"),
    ("002", [277, 465, 42, 19, 15],
     "Tag these solution files by concept for my intro course, please. They're the .py files in the folder."),
    ("003", [75, 161, 88, 84, 27, 41],
     "Our TA labelled these MBPP solutions by hand and I don't trust the labels. Could you redo the concept tags for every file here so I can compare?"),
    ("004", [96, 73, 114, 508, 342, 21],
     "Before I add these to the problem bank, which programming concepts does each of these solutions use? One set of tags per file."),
    ("005", [38, 130, 43, 417, 121, 17, 61],
     "Hi! I've got a batch of Python solutions here that need concept tags for the curriculum spreadsheet. Could you tag each file?"),
]


def name(row):
    return next(n.name for n in ast.walk(ast.parse(row["code"])) if isinstance(n, (ast.FunctionDef, ast.ClassDef)))


for case, ids, prompt in CASES:
    folder = TASK / "use-cases/files" / case
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    files = {}
    for task_id in ids:
        file = f"{name(ROWS[task_id])}.py"
        assert file not in files, (case, file)
        (folder / file).write_text(ROWS[task_id]["code"].replace("\r\n", "\n").rstrip() + "\n", encoding="utf-8")
        files[file] = f"use-cases/files/{case}/{file}"
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": dict(sorted(files.items()))},
        indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of mbpp-concept-tagger: MBPP test-split tasks {ids}."""

from tagger import answer, check_answer

EXPECTED = answer("{case}")


def check(run):
    return check_answer(run, "{case}")
''', encoding="utf-8")
    for path in sorted(folder.glob("*.py")):
        assert tagger.concepts(path.read_text()) == tagger.concepts(ROWS[ids[[f"{name(ROWS[i])}.py" for i in ids].index(path.name)]]["code"])
    print(case, tagger.answer(case))

for mistake in MISTAKES:
    changed = [case for case, *_ in CASES
               if any(wrong(p.read_text(), mistake) != tagger.concepts(p.read_text()) for p in (TASK / "use-cases/files" / case).glob("*.py"))]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (TASK / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
