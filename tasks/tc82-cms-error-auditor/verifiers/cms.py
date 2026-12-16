"""The audit of a case's Count-Min Sketch estimates against its shards, as the skill's rules make it, and the check of a run's answer."""

import csv
import json
import math
import re
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import yaml

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
POST = re.compile(r"\[\d{4}-\d\d-\d\d \d\d:\d\d\] @[A-Za-z0-9_.-]+: (.*)")
WORD = re.compile(r"(?:[^\W_]|')+")


def config(folder: Path) -> dict:
    (path,) = [path for path in (folder / "cms_config.json", folder / "cms_config.yaml") if path.exists()]
    text = path.read_text(encoding="utf-8")
    return json.loads(text) if path.suffix == ".json" else yaml.safe_load(text)


def tokens(text: str, rules: dict) -> list[str]:
    """The tokens the ingest makes of ``text`` under the config's ``normalization``."""
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    if rules["strip_urls"]:
        text = re.sub(r"https?://\S*", " ", text)
    if rules["strip_mentions"]:
        text = re.sub(r"@[A-Za-z0-9_.-]+", " ", text)
    if rules["lowercase"]:
        text = text.lower()
    words = [word.strip("'") for word in WORD.findall(text)]
    return [word for word in words if word and len(word) >= rules["min_token_length"] and word not in rules["stopwords"]]


def counts(folder: Path, settings: dict) -> Counter:
    """The exact count of every token in the shards the config lists."""
    rules = settings["normalization"]
    found = Counter()
    for name in settings["shards"]:
        for line in (folder / name).read_text(encoding="utf-8").splitlines():
            post = POST.fullmatch(line)
            if post and not (rules["skip_reposts"] and post.group(1).startswith("RT @")):
                found.update(tokens(post.group(1), rules))
    return found


def audit(case: str) -> list[str]:
    """The answer's lines for case ``case``."""
    folder = CASES / case
    settings = config(folder)
    rules = settings["normalization"]
    exact = counts(folder, settings)
    total = sum(exact.values())
    epsilon = Decimal(str(settings["epsilon"])) if "epsilon" in settings else Decimal(math.e) / Decimal(settings["width"])
    bound = epsilon * total
    lines = [f"Tokens: {total}", f"Bound: {bound.quantize(Decimal('0.01'), ROUND_HALF_UP)}"]
    violations = stale = 0
    with open(folder / "estimates.csv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            token, estimate = row["token"], int(row["estimate"])
            if tokens(token, rules) != [token]:
                lines.append(f"{token}: STALE")
                stale += 1
                continue
            error = estimate - exact[token]
            status = "UNDER" if error < 0 else "OVER" if error > bound else "OK"
            violations += status != "OK"
            lines.append(f"{token}: exact {exact[token]}, estimate {estimate}, error {error}, {status}")
    return [*lines, f"Violations: {violations}", f"Stale: {stale}"]


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for at, (line, want) in enumerate(zip(got, expected, strict=False), 1):
        if line != want:
            return {"correct": False, "reason": f"answer line {at} is {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": f"all {len(expected)} answer lines match"}
