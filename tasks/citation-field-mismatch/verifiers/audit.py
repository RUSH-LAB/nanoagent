"""Parse a Vancouver reference list and flag title, year, author, and journal mismatches against saved PubMed records."""

import json
import re
from pathlib import Path

SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
TAIL = re.compile(r"\.\s+([^.]+)\.\s+(\d{4});")
DOI = re.compile(r"\s*doi:\s*\S+\s*$", re.I)
NUMBER = re.compile(r"^(\d+)\.\s+(.*)$")
INITIALS = re.compile(r"(?:[A-Z]\.){1,3}|[A-Z]{1,3}")
ET_AL = re.compile(r",\s*et\s+al\.?$", re.I)


def norm_title(text):
    text = " ".join(text.split()).casefold()
    if text.endswith("."):
        text = text[:-1].rstrip()
    return text


def norm_journal(text):
    return " ".join(text.replace(".", "").casefold().split())


def parse_person(text):
    words = text.split()
    while words and words[-1].casefold().rstrip(".") in SUFFIXES:
        words.pop()
    if words and INITIALS.fullmatch(words[-1]):
        return ("person", " ".join(words[:-1]), words[-1].replace(".", ""))
    return ("group", " ".join(words) if words else text.strip())


def parse_authors(block):
    et_al = bool(ET_AL.search(block.strip()))
    if et_al:
        block = ET_AL.sub("", block.strip())
    people = [parse_person(part.strip()) for part in block.split(",") if part.strip()]
    return people, et_al


def parse_reference(line):
    line = DOI.sub("", line.strip())
    numbered = NUMBER.match(line)
    if not numbered:
        return None
    number, rest = int(numbered.group(1)), numbered.group(2)
    found = list(TAIL.finditer(rest))
    if not found:
        return {"number": number, "parsed": False}
    match = found[-1]
    head = rest[: match.start()]
    split = head.find(". ")
    if split < 0:
        return {"number": number, "parsed": False}
    authors, et_al = parse_authors(head[:split])
    return {
        "number": number,
        "parsed": True,
        "title": head[split + 2 :].strip(),
        "year": match.group(2),
        "journal": match.group(1).strip(),
        "authors": authors,
        "et_al": et_al,
    }


def same_author(citation, record):
    if citation[0] != record[0]:
        return False
    if citation[0] == "group":
        return " ".join(citation[1].casefold().split()) == " ".join(record[1].casefold().split())
    return " ".join(citation[1].casefold().split()) == " ".join(record[1].casefold().split()) and citation[2].upper() == record[2].replace(".", "").upper()


def authors_mismatch(parsed, record_authors):
    named = parsed["authors"]
    if parsed["et_al"]:
        if len(record_authors) <= len(named):
            return True
        paired = zip(named, record_authors, strict=False)
        return any(not same_author(citation, record) for citation, record in paired)
    if len(named) != len(record_authors):
        return True
    return any(not same_author(citation, record) for citation, record in zip(named, record_authors, strict=False))


def mismatches(parsed, record):
    if record is None or not parsed["parsed"]:
        return ["unresolved"]
    codes = []
    if norm_title(parsed["title"]) != norm_title(record["title"]):
        codes.append("title")
    if parsed["year"] != str(record["year"]):
        codes.append("year")
    if authors_mismatch(parsed, record["authors"]):
        codes.append("authors")
    journal = norm_journal(parsed["journal"])
    if journal != norm_journal(record["iso"]) and journal != norm_journal(record["full"]):
        codes.append("journal")
    return codes


def audit(text, records):
    lines = []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        parsed = parse_reference(raw)
        if parsed is None:
            continue
        codes = mismatches(parsed, records.get(parsed["number"]))
        if not codes:
            continue
        if codes == ["unresolved"]:
            lines.append(f"{parsed['number']} unresolved")
        else:
            lines.append(f"{parsed['number']} {', '.join(codes)}")
    return lines or ["none"]


def answer(case, lookups):
    root = Path(__file__).resolve().parent.parent
    text = (root / "use-cases" / "files" / case / "references.txt").read_text(encoding="utf-8")
    saved = json.loads((Path(__file__).resolve().parent / "records.json").read_text(encoding="utf-8"))
    records = {number: None if pmid is None else saved[pmid] for number, pmid in lookups.items()}
    return audit(text, records)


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
