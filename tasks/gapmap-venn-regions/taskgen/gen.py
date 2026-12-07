"""Builds tasks/gapmap-venn-regions from the student's datasets and suggested queries. Run from the worktree:
python3 gen.py

Copies the student's verifier/rules.py unchanged and venn.py beside it, writes each case's reading list as the
researcher keeps it (papers.csv: the paper, for the arXiv list its title, and its tags), the use cases and verifiers,
checks each EXPECTED against the student's rules on the student's own data, and checks that every plausible mistake
changes some case's answer."""

import csv
import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/gapmap-venn-regions"
OUT = Path.cwd() / "tasks/gapmap-venn-regions"
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
shutil.copy(HERE / "venn.py", OUT / "verifiers/venn.py")
sys.path.insert(0, str(OUT / "verifiers"))
import rules  # noqa: E402
import venn  # noqa: E402

TITLES = {
    "1810.04805": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
    "1910.10683": "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer",
    "2004.04906": "Dense Passage Retrieval for Open-Domain Question Answering",
    "2005.11401": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
    "2005.14165": "Language Models are Few-Shot Learners",
    "2009.01325": "Learning to summarize from human feedback",
    "2109.01652": "Finetuned Language Models Are Zero-Shot Learners",
    "2201.11903": "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
    "2203.02155": "Training language models to follow instructions with human feedback",
    "2205.11916": "Large Language Models are Zero-Shot Reasoners",
    "2208.03299": "Atlas: Few-shot Learning with Retrieval Augmented Language Models",
    "2210.03629": "ReAct: Synergizing Reasoning and Acting in Language Models",
    "2302.04761": "Toolformer: Language Models Can Teach Themselves to Use Tools",
    "2305.18290": "Direct Preference Optimization: Your Language Model is Secretly a Reward Model",
}
CASES = {
    "001": ("small", ("nlp", "speech", "deep learning"),
            "I keep my course reading list in a spreadsheet with a few tags on each paper, attached. For my lit review figure I want "
            "a three-circle Venn diagram of nlp, speech and deep learning, in that order. Which papers go in which part?"),
    "002": ("standard", ("large language model", "question answering", "retrieval augmented generation"),
            "Here's the tagged paper list for our survey. I'm drawing a Venn diagram with circles for large "
            "language model, question answering and retrieval augmented generation. Can you tell me which papers land "
            "in each of the seven regions?"),
    "003": ("standard", ("instruction tuning", "reinforcement learning", "large language model"),
            "Using our survey's paper list, attached, where does each paper fall in a Venn diagram of instruction tuning, "
            "reinforcement learning and large language model? I want to see where the gaps are."),
    "004": ("edge-cases", ("large language model", "retrieval", "reasoning"),
            "Our reading group tagged its papers in the attached list. Please sort the papers into a Venn diagram of large language model, retrieval and reasoning."),
    "005": ("edge-cases", ("llm", "transformer", "quantum computing"),
            "From the reading group's attached paper list, I need the Venn diagram regions for llm, transformer and quantum "
            "computing. I suspect nobody has touched quantum computing yet."),
}

VERIFIER = '''"""Use case {n} of gapmap-venn-regions: the student's dataset {dataset}."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = {query!r}
EXPECTED = solve("{n}", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
'''

for n, (dataset, query, prompt) in CASES.items():
    data = json.loads((SUB / f"src/plugin/data/{dataset}/papers.json").read_text(encoding="utf-8"))
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "papers.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        titled = dataset == "standard"
        writer.writerow(["Paper", "Title", "Tags"] if titled else ["Paper", "Tags"])
        for paper in data["papers"]:
            tags = "; ".join(paper["concepts"])
            writer.writerow([paper["paper_id"], TITLES[paper["paper_id"]], tags] if titled else [paper["paper_id"], tags])
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, dataset=dataset, query=query), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"papers.csv": f"use-cases/files/{n}/papers.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    assert venn.papers(n) == data["papers"], n
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer.
def placed(n, has, order=lambda ids: sorted(ids), query=None):
    a, b, c = query or CASES[n][1]
    found = {name: [] for name in rules.REGIONS}
    for paper in venn.papers(n):
        region = rules.REGION_OF.get((has(a, paper), has(b, paper), has(c, paper)))
        if region:
            found[region].append(paper["paper_id"])
    labels = venn.solve(n, a, b, c)
    return [f"{label.split(':')[0]}: {', '.join(order(found[name])) or 'none'}" for label, name in zip(labels, rules.REGIONS)]


def exact(concept, paper):
    return concept in paper["concepts"]


MISTAKES = {
    "a tag matched inside a longer tag": lambda n: placed(n, lambda c, p: any(c in t for t in p["concepts"])),
    "a tag matched loosely (singular, plural, the same words)": lambda n: placed(
        n, lambda c, p: any(c.rstrip("s") == t.rstrip("s") or c in t or t in c for t in p["concepts"])),
    "ids in numeric order": lambda n: placed(n, exact, order=lambda ids: sorted(ids, key=lambda i: (len(i), i))),
    "the three tags taken in alphabetical order": lambda n: placed(n, exact, query=tuple(sorted(CASES[n][1]))),
}
for mistake, guess in MISTAKES.items():
    cases = [n for n in CASES if guess(n) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {cases}")
    assert cases, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
