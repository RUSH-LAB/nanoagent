"""Writes tasks/prompt-context-packer from the old version's cases: python3 gen.py <repo>.
Keeps each case's prompt and retrieved.json (the student's queries.json), writes verifiers that compute the answer
with packer.py, and checks that each plausible mistake changes some case's answer."""

import itertools
import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OLD = REPO / "old-versions/prompt-context-packer"
OUT = REPO / "tasks/prompt-context-packer"
HERE = Path(__file__).resolve().parent
# case -> (query, level, budget, floor), as each prompt states them
CASES = {"001": ("q07", "beginner", 530, 0.15), "002": ("q05", "advanced", 784, 0.15),
         "003": ("q03", "intermediate", 194, 0.15), "004": ("q04", "intermediate", 339, 0.15),
         "005": ("q04", "intermediate", 339, 0.17)}

# A case the old version did not have: q07 (from the student's queries.json), where an example sits exactly on the floor.
QUERIES = REPO / "submissions/prompt-context-packer/src/plugin/data/queries.json"
NEW = {"001": ("Can you pack the explanation prompt for q07? It's for a beginner. The student's code and the retrieved "
               "candidates are in retrieved.json. The whole prompt has to stay within 530 tokens, min similarity 0.15 as "
               "usual. Save it with the others and tell me what went in.")}

VERIFIER = '''"""Verifier for prompt-context-packer case {n}: the best selection of retrieved.json's examples for {query},
{level}, within {budget} tokens at similarity {floor} or more (packer.py)."""

from packer import best, check_packed

EXPECTED = best("{n}", "{query}", "{level}", {budget}, {floor})


def check(run):
    return check_packed(run, EXPECTED)
'''

shutil.copy(HERE / "packer.py", OUT / "verifiers/packer.py")
sys.path.insert(0, str(OUT / "verifiers"))
import packer  # noqa: E402

for n, (query, level, budget, floor) in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    if n in NEW:
        found = next(q for q in json.loads(QUERIES.read_text())["queries"] if q["query_id"] == query)
        retrieved = {"student_code": found["student_code"],
                     "candidates": [{k: v for k, v in c.items() if k != "tokens"} for c in found["candidates"]]}
        (folder / "retrieved.json").write_text(json.dumps(retrieved) + "\n", encoding="utf-8")
        prompt = NEW[n]
    else:
        shutil.copy(OLD / f"use-cases/files/{n}/retrieved.json", folder)
        prompt = json.loads((OLD / f"use-cases/{n}.json").read_text())["prompt"].replace("prompt; minimum", "prompt, minimum")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"retrieved.json": f"use-cases/files/{n}/retrieved.json"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, query=query, level=level, budget=budget, floor=floor), encoding="utf-8")
    print(n, packer.best(n, query, level, budget, floor)["answer"])


def load(n):
    return json.loads((OUT / f"use-cases/files/{n}/retrieved.json").read_text())


def greedy(n, level, budget, floor, split=False):
    data = load(n)
    measure = (lambda text: len(text.split())) if split else packer.count
    room = budget - measure(packer.render(level, data["student_code"], []))
    chosen = []
    for c in sorted(data["candidates"], key=lambda c: (-c["similarity"], c["example_id"])):
        if c["similarity"] >= floor and measure(packer.block(1, c)) <= room:
            chosen.append(c)
            room -= measure(packer.block(1, c))
    return chosen


def exhaustive(n, level, budget, floor, split=False, ties=False):
    data = load(n)
    measure = (lambda text: len(text.split())) if split else packer.count
    room = budget - measure(packer.render(level, data["student_code"], []))
    allowed = [c for c in data["candidates"] if c["similarity"] >= floor]
    top = max((s for k in range(len(allowed) + 1) for s in itertools.combinations(allowed, k)
               if sum(measure(packer.block(1, c)) for c in s) <= room),
              key=lambda s: sum(round(c["similarity"] * 1000) for c in s))
    return sorted(top, key=lambda c: (-c["similarity"], c["example_id"]), reverse=False) if not ties else \
        sorted(top, key=lambda c: (-c["similarity"], [-ord(ch) for ch in c["example_id"]]))


def ids(expected):
    written = expected["answer"][0].removeprefix("Examples: ")
    return [] if written == "none" else written.split(", ")


MISTAKES = {
    "most similar first while it fits": lambda n, q: greedy(n, *q),
    "no similarity floor": lambda n, q: exhaustive(n, q[0], q[1], 0),
    "tokens as whitespace words": lambda n, q: exhaustive(n, *q, split=True),
    "ties in reverse id order": lambda n, q: exhaustive(n, *q, ties=True),
    "the floor read as more than": lambda n, q: exhaustive(n, q[0], q[1], q[2] + 0.0005),
}
for name, mistake in MISTAKES.items():
    changed = [n for n, (query, level, budget, floor) in CASES.items()
               if [c["example_id"] for c in mistake(n, (level, budget, floor))] != ids(packer.best(n, query, level, budget, floor))]
    print(f"{name}: changes cases {changed}")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
