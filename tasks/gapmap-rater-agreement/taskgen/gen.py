"""Writes each case's ratings.csv from the student's tables (src/plugin/data/<dataset>/ratings.json) and checks that
every plausible misreading changes some case's answer. Run from the repo root."""

import csv
import json
import math
import sys
from pathlib import Path

TASK = Path("tasks/gapmap-rater-agreement")
DATA = Path("submissions/gapmap-rater-agreement/src/plugin/data")
sys.path.insert(0, str(TASK / "verifiers"))
import rules  # noqa: E402
from sheet import answer, gaps  # noqa: E402

# case: (the student's dataset, the raters the prompt counts)
CASES = {"001": ("small", ["R1", "R2", "R3"]), "002": ("standard", ["R1", "R2", "R3"]),
         "003": ("edge-cases", ["R1", "R2", "R3", "R4"]), "004": ("obvious-gaps", ["R1", "R2", "R3"]),
         "005": ("pilot", ["R2", "R5"])}


def table(labels, raters, rows):
    """rows: (gap id, concept a, concept b, one label or None per rater)."""
    return {"labels": labels, "raters": raters,
            "gaps": [{"gap_id": gap, "pair": [a, b], "ratings": {r: x for r, x in zip(raters, marks) if x}}
                     for gap, a, b, *marks in rows]}


N, P, X = "novel", "partly_novel", "not_novel"
OWN = {
    # every vote on the complete gaps is not_novel, so there is no kappa; the gaps R3 skipped split the others
    "obvious-gaps": table([N, X], ["R1", "R2", "R3"], [
        ("G01", "bert", "text classification", X, X, X), ("G02", "word2vec", "document similarity", X, X, X),
        ("G03", "lstm", "speech recognition", X, X, X), ("G04", "neural ode", "legal reasoning", N, X, None),
        ("G05", "cnn", "image captioning", X, X, X), ("G06", "graph attention", "archival records", N, None, None),
        ("G07", "gpt", "question answering", X, X, X)]),
    # a two-rater pilot: R1, R3 and R4 rated too but are not counted; R5 skipped two gaps
    "pilot": table([N, P, X], ["R1", "R2", "R3", "R4", "R5"], [
        ("G01", "retrieval augmentation", "clinical notes", N, N, P, N, N),
        ("G02", "knowledge distillation", "low-resource asr", P, P, P, N, N),
        ("G03", "contrastive learning", "code search", X, X, X, X, X),
        ("G04", "diffusion model", "molecule design", N, P, N, N, P),
        ("G05", "prompt tuning", "tabular data", P, N, P, P, None),
        ("G06", "sparse attention", "genomics", N, N, N, N, N),
        ("G07", "active learning", "content moderation", X, P, X, X, X),
        ("G08", "federated learning", "keyboard prediction", X, X, X, X, X),
        ("G09", "mixture of experts", "machine translation", P, X, P, P, None),
        ("G10", "causal inference", "recommender systems", N, P, N, N, X),
        ("G11", "state space model", "music generation", N, N, N, P, N),
        ("G12", "self-training", "named entity recognition", X, N, X, X, X)]),
}


def misread(name, labels, gaps, selected):
    """rules.agreement with one rule misread, as the answer's lines."""
    if name == "every rater counted":
        selected = sorted({r for g in gaps for r in g["ratings"]})
    result = rules.agreement(labels, gaps, selected)
    if name == "incomplete gaps counted":
        padded = [g for g in gaps if any(r in g["ratings"] for r in selected)]
        n = len(selected)
        rows = [rules.counts(g, labels, selected) for g in padded]
        big_m = sum(sum(row) for row in rows)
        s = sum(c * c for row in rows for c in row)
        totals = [sum(row[i] for row in rows) for i in range(len(labels))]
        t = sum(x * x for x in totals)
        den = (n - 1) * (big_m * big_m - t)
        num = big_m * (s - big_m) - (n - 1) * t
        g = math.gcd(num, den) or 1
        result["complete_gaps"] = len(padded)
        result["label_totals"] = [{"label": lab, "votes": x} for lab, x in zip(labels, totals)]
        result["kappa"] = None if den == 0 else {"numerator": num // g, "denominator": den // g}
    for gap, row in zip(sorted(gaps, key=lambda g: g["gap_id"]), result["gaps"]):
        found = rules.counts(gap, labels, selected)
        if name == "tie broken by label order" and row["majority"] is None and max(found) > 0:
            row["majority"] = labels[found.index(max(found))]
        if name == "unanimous without every rater" and max(found) == sum(found) > 0:
            row["unanimous"] = True
    kappa = result["kappa"]
    lines = [f"Complete gaps: {result['complete_gaps']}",
             "Votes: " + ", ".join(f"{x['label']} {x['votes']}" for x in result["label_totals"]),
             "Kappa: " + ("none" if kappa is None else f"{kappa['numerator']}/{kappa['denominator']}")]
    return lines + [f"{g['gap_id']}: {g['majority'] or 'none'}" + (", unanimous" if g["unanimous"] else "")
                    for g in result["gaps"]]


MISTAKES = ["every rater counted", "incomplete gaps counted", "tie broken by label order",
            "unanimous without every rater"]
caught = {m: [] for m in MISTAKES}
for case, (dataset, selected) in CASES.items():
    table = OWN.get(dataset) or json.loads((DATA / dataset / "ratings.json").read_text(encoding="utf-8"))
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "ratings.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["gap_id", "concept_a", "concept_b", *table["raters"]])
        for gap in table["gaps"]:
            out.writerow([gap["gap_id"], *gap["pair"], *(gap["ratings"].get(r, "") for r in table["raters"])])
    right = answer(case, table["labels"], selected)
    print(case, dataset, selected, table["labels"], *right, sep="\n  ")
    for m in MISTAKES:
        if misread(m, table["labels"], gaps(case), selected) != right:
            caught[m].append(case)
print(caught)
