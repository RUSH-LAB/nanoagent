"""Build tfidf-keyword-extract: the student's rule.py (tokens, stopwords, decimal scores, ranking) copied into verifiers/,
and per case a researcher's tagged reading-list export (a seeded subset of the student's acl-small ACL Anthology
papers, CSV: Anthology ID, Year, Topics, Abstract), the use case and a verifier holding the topic, years and k from the
message. An independent implementation with a switch per plausible mistake checks every verifier and that each
mistake changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import importlib
import io
import json
import math
import random
import re
import shutil
import sys
import unicodedata
from collections import Counter
from pathlib import Path

TASK = "tfidf-keyword-extract"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rule.py", OUT / "verifiers/rule.py")
data = json.loads((SUB / "src/plugin/data/acl-small.json").read_text(encoding="utf-8"))
CONCEPTS, PAPERS = data["concepts"], data["papers"]

# case: (seed, papers in the reading list, topic, first year, last year, k, prompt)
CASES = {
    "001": (11, 700, "question answering", 2018, 2019, 10,
            "I keep a tagged reading list of ACL papers and exported it, it's attached. For the related-work section I want the "
            "words that set our question answering papers apart from the rest of the list, over everything I have from 2018 "
            "and 2019. Can you give me the top 10 by TF-IDF?"),
    "002": (23, 650, "sentiment analysis", 2019, 2019, 8,
            "Attached is my lab's paper database export. Which 8 terms are most distinctive of the sentiment analysis papers "
            "published in 2019? Use TF-IDF the usual way, the rest of the database as background."),
    "003": (59, 600, "discourse parsing", 2019, 2019, 10,
            "Can you run the TF-IDF keyword extraction on my reading list (attached export)? Topic is discourse parsing, "
            "only the 2019 papers, and I'd like the top 10 terms."),
    "004": (41, 750, "text normalization", 2018, 2019, 6,
            "quick one: top 6 tf-idf keywords for the text normalization papers in my list, 2018 through 2019. export attached"),
    "005": (59, 550, "data augmentation", 2019, 2019, 15,
            "I'm writing a short survey on data augmentation and want its vocabulary. From the attached export of my reading "
            "list, what are the 15 highest TF-IDF terms of the data augmentation papers from 2019?"),
}

# Papers a case's list must hold, so that a rare mistake shows: D19-1235 says "does" twice (stopwords matched before
# stemming keep "doe"), and J19-2004 says "123" three times (digits kept).
MUST = {"003": [1399], "004": [1790]}
sys.path.insert(0, str(OUT / "verifiers"))
VERIFIER = '''"""Use case {n} of tfidf-keyword-extract: the {topic} papers of {first}-{last} in the attached reading list, top {k}."""

from keywords import check_terms, expected_lines

TOPIC = "{topic}"
FIRST_YEAR, LAST_YEAR, K = {first}, {last}, {k}
EXPECTED = expected_lines("{n}", TOPIC, FIRST_YEAR, LAST_YEAR, K)


def check(run):
    return check_terms(run, "{n}", TOPIC, FIRST_YEAR, LAST_YEAR, K)
'''
for old in (OUT / "use-cases").glob("files/*"):
    shutil.rmtree(old)
lists = {}
for n, (seed, size, topic, first, last, k, prompt) in CASES.items():
    chosen = sorted(set(random.Random(seed).sample(range(len(PAPERS)), size)) | set(MUST.get(n, ())))
    lists[n] = [PAPERS[i] for i in chosen]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Anthology ID", "Year", "Topics", "Abstract"])
    for paper in lists[n]:
        writer.writerow([paper["id"], paper["year"], "; ".join(CONCEPTS[i] for i in paper["concepts"]), paper["abstract"]])
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    (folder / "reading_list.csv").write_text(out.getvalue(), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"reading_list.csv": f"use-cases/files/{n}/reading_list.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, topic=topic, first=first, last=last, k=k), encoding="utf-8")

keywords = importlib.import_module("keywords")
STOP = importlib.import_module("rule").STOPWORDS


def answer(n, mistake=None):
    """The answer lines by an independent implementation; ``mistake`` switches one plausible error on."""
    _, _, topic, first, last, k, _ = CASES[n]

    def tokens(text):
        text = text.lower() if mistake == "no-nfkc" else unicodedata.normalize("NFKC", text).lower()
        out = []
        for token in re.sub(r"[^a-z0-9]", " ", text).split():
            if mistake == "stopwords-before-stem" and token in STOP:
                continue
            if mistake == "strip-every-s":
                token = token[:-1] if len(token) > 3 and token.endswith("s") else token
            elif mistake != "no-stem" and len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
                token = token[:-1]
            if len(token) < (4 if mistake == "min-four" else 3) or (token.isdigit() and mistake != "keep-digits"):
                continue
            if mistake != "stopwords-before-stem" and token in STOP:
                continue
            out.append(token)
        return out

    papers = lists[n]
    end = last - 1 if mistake == "exclusive-end" and last > first else last
    if mistake == "substring-topic":
        chosen = [p for p in papers if first <= p["year"] <= end and any(topic in CONCEPTS[i] for i in p["concepts"])]
    else:
        chosen = [p for p in papers if first <= p["year"] <= end and topic in [CONCEPTS[i] for i in p["concepts"]]]
    tf = Counter()
    for p in chosen:
        tf.update(set(tokens(p["abstract"])) if mistake == "tf-as-papers" else tokens(p["abstract"]))
    scope = chosen if mistake == "df-in-topic" else papers
    df = Counter(t for p in scope for t in set(tokens(p["abstract"])))
    score = {t: c * math.log(len(scope) / df[t]) for t, c in tf.items()}
    order = sorted(score, key=lambda t: (-score[t], t) if mistake != "ties-reversed" else (-score[t], [-ord(ch) for ch in t]))
    return [f"Papers: {len(chosen)}", "Terms: " + ", ".join(order[:k])]


for n in CASES:
    assert answer(n) == keywords.expected_lines(n, *CASES[n][2:6]), n
    print(n, CASES[n][2], keywords.expected_lines(n, *CASES[n][2:6]))
print("the independent implementation agrees with the student's rules on every case")
# Not checked, as no answer on this data can show them: a sub-topic tag always comes with its parent tag (so matching
# the topic as a substring of a tag selects the same papers), and NFKC changes only tokens under 3 characters.
MISTAKES = ["df-in-topic", "exclusive-end", "no-stem", "strip-every-s", "stopwords-before-stem", "tf-as-papers",
            "min-four", "keep-digits", "ties-reversed"]
for mistake in MISTAKES:
    hits = [n for n in CASES if answer(n, mistake) != answer(n)]
    print(f"{mistake:22} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
