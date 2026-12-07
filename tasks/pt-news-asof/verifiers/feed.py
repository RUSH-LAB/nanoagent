"""What every pt-news-asof verifier shares: the case's news_snapshot.csv (the vendor's export) read into the student's
input, the student's checks.expected as the articles the model could have seen, and the check of the final reply's
answer (their article ids, in the order the model received them)."""

import csv
import json
import re
from pathlib import Path

from checks import expected, validate

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
NONE = "None"


def seen(case, symbols, cutoff, lookback_hours):
    with open(FILES / case / "news_snapshot.csv", newline="", encoding="utf-8") as handle:
        articles = [{"id": r["article_id"], "canonical_id": r["story_id"], "symbols": r["tickers"].split(),
                     "published_at": r["published_utc"], "available_at": r["received_utc"]}
                    for r in csv.DictReader(handle)]
    x = {"articles": articles, "symbols": symbols, "cutoff": cutoff, "lookback_hours": lookback_hours}
    validate(x)
    return expected(x)["selected_ids"] or [NONE]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_feed(run, expected_ids):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected_ids:
        missing, extra = sorted(set(expected_ids) - set(lines)), sorted(set(lines) - set(expected_ids))
        return {"correct": False, "reason": f"the answer is {lines}, not {expected_ids} (missing {missing}, extra {extra})"}
    return {"correct": True, "reason": f"the {len(expected_ids)} articles are right, in order"}
