"""Writes each case's tagger output and taxonomy from the student's ACL corpus (acl-full.json), its use case and
verifier, and checks that no case is degenerate.

python3 gen.py <task folder> <submission folder>
"""

import csv
import json
import random
import sys
from pathlib import Path

task, submission = (Path(arg).resolve() for arg in sys.argv[1:3])
sys.path.insert(0, str(task / "verifiers"))
import cooccur  # noqa: E402
from cooccur import FILES, answer, tagged  # noqa: E402

raw = json.loads((submission / "src/plugin/data/acl-full.json").read_text())
K = raw["keywords"]
broader = {j: K[i] for i, j in raw["excluded_pairs"]}
papers = raw["papers"]


def write_taxonomy(path, nested=True):
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["concept", "broader"])
        writer.writerows([name, broader.get(n, "") if nested else ""] for n, name in enumerate(K))


def write_papers(case, name, chosen, repeat=0):
    """The tagger's CSV for ``chosen``; ``repeat`` papers list one of their concepts a second time, as the tagger
    does when it finds a concept in both the title and the abstract."""
    rng = random.Random(case)
    doubled = set(rng.sample(range(len(chosen)), repeat)) if repeat else set()
    with (FILES / case / name).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["paper_id", "year", "concepts"])
        for n, paper in enumerate(chosen):
            concepts = [K[i] for i in paper["concepts"]]
            if n in doubled and concepts:
                concepts.insert(rng.randrange(len(concepts) + 1), rng.choice(concepts))
            writer.writerow([paper["id"], paper["year"], "; ".join(concepts)])


def venue(prefix):
    return [p for p in papers if p["id"].startswith(prefix)]


# Each case: (tagger output, its papers, papers repeating a concept, first year asked about, threshold, prompt).
CASES = {
    "001": ("lrec2020_concepts.csv", venue("2020.lrec-1."), 0, 0, 4,
            "I'm doing a co-word analysis of LREC 2020 for a workshop paper. Our concept tagger's output for the"
            " proceedings is lrec2020_concepts.csv and the taxonomy it tags with is taxonomy.csv. Which concept pairs"
            " show up together in at least 4 papers?"),
    "002": ("emnlp2023_concepts.csv", venue("2023.emnlp-main."), 120, 0, 9,
            "Could you find the concept pairs that co-occur in 9 or more EMNLP 2023 main-conference papers? The tagged"
            " papers are in emnlp2023_concepts.csv, and taxonomy.csv is the concept list the tagger uses."),
    "003": ("amta_concepts.csv", [p for p in papers if ".amta-" in p["id"]], 0, 0, 13,
            "my advisor thinks some pair of topics shows up together in at least 13 of the AMTA papers. amta_concepts.csv"
            " has every AMTA paper we've tagged, taxonomy.csv is our taxonomy. is that right, and which pairs?"),
    "004": ("acl_anthology_concepts.csv", papers, 0, 2023, 150,
            "We ran the tagger over the whole ACL Anthology from 2016 on, it's all in acl_anthology_concepts.csv"
            " (taxonomy.csv is the concept list). For the trends slide I only care about papers from 2023 and 2024."
            " Which pairs of concepts appear together in at least 150 of those papers?"),
}
for case, (name, chosen, repeat, since, threshold, prompt) in CASES.items():
    (FILES / case).mkdir(parents=True, exist_ok=True)
    write_taxonomy(FILES / case / "taxonomy.csv")
    write_papers(case, name, chosen, repeat)
    files = {n: f"use-cases/files/{case}/{n}" for n in [name, "taxonomy.csv"]}
    (task / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    year = f", {since}" if since else ""
    note = f" from {since} on" if since else ""
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of concept-cooccurrence-query: {name}{note}, pairs in at least {threshold} papers."""\n\n'
        "from cooccur import answer, check_answer, tagged\n\n"
        f"# The papers asked about and the threshold, as the prompt states them.\n"
        f'EXPECTED = answer("{case}", tagged("{case}", "{name}"{year}), {threshold})\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")

(FILES / "005").mkdir(parents=True, exist_ok=True)
write_taxonomy(FILES / "005" / "taxonomy.csv")
PROMPT5 = (
    "For my lit review I tagged the eight papers from our reading group with the lab's taxonomy (attached). The first"
    " is tagged machine translation, neural machine translation and low-resource languages. The second neural machine"
    " translation, low-resource languages and data augmentation. The third machine translation, neural machine"
    " translation and data augmentation. The fourth low-resource languages, data augmentation and neural machine"
    " translation. The fifth sentiment analysis and low-resource languages. The sixth machine translation, neural"
    " machine translation and human evaluation. The seventh sentiment analysis, data augmentation and low-resource"
    " languages. And the eighth human evaluation and machine translation. Which pairs of concepts come up together in"
    " at least three of them?"
)
(task / "use-cases/005.json").write_text(json.dumps({"prompt": PROMPT5, "verifier": "verifiers/verifier_005.py", "files": {"taxonomy.csv": "use-cases/files/005/taxonomy.csv"}}, indent=2) + "\n")
import verifier_005  # noqa: E402

inputs = {case: (tagged(case, name, since), threshold) for case, (name, _, _, since, threshold, _) in CASES.items()}
inputs["005"] = (verifier_005.PAPERS, verifier_005.MIN_COUNT)
expected = {case: answer(case, *inputs[case]) for case in inputs}
for case, lines in expected.items():
    print(case, lines)

# No case is degenerate: each plausible mistake changes some case's answer.
saved_load = cooccur.load


def keep_nested(found, taxonomy):
    plain = taxonomy.with_name("plain.csv")
    write_taxonomy(plain, nested=False)
    try:
        return saved_load(found, plain)
    finally:
        plain.unlink()


def count_repeats(found, taxonomy):
    corpus = saved_load(found, taxonomy)
    counts = dict(corpus.pair_counts)
    index = {name: i for i, name in enumerate(corpus.concepts)}
    for paper in found:
        for name in {n for n in paper if paper.count(n) > 1}:
            for other in set(paper) - {name}:
                pair = tuple(sorted((index[name], index[other])))
                if pair in counts:
                    counts[pair] += paper.count(name) - 1
    return cooccur.Corpus(corpus.concepts, corpus.papers, counts)


for label, load in {"nested pairs kept": keep_nested, "a repeated concept counted twice": count_repeats}.items():
    cooccur.load = load
    flipped = [case for case in inputs if answer(case, *inputs[case]) != expected[case]]
    cooccur.load = saved_load
    assert flipped, label
    print(f"{label}: changes cases {flipped}")
flipped = [case for case in inputs if answer(case, inputs[case][0], inputs[case][1] + 1) != expected[case]]
assert flipped
print("more than, not at least, the threshold: changes cases", flipped)
assert answer("004", tagged("004", CASES["004"][0]), 150) != expected["004"]
print("years before 2023 kept: changes case 004")
