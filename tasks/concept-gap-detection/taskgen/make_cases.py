"""Writes concept-gap-detection's five cases: each starts with concepts.jsonl, a concept tagger's output over ACL
Anthology papers (the student's bundled corpora, papers by Anthology ID), and checks that every plausible mistake
changes some case's answer.

    python3 make_cases.py <the task's folder> <the student's submission folder>
"""
import json
import shutil
import sys
from fractions import Fraction
from pathlib import Path

TASK, SUBMISSION = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(TASK / "verifiers"))
from gaps import answer, load  # noqa: E402
from rule import nested  # noqa: E402

# (what, corpus, min papers, cosine, Jaccard, prompt)
CASES = [
    ("a sample, a loose Jaccard", "acl-small", 10, "0.8", "0.03",
     "I ran our concept tagger over a sample of ACL Anthology papers, the output's attached, each concept with its embedding and the papers that mention it. For a survey I'm hunting for research gaps: pairs of concepts that each appear in at least 10 papers, whose embeddings have a cosine similarity of at least 0.8, but that hardly ever turn up together, a Jaccard of 0.03 or less on their papers. Which pairs come out?"),
    ("a sample, strict settings", "acl-small", 80, "0.8", "0.01",
     "Are there any research gaps in the attached tagger output if I'm strict about it? Each concept in at least 80 papers, cosine 0.8 or higher, paper overlap Jaccard at most 0.01."),
    ("the full anthology, an advisor's settings", "acl-full", 50, "0.8", "0.02",
     "My advisor wants this for Monday: \"Using the tagger output for the full Anthology, find concept pairs that are both well covered, at least 50 papers each, semantically close at cosine 0.8 or more, yet whose paper sets barely overlap, Jaccard no more than 0.02. Those are our candidate gaps.\" The tagger output is attached. What are the pairs?"),
    ("the full anthology, never in the same paper", "acl-full", 80, "0.7", "0",
     "Looking at the attached file, our concept extraction over the whole ACL Anthology: which pairs of concepts with at least 80 papers each and embedding cosine of at least 0.7 have never once appeared in the same paper?"),
    ("the full anthology, rarer concepts", "acl-full", 20, "0.8", "0.005",
     "Could you go through the attached tagger output and pull out the research gaps? I'd count a concept once it's in 20 or more papers, call two concepts close at cosine 0.8 and up, and count them as rarely studied together when the Jaccard of their papers is 0.005 or lower."),
]

for number, (what, corpus, min_papers, cosine, jaccard, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    raw = json.loads((SUBMISSION / f"src/plugin/data/{corpus}.json").read_text(encoding="utf-8"))
    folder = TASK / f"use-cases/files/{case}"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "concepts.jsonl", "w", encoding="utf-8") as out:
        for concept in raw["concepts"]:
            out.write(json.dumps({"concept": concept["name"], "embedding": concept["embedding"], "papers": [raw["paper_ids"][i] for i in concept["papers"]]}) + "\n")
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {"concepts.jsonl": f"use-cases/files/{case}/concepts.jsonl"}}, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of concept-gap-detection: {what}, at least {min_papers} papers, cosine {cosine}, Jaccard {jaccard}."""

from gaps import CASES, answer, check_answer

CONCEPTS = CASES / "files/{case}/concepts.jsonl"
SETTINGS = ({min_papers}, "{cosine}", "{jaccard}")
EXPECTED = answer(CONCEPTS, *SETTINGS)


def check(run):
    return check_answer(run, CONCEPTS, *SETTINGS)
''', encoding="utf-8")
    print(case, (folder / "concepts.jsonl").stat().st_size, answer(folder / "concepts.jsonl", min_papers, cosine, jaccard))


def plain(name):
    return " " + " ".join(name.lower().replace("-", " ").split()) + " "


def wrong(path, min_papers, cosine, jaccard, *, keep_nested=False, no_stemming=False, strict=False, more_than=False):
    """The gaps as a plausible misreading finds them."""
    cosine, jaccard = Fraction(cosine), Fraction(jaccard)
    chosen = [c for c in load(path) if (len(c[2]) > min_papers if more_than else len(c[2]) >= min_papers)]
    found = []
    for x, (a, u, pa) in enumerate(chosen):
        for b, v, pb in chosen[x + 1:]:
            dot = sum(p * q for p, q in zip(u, v))
            nu, nv = sum(p * p for p in u), sum(q * q for q in v)
            if dot < 0 or dot * dot < cosine * cosine * nu * nv or (strict and dot * dot == cosine * cosine * nu * nv):
                continue
            if not keep_nested and ((plain(a) in plain(b) or plain(b) in plain(a)) if no_stemming else nested(a, b)):
                continue
            inter = len(pa & pb)
            union = len(pa | pb)
            if Fraction(inter, union) < jaccard or (not strict and Fraction(inter, union) == jaccard):
                found.append(f"{min(a, b)} | {max(a, b)}")
    return sorted(found) or ["none"]


for mistake in ("keep_nested", "no_stemming", "strict", "more_than"):
    changed = [f"{n:03d}" for n, (_, _, m, c, j, _) in enumerate(CASES, 1)
               if wrong(TASK / f"use-cases/files/{n:03d}/concepts.jsonl", m, c, j, **{mistake: True}) != answer(TASK / f"use-cases/files/{n:03d}/concepts.jsonl", m, c, j)]
    print(f"{mistake} changes cases {changed}")
