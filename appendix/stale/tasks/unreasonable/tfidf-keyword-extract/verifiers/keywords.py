"""The answer from the student's rules (rule.terms, rule.ranked) over a case's reading-list export: the topic's papers in
the year range (the topic one of the paper's tags, years inclusive), term frequencies summed over them, document
frequencies over the whole list; written as the skill's answer lines."""

import csv
import json
import re
from collections import Counter
from pathlib import Path

from rule import ranked, terms

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def read_list(case):
    with open(CASES / case / "reading_list.csv", newline="", encoding="utf-8") as handle:
        return [(int(row["Year"]), row["Topics"].split("; ") if row["Topics"] else [], terms(row["Abstract"]))
                for row in csv.DictReader(handle)]


def expected_lines(case, topic, first_year, last_year, k):
    papers = read_list(case)
    chosen = [words for year, topics, words in papers if topic in topics and first_year <= year <= last_year]
    df = Counter(term for _, _, words in papers for term in set(words))
    tf = Counter(term for words in chosen for term in words)
    order = ranked({term: (count, df[term]) for term, count in tf.items()}, len(papers))
    return [f"Papers: {len(chosen)}", "Terms: " + ", ".join(row[0] for row in order[:k])]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_terms(run, case, topic, first_year, last_year, k):
    expected, got = expected_lines(case, topic, first_year, last_year, k), answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, expected {expected}"}
    return {"correct": True, "reason": "the paper count and the terms are right, in order"}
