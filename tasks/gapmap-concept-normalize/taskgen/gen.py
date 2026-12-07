"""Writes each case's screening export and synonym list, its use case and verifier, and checks that no case is
degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import rules  # noqa: E402
from concepts import FILES, cleaned  # noqa: E402

TEAM = {
    "bias": "bias", "business processes": "business process", "classes": "class", "corpus linguistics": "corpus linguistics",
    "cv": "computer vision", "llm": "large language model", "ml": "machine learning", "news": "news",
    "nlp": "natural language processing", "qa": "question answering", "rl": "reinforcement learning",
}
ARXIV = {
    "cot": "chain of thought", "llm": "large language model", "neural machine translation": "machine translation",
    "news": "news", "nli": "natural language inference", "nmt": "neural machine translation",
    "plm": "pretrained language model", "rag": "retrieval augmented generation",
    "rlhf": "reinforcement learning from human feedback", "textual entailment": "natural language inference",
    "transformers": "transformer", "word2vec": "word embedding",
}
EDGE = {
    "bias": "bias", "decoder only transformer": "decoder only model", "gan": "generative adversarial network",
    "generative pretrained transformer": "decoder only transformer", "gpt": "generative pretrained transformer",
    "llm": "large language model", "neural machine translation": "machine translation", "news": "news",
    "nmt": "neural machine translation", "qa": "question answering", "word vectors": "word embeddings",
}
# Each case: (export file, [(study id, year, keywords)], synonyms, merge plurals, output file, prompt)
CASES = {
    "001": ("screening_export.csv", [
        ("S1", 2021, ["NLP", "Natural Language Processing", "Machine Translation", "Evaluation", "Datasets"]),
        ("S2", 2022, ["ML", "Machine Learning", "Deep Learning", "Neural Networks", "Optimization"]),
        ("S3", 2023, ["LLM", "Large Language Model", "Prompting", "Text Generation", "Benchmarks"]),
        ("S4", 2020, ["CV", "Computer Vision", "Image Classification", "Object Detection", "Datasets"]),
        ("S5", 2019, ["RL", "Reinforcement Learning", "Reward Models", "Policy Gradient", "Exploration"]),
        ("S6", 2022, ["QA", "Question Answering", "Reading Comprehension", "News", "Benchmarks"]),
        ("S7", 2024, ["Large Language Models", "LLMs", "Summarization", "Hallucination", "Evaluation"]),
        ("S8", 2021, ["Text Classification", "Topic Models", "Clustering", "Embeddings", "Evaluation"]),
        ("S9", 2023, ["Question-Answering", "Retrieval", "Large language models"]),
        ("S10", 2024, ["Computer Vision", "Vision/Language", "Datasets"]),
        ("S11", 2022, ["Machine_Learning", "Fairness", "Bias"]),
        ("S12", 2020, ["Speech Recognition", "ASR", "Low-Resource Languages"]),
    ], TEAM, True, "concepts.csv",
        "Here's the screening export for our evidence gap map and the team's synonym list."
        " Can you turn the author keywords into clean concepts the usual way, merging plurals, and save it as"
        " concepts.csv?"),
    "002": ("included_papers.csv", [
        ("2305.14314", 2023, ["LLMs", "Instruction Tuning", "RLHF"]),
        ("2201.11903", 2022, ["CoT", "Reasoning", "Large Language Model"]),
        ("2005.11401", 2020, ["RAG", "Dense Retrieval", "Open-Domain QA"]),
        ("1810.04805", 2018, ["BERT", "PLMs", "Transformers"]),
        ("1706.03762", 2017, ["NMT", "Self-Attention", "Machine Translation"]),
        ("1301.3781", 2013, ["word2vec", "Word Embeddings", "Distributional Semantics"]),
        ("1508.05326", 2015, ["NLI", "Textual Entailment", "Datasets"]),
        ("1907.11692", 2019, ["Sentiment Analysis", "News", "Social Media"]),
    ], ARXIV, False, "paper_concepts.csv",
        "Could you clean up the keywords in the attached export of included papers with our synonym list? This map keeps plurals as the"
        " authors wrote them, so don't merge those. Save the result as paper_concepts.csv."),
    "003": ("batch3_export.csv", [
        ("E1", 2023, ["Large-Language Model", "large language model", "LARGE_LANGUAGE/MODEL", "LLMs"]),
        ("E2", 2021, []),
        ("E3", 2022, ["GANs", "Nets", "Gas"]),
        ("E4", 2020, ["NMT", "GPT"]),
        ("E5", 2024, ["News", "Bias", "Gender Stereotypes"]),
        ("E6", 2019, ["Sentiment Analysis", "Parallel Corpus", "Word Class", "Case Studies", "Ties"]),
        ("E7", 2022, ["Q&A", "Word Vectors", "Word Embeddings", "Graphs Neural Network"]),
        ("E8", 2023, ["Generative Pretrained Transformer", "Decoder-Only Transformers", "Libraries"]),
    ], EDGE, True, "concepts.csv",
        "batch3_export.csv is the third screening batch. Same as before please: synonyms from synonyms.csv, plurals"
        " merged, cleaned concepts into concepts.csv. Heads up that a couple of studies came through with weird"
        " keyword formatting."),
    "004": ("export_week14.csv", [
        ("R-101", 2021, ["Reinforcement Learning", "RL", "Policies", "Rewards"]),
        ("R-102", 2022, ["Process Mining", "Business Processes", "Logs"]),
        ("R-103", 2020, ["Graph Analysis", "Graphs", "Diagnosis"]),
        ("R-104", 2023, ["Stories", "Story Generation", "LLM"]),
        ("R-105", 2024, ["Bus Networks", "Gas Pipelines", "Utilities"]),
        ("R-106", 2019, ["Cities", "Ties", "Pies"]),
        ("R-107", 2022, ["Status Reports", "Campus", "Corpus Linguistics"]),
        ("R-108", 2021, ["NLP", "Natural-Language Processing", "Classes"]),
    ], TEAM, True, "concepts_week14.csv",
        "Forwarding from Maya: \"Week 14 export attached. Can someone run the concept cleaning on"
        " it with the team synonyms and plural merging and drop it in concepts_week14.csv?\" I've put synonyms.csv"
        " next to it."),
}
for case, (export, studies, aliases, plurals, output, prompt) in CASES.items():
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / export).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["study_id", "year", "author_keywords"])
        writer.writerows([sid, year, "; ".join(kws)] for sid, year, kws in studies)
    entries = sorted(aliases.items())
    assert rules.alias_problem(entries) is None
    with (folder / "synonyms.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["term", "canonical"])
        writer.writerows(entries)
    files = {n: f"use-cases/files/{case}/{n}" for n in [export, "synonyms.csv"]}
    (task / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of gapmap-concept-normalize: {export}, plurals {"merged" if plurals else "kept"}."""\n\n'
        "from concepts import check_file, cleaned, exported, synonyms\n\n"
        f"# Whether the prompt asks for plurals to be merged, and the file it asks for.\n"
        f'EXPECTED = {{"{output}": cleaned(exported("{case}", "{export}"), synonyms("{case}"), {plurals})}}\n\n\n'
        "def check(run):\n    return check_file(run, EXPECTED)\n")

FIVE = [
    {"paper_id": "1", "keywords": ["Knowledge Graphs", "KGs", "Entity Linking"]},
    {"paper_id": "2", "keywords": ["Knowledge Graph", "Question Answering", "Analyses"]},
    {"paper_id": "3", "keywords": ["Entity-Linking", "Biases", "Classes"]},
]
FIVE_ALIASES = {"analyses": "analysis", "biases": "bias", "classes": "class", "kg": "knowledge graph"}
(FILES / "005").mkdir(parents=True, exist_ok=True)
with (FILES / "005" / "synonyms.csv").open("w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["term", "canonical"])
    writer.writerows(sorted(FIVE_ALIASES.items()))
PROMPT5 = ("Only three papers came in this week so I'll just type them out. Paper 1 has the keywords Knowledge Graphs,"
           " KGs and Entity Linking. Paper 2 has Knowledge Graph, Question Answering and Analyses. Paper 3 has"
           " Entity-Linking, Biases and Classes. Our synonym list is attached. Plurals merged as usual, and save it as"
           " concepts.csv please.")
(task / "use-cases/005.json").write_text(json.dumps({"prompt": PROMPT5, "verifier": "verifiers/verifier_005.py", "files": {"synonyms.csv": "use-cases/files/005/synonyms.csv"}}, indent=2) + "\n")
(task / "verifiers/verifier_005.py").write_text(
    '"""Use case 005 of gapmap-concept-normalize: three papers told in the prompt, plurals merged."""\n\n'
    "from concepts import check_file, cleaned, synonyms\n\n"
    "# The papers and their keywords, as the prompt tells them.\nPAPERS = [\n"
    + "".join(f"    {json.dumps(p)},\n" for p in FIVE) + "]\n"
    'EXPECTED = {"concepts.csv": cleaned(PAPERS, synonyms("005"), True)}\n\n\n'
    "def check(run):\n    return check_file(run, EXPECTED)\n")

# Print and check: no case is degenerate.
inputs = {}
for case, (export, studies, aliases, plurals, output, _) in CASES.items():
    inputs[case] = ([{"paper_id": s, "keywords": k} for s, _, k in studies], aliases, plurals)
inputs["005"] = (FIVE, FIVE_ALIASES, True)
for case, args in inputs.items():
    print(case, cleaned(*args))


def flipped(label, change):
    found = [case for case, args in inputs.items() if change(*args) != cleaned(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


def with_rules(**patched):
    def run(papers, aliases, plurals):
        saved = {name: getattr(rules, name) for name in patched}
        for name, value in patched.items():
            setattr(rules, name, value)
        try:
            return cleaned(papers, aliases, plurals)
        finally:
            for name, value in saved.items():
                setattr(rules, name, value)
    return run


def one_step(form, aliases):
    return (aliases[form], True) if form in aliases else (form, False)


def naive_singular(word):
    return word[:-1] if word.endswith("s") else word


flipped("plurals setting ignored", lambda p, a, s: cleaned(p, a, not s))
flipped("alias chains followed one step only", with_rules(resolve=one_step))
flipped("naive plural stripping (every final s)", with_rules(singular=naive_singular))
saved_canonical = rules.canonical


def plurals_after_alias(keyword, aliases, strip_plurals):
    form = rules.normalize(keyword)
    if not form:
        return None
    final, _ = rules.resolve(form, aliases)
    if not strip_plurals:
        return final
    head, _, last = final.rpartition(" ")
    return f"{head} {rules.singular(last)}" if head else rules.singular(last)


flipped("plurals stripped from aliased and protected forms too", with_rules(canonical=plurals_after_alias))
ids = [p["paper_id"] for p in inputs["001"][0]]
assert sorted(ids) != sorted(ids, key=lambda i: int(i[1:]))
print("studies sorted by number, not character order: changes case 001")
