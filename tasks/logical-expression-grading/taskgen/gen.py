"""Builds tasks/logical-expression-grading from the student's synthetic exam. Run from the worktree: python3 gen.py

Copies the student's verifier/logic.py unchanged and grading.py beside it, writes the quiz's answer key as the TA keeps
it (quiz_key.txt: each question, its variables in order and the key expression) and the quiz platform's export
(responses.csv: one row per student, one column per question), the use cases (one question each) and verifiers, checks
each case against the student's own exam, and checks that every plausible mistake changes some case's answer."""

import csv
import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/logical-expression-grading"
OUT = Path.cwd() / "tasks/logical-expression-grading"
EXAM = json.loads((SUB / "src/plugin/synthetic-exam.json").read_text(encoding="utf-8"))
shutil.rmtree(OUT / "use-cases", ignore_errors=True)
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/logic.py", OUT / "verifiers/logic.py")
shutil.copy(HERE / "grading.py", OUT / "verifiers/grading.py")
sys.path.insert(0, str(OUT / "verifiers"))
import grading  # noqa: E402
import logic  # noqa: E402

# The quiz platform shows names, not the synthetic ids. Leo Brandt is added: his answers are where the precedence of AND
# over OR (questions 1 and 5) and the regrouping edit (question 2, NOT M AND (M OR R) without its brackets) decide
# the grade, which no answer of the student's five does.
LEO = {"lab-access": "S OR E AND B", "backup-power": "NOT M AND M OR R", "relay-warning": "L AND NOT R OR NOT L AND R",
       "garden-watering": "F AND D AND NOT R", "package-release": "E OR S AND A"}
NAMES = {"synthetic-01": "Priya Shah", "synthetic-02": "Tomas Ruiz", "synthetic-03": "Mei Lin",
         "synthetic-04": "Jonah Okafor", "synthetic-05": "Sara Novak"}
PROMPTS = {
    "lab-access": "Can you grade question 1 of last week's logic quiz for my section? The answer key and "
                  "everyone's answers, exported from the quiz site, are attached.",
    "backup-power": "I'm working through the logic quiz. Please grade everyone's answer to question 2, the backup "
                    "generator one. Key and responses are attached.",
    "relay-warning": "Question 3 of the quiz, the relay warning light: how did each student do? The key and the "
                     "answers are attached.",
    "garden-watering": "Could you mark question 4, the garden controller, for the whole section? Use the rubric as "
                       "usual. Answer key and the export from the quiz site are here.",
    "package-release": "Last one for this quiz: please grade question 5, the warehouse package release. Files are "
                       "attached.",
}
VERIFIER = '''"""Use case {n} of logical-expression-grading: question {number}, {qid}."""

from grading import check as check_answer
from grading import solve

# The question the message asks to grade.
QUESTION = {number}
EXPECTED = solve("{n}", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
'''


def key_text():
    lines = ["Logic quiz, answer key", ""]
    for number, q in enumerate(EXAM["questions"], 1):
        lines += [f"Question {number}. {q['prompt']}", "Variables, in this order:"]
        lines += [f"  {v}: {q['variables'][v]}" for v in q["variable_order"]]
        lines += [f"Answer key: {q['reference_expression']}", ""]
    return "\n".join(lines)


ids = [q["id"] for q in EXAM["questions"]]
for k, qid in enumerate(ids):
    n, number = f"{k + 1:03d}", k + 1
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    (folder / "quiz_key.txt").write_text(key_text(), encoding="utf-8")
    with open(folder / "responses.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Student", *(f"Q{j}" for j in range(1, len(ids) + 1))])
        for s in EXAM["submissions"]:
            writer.writerow([NAMES[s["student_id"]], *(s["answers"][q] for q in ids)])
        writer.writerow(["Leo Brandt", *(LEO[q] for q in ids)])
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, number=number, qid=qid), encoding="utf-8")
    case = {"prompt": PROMPTS[qid], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"quiz_key.txt": f"use-cases/files/{n}/quiz_key.txt", "responses.csv": f"use-cases/files/{n}/responses.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    # The key's truth table is the student's reference outputs.
    q = EXAM["questions"][k]
    assert grading.question(n, number) == (q["variable_order"], q["reference_outputs"]), n
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer.
def graded(n, number, edits):
    variables, reference = grading.question(n, number)
    out = []
    with open(OUT / f"use-cases/files/{n}/responses.csv", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            value = edits(row[f"Q{number}"], variables, reference)
            out.append(f"{row['Student']}: " + ("fail, unreadable" if value is None else "pass" if value == 0 else
                                                f"fail, {value} edit{'s' if value > 1 else ''}"))
    return out


def without_rotation():
    """minimum_edits with the regrouping edit (one tree rotation) left out."""
    def edits(answer, variables, reference):
        try:
            start = logic.parse(answer, variables)
        except ValueError:
            return None
        rows = logic.assignments(variables)
        frontier, seen, distance = {start}, {start}, 0
        while not any(logic.truth_table(t, rows) == reference for t in frontier) and distance < 6:
            nxt = set()
            for tree in frontier:
                nxt.update(t for t in logic.neighbors(tree, variables) if not rotation(tree, t))
            frontier = nxt - seen
            seen |= frontier
            distance += 1
        return distance
    return edits


def rotation(tree, t):
    if len(tree) != 3:
        return False
    operator, left, right = tree
    return (len(left) == 3 and t == (left[0], left[1], (operator, left[2], right))) or (
        len(right) == 3 and t == (right[0], (operator, left, right[1]), right[2]))


def precedence_left_to_right(answer, variables, reference):
    """Reading AND, XOR and OR with equal precedence, left to right."""
    saved = dict(logic.BINARY)
    logic.BINARY.update({"OR": 1, "XOR": 1, "AND": 1})
    try:
        return logic.minimum_edits(answer, variables, reference)
    finally:
        logic.BINARY.update(saved)


KEYS = {tuple(q["variable_order"]): q["reference_expression"] for q in EXAM["questions"]}


def key_wording_only(answer, variables, reference):
    """Only an answer written like the key passes; an equivalent rewording is marked as one edit away."""
    edits = logic.minimum_edits(answer, variables, reference)
    if edits == 0 and " ".join(answer.split()) != KEYS[tuple(variables)]:
        return 1
    return edits


MISTAKES = {
    "no regrouping edit": without_rotation(),
    "AND, XOR and OR read left to right with equal precedence": precedence_left_to_right,
    "only an answer worded like the key passes": key_wording_only,
}
for mistake, edits in MISTAKES.items():
    cases = [f"{k + 1:03d}" for k in range(len(ids))
             if graded(f"{k + 1:03d}", k + 1, edits) != importlib.import_module(f"verifier_{k + 1:03d}").EXPECTED]
    print(f"{mistake}: {cases}")
    assert cases, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
