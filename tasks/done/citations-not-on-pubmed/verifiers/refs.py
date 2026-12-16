"""What every citations-not-on-pubmed verifier shares: the student's reference identity and unresolved subset
(src/plugin/resolve.py: reference_key, citation_fields and classify's loop) over what PubMed answered for each
reference of the case, saved once from the live service, and the reply's Unresolved line checked."""

import json
import re
from pathlib import Path


def citation_fields(value):
    journal, year, volume, page, author = value.split("|")
    return (" ".join(journal.split()), year.strip(), volume.strip(), page.strip(), " ".join(author.split()))


def reference_key(kind, value):
    if kind == "doi":
        return (kind, value.casefold())
    journal, year, volume, page, author = citation_fields(value)
    return (kind, journal.casefold(), year, volume.casefold(), page.casefold(), author.casefold())


def answer(references):
    """references: {number: (kind, value, status)} in list order, status as PubMed answered the lookup. The
    unresolved ones (not_found or ambiguous), in order, a reference already reported not repeated."""
    unresolved, seen = [], set()
    for number, (kind, value, status) in references.items():
        key = reference_key(kind, value)
        if status in ("not_found", "ambiguous") and key not in seen:
            seen.add(key)
            unresolved.append(number)
    return [f"Unresolved: {', '.join(str(n) for n in unresolved) or 'none'}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": f"the answer is {expected[0]}"}
