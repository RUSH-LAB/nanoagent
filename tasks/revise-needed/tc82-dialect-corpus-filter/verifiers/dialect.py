"""The posts in a case's capture files that use an active lexicon term, as the skill's rules find them, and the check of an answer."""

import csv
import json
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
POST = re.compile(r"\[[^\]]*\] (@\S+?): (.*)")
LINK = re.compile(r"https?://\S*")
MENTION = re.compile(r"@[\w.\-]+")
WORD = re.compile(r"(?:[^\W_]|')+")


def words(text: str) -> list[str]:
    text = LINK.sub(" ", text.replace("’", "'").replace("‘", "'").lower())
    found = (word.strip("'") for word in WORD.findall(MENTION.sub(" ", text)))
    return [word for word in found if word]


def terms(case: str, regions: set[str] | None, category: str | None) -> list[str]:
    """The lexicon's active terms of ``regions`` (every region when None) and ``category``, each once, in row order."""
    with open(CASES / case / "lexicon.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    regions = {row["region"] for row in rows} if regions is None else regions
    assert regions <= {row["region"] for row in rows}, regions
    assert category is None or category in {row["category"] for row in rows}, category
    chosen = [row["term"] for row in rows if row["region"] in regions and (category is None or row["category"] == category) and row["status"].strip().lower() == "active"]
    return list(dict.fromkeys(chosen))


def has(post: list[str], term: list[str]) -> bool:
    return any(post[at:at + len(term)] == term for at in range(len(post) - len(term) + 1))


def expected(case: str, regions: set[str] | None, category: str | None = None) -> list[str]:
    """One line per matching post, by file name and line number, then "Matches:"."""
    wanted = [(term, words(term)) for term in terms(case, regions, category)]
    lines = []
    for path in sorted(path for path in (CASES / case).iterdir() if path.name != "lexicon.csv"):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.startswith("#"):
                continue
            author, text = POST.fullmatch(line).groups()
            if text.startswith(("RT @", "QT @")):
                continue
            post = words(text)
            if matched := [term for term, split in wanted if has(post, split)]:
                lines.append(f"{path.name}:{number} {author} {', '.join(matched)}")
    return lines + [f"Matches: {len(lines)}"]


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "the matching posts and their count are right"}
