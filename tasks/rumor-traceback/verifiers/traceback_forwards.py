"""The shared solver, written from the skill's rules, and the shared check.

A case's chats are WhatsApp text exports. `trace` finds the notice the person means (the words `about` tell which),
every copy of it, and each version's first sender and parent."""

import json
import re
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
STAMP = re.compile(r"^(\d{1,2}/\d{1,2}/\d{2}), (\d{1,2}:\d{2} [AP]M) - (.*)$")


def words(text):
    return re.findall(r"[a-z0-9]+", text.casefold().replace("'", "").replace("’", ""))


def messages(folder):
    """(when, sender, text) of every message in every chat, oldest first. A line without a time continues the one above."""
    found = []
    for path in sorted(Path(folder).glob("*.txt")):
        current = None
        for line in path.read_text(encoding="utf-8").splitlines():
            if stamp := STAMP.match(line):
                date, clock, rest = stamp.groups()
                sender, colon, text = rest.partition(": ")
                current = [datetime.strptime(f"{date} {clock}", "%m/%d/%y %I:%M %p"), sender, text] if colon else None
                if current:
                    found.append(current)
            elif current:
                current[2] += " " + line
    return sorted(found, key=lambda message: (message[0], message[1]))


def similarity(a, b):
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def distance(a, b):
    """Fewest words added, removed or swapped to turn a into b."""
    row = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        last, row[0] = row[0], i
        for j, right in enumerate(b, 1):
            last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (left != right))
    return row[-1]


def unquoted(text):
    return not any(mark in text for mark in '"“”')


def trace(folder, about):
    """The versions in order: {"name", "when", "parent" (None for the original), "words", "text"}."""
    everything = [message for message in messages(folder) if unquoted(message[2])]
    marker = " " + " ".join(words(about)) + " "
    first = next(text for _, _, text in everything if len(words(text)) >= 12 and marker in f" {' '.join(words(text))} ")
    original = words(first)
    versions = []
    for when, sender, text in everything:
        said = words(text)
        if similarity(original, said) < 0.6 or any(version["words"] == said for version in versions):
            continue
        parent = min(range(len(versions)), key=lambda n: (distance(versions[n]["words"], said), n)) + 1 if versions else None
        versions.append({"name": sender, "when": when, "parent": parent, "words": said, "text": text.strip()})
    return versions


def expected(case, about):
    return [
        f"{n} | {v['name']} | {v['when']:%Y-%m-%d %H:%M} | {f'from {v['parent']}' if v['parent'] else 'original'} | {v['text']}"
        for n, v in enumerate(trace(FILES / case, about), 1)
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, wanted):
    given = answer_lines(run)
    if given is None:
        return {"correct": False, "reason": "the reply has no <answer> block"}
    if len(given) != len(wanted):
        return {"correct": False, "reason": f"expected {len(wanted)} versions, got {len(given)}"}
    for want, got in zip(wanted, given):
        a, b = [part.strip() for part in want.split("|", 4)], [part.strip() for part in got.split("|", 4)]
        if len(b) != 5:
            return {"correct": False, "reason": f"line does not have five parts: {got!r}"}
        for label, x, y in zip(("number", "name", "date and time", "origin", "wording"), a, b):
            if (words(x) != words(y)) if label == "wording" else (" ".join(x.split()) != " ".join(y.split())):
                return {"correct": False, "reason": f"version {a[0]}: {label} should be {x!r}, got {y!r}"}
    return {"correct": True, "reason": f"all {len(wanted)} versions are right"}
