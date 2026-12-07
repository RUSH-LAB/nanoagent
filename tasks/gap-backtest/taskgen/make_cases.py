"""Writes gap-backtest's five cases: each starts with concepts.jsonl, a concept tagger's output over ACL Anthology
papers, and papers.csv, each paper's year (the student's bundled acl-full corpus). Checks that every case's answer is
the student's exact_emerged_gaps and that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder> <the student's submission folder>
"""
import csv
import json
import shutil
import sys
from fractions import Fraction
from pathlib import Path

TASK, SUB = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(TASK / "verifiers")]
from backtest import answer, load  # noqa: E402
from rule import nested  # noqa: E402

sys.path[:0] = [str(SUB / "src"), str(SUB)]
from contract import Dataset, EmergedInput  # noqa: E402
from plugin.exact import exact_emerged_gaps  # noqa: E402

# (what, cutoff, min papers, cosine, Jaccard, min growth, prompt)
CASES = [
    ("cutoff 2019, growth 5", 2019, 20, "0.7", "0.01", 5,
     "I'm trying to show that our gap finder would have predicted where the field went. Our tagger output and the paper years are attached. Looking only at papers up to 2019, take concept pairs with at least 20 papers each, cosine of 0.7 or more and a Jaccard of 0.01 or less. How many such gaps were there, and which of them then got written about together in at least 5 papers afterwards?"),
    ("cutoff 2020, growth 6", 2020, 20, "0.8", "0.01", 6,
     "Backtest for the workshop paper: research gaps as of the end of 2020 (each concept in at least 20 papers by then, embedding cosine at least 0.8, Jaccard at most 0.01), then which ones closed afterwards, meaning at least 6 papers since that mention both. The tagger output and the paper years are attached."),
    ("cutoff at the last year", 2024, 20, "0.8", "0.01", 3,
     "Using everything in the attached tagger output and paper years up to and including 2024, how many gaps are there with at least 20 papers per concept, cosine 0.8 or above and Jaccard no more than 0.01, and have any of them already been studied together in 3 or more papers since?"),
    ("cutoff 2019, nothing grows enough", 2019, 10, "0.8", "0.02", 10,
     "My advisor asked: \"Of the gaps that existed in 2019, concepts with 10 or more papers, cosine 0.8 or more, overlap Jaccard 0.02 or under, did any become a real topic afterwards, say 10 or more joint papers?\" The tagger output and the paper years are in the folder. Can you check?"),
    ("cutoff 2018, every gap grows", 2018, 20, "0.7", "0.02", 3,
     "Quick backtest please. Cutoff 2018, at least 20 papers per concept by then, cosine 0.7 or more, Jaccard 0.02 or less. How many gaps, and which went on to share at least 3 papers later? Tagger output and paper years attached."),
]

raw = json.loads((SUB / "src/plugin/data/acl-full.json").read_text(encoding="utf-8"))
for number, (what, cutoff, min_papers, cosine, jaccard, growth, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    folder = TASK / f"use-cases/files/{case}"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "concepts.jsonl", "w", encoding="utf-8") as out:
        for concept in raw["concepts"]:
            out.write(json.dumps({"concept": concept["name"], "embedding": concept["embedding"], "papers": [raw["paper_ids"][i] for i in concept["papers"]]}) + "\n")
    with open(folder / "papers.csv", "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["paper_id", "year"])
        writer.writerows(zip(raw["paper_ids"], raw["paper_years"]))
    settings = (cutoff, min_papers, cosine, jaccard, growth)
    expected = answer(folder, *settings)
    key = exact_emerged_gaps(EmergedInput(dataset=Dataset("acl-full"), cutoff_year=cutoff, min_papers=min_papers, threshold=cosine, max_jaccard=jaccard if jaccard != "0" else "0.001", min_growth=growth), None)
    assert expected == [f"Gaps: {len(key.gaps)}", *([f"{p.a} | {p.b}" for p in key.emerged] or ["none"])], (case, expected, key)
    files = {name: f"use-cases/files/{case}/{name}" for name in ("concepts.jsonl", "papers.csv")}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of gap-backtest: {what}; at least {min_papers} papers, cosine {cosine}, Jaccard {jaccard}."""

from backtest import CASES, answer, check_answer

FOLDER = CASES / "files/{case}"
SETTINGS = {settings!r}
EXPECTED = answer(FOLDER, *SETTINGS)


def check(run):
    return check_answer(run, FOLDER, *SETTINGS)
''', encoding="utf-8")
    print(case, expected)


def wrong(folder, cutoff, min_papers, cosine, jaccard, growth, *, before_excludes_cutoff=False, all_years_frequency=False,
          after_includes_cutoff=False, strict_growth=False, keep_nested=False):
    concepts, years = load(folder)
    cosine, jaccard = Fraction(cosine), Fraction(jaccard)
    end = cutoff - 1 if before_excludes_cutoff else cutoff
    before = [{p for p in papers if years[p] <= end} for _, _, papers in concepts]
    count, grown = 0, []
    for i, (a, u, pa) in enumerate(concepts):
        for j in range(i + 1, len(concepts)):
            b, v, pb = concepts[j]
            dot = sum(x * y for x, y in zip(u, v))
            if dot < 0 or dot * dot < cosine * cosine * sum(x * x for x in u) * sum(y * y for y in v):
                continue
            if not keep_nested and nested(a, b):
                continue
            sizes = (len(pa), len(pb)) if all_years_frequency else (len(before[i]), len(before[j]))
            if min(sizes) < min_papers:
                continue
            inter = len(before[i] & before[j])
            union = len(before[i] | before[j])
            if not union or Fraction(inter, union) > jaccard:
                continue
            count += 1
            start = cutoff if after_includes_cutoff else cutoff + 1
            later = len({p for p in pa & pb if years[p] >= start})
            if later > growth if strict_growth else later >= growth:
                grown.append(f"{min(a, b)} | {max(a, b)}")
    return [f"Gaps: {count}", *(sorted(grown) or ["none"])]


for mistake in ("before_excludes_cutoff", "all_years_frequency", "after_includes_cutoff", "strict_growth", "keep_nested"):
    changed = [f"{n:03d}" for n, (_, *settings, _) in enumerate(CASES, 1)
               if wrong(TASK / f"use-cases/files/{n:03d}", *settings, **{mistake: True}) != answer(TASK / f"use-cases/files/{n:03d}", *settings)]
    print(f"{mistake} changes cases {changed}")
    assert changed, mistake
