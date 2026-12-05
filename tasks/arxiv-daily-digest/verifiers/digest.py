"""The digest the skill asks for, computed from a case's watchlist and the arXiv records held for it, and the check of a run.

A case's arXiv records (verifiers/facts/NNN.json, written once by fetch_facts.py) are every paper the arXiv API listed, when the
task was built, for an author query on each watchlisted family name, first submitted from the day before the date to the day after
or updated on the date. They are the ground truth the watchlist cannot give; everything else is computed here by the skill's rules.
"""

import csv
import json
import re
import unicodedata
import zlib
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent


def fold(text):
    """Accents removed and lowercased: NFKD, combining marks dropped."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower()


def name_tokens(name):
    """A name's words after folding and deleting every character that is not a-z, 0-9 or a space."""
    return re.sub(r"[^a-z0-9 ]", "", fold(name)).split()


def name_matches(author, person):
    """The skill's name rule: same family name (last word), same given name (first word) in full, and the author's middle
    words, if any, have exactly the person's middle initials."""
    a, p = name_tokens(author), name_tokens(person)
    if len(a) < 2 or a[0] != p[0] or a[-1] != p[-1]:
        return False
    return not a[1:-1] or [w[0] for w in a[1:-1]] == [w[0] for w in p[1:-1]]


def in_areas(primary, areas):
    """The primary category is one of the areas, or its archive (the part before the dot) is."""
    return primary in areas or primary.split(".")[0] in areas


def on_date(record, date):
    """First version submitted on the date, in UTC."""
    return record["published"][:10] == date


def watchlist(path):
    """[(name, areas)] from a watchlist.csv: columns name and areas, the areas separated by spaces."""
    with open(path, newline="", encoding="utf-8") as file:
        return [(row["name"].strip(), row["areas"].split()) for row in csv.DictReader(file)]


def title_line(title):
    return " ".join(title.split())


def folder(record, date):
    """docs/raw/<first author's family name>-<first three title words>-<id>-<date>."""
    family = name_tokens(record["authors"][0])[-1]
    words = re.sub(r"[^a-z0-9]+", " ", fold(record["title"])).split()[:3]
    return f"{family}-{'_'.join(words)}-{record['id']}-{date}"


def solve(case, date):
    """(answer lines, {folder name: arXiv id}) for case NNN on the date (YYYY-MM-DD)."""
    people = watchlist(TASK / f"use-cases/files/{case}/watchlist.csv")
    records = json.loads((TASK / f"verifiers/facts/{case}.json").read_text(encoding="utf-8"))
    chosen = sorted(
        (r for r in records if on_date(r, date) and any(in_areas(r["primary"], areas) and any(name_matches(a, name) for a in r["authors"]) for name, areas in people)),
        key=lambda r: r["id"],
    )
    lines = [f"{r['id']} | {title_line(r['title'])} | {'; '.join(r['authors'])}" for r in chosen] or ["No new papers"]
    return lines, {folder(r, date): r["id"] for r in chosen}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def is_first_version_pdf(path, arxiv_id):
    """A PDF whose arXiv stamp (in one of its compressed streams) names version 1 of the paper."""
    data = path.read_bytes()
    if not data.startswith(b"%PDF-"):
        return False
    view, stamp = memoryview(data), f"(arXiv:{arxiv_id}v1 ".encode()
    for match in re.finditer(rb"stream\r?\n", data):
        try:
            if stamp in zlib.decompressobj().decompress(view[match.end() :], 1 << 22):
                return True
        except zlib.error:
            continue
    return False


def check(run, expected):
    lines, folders = expected
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if got != lines:
        for i, (g, e) in enumerate(zip(got, lines)):
            if g != e:
                return {"correct": False, "reason": f"answer line {i + 1} is {g!r}, not {e!r}"}
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(lines)}: expected {lines!r}"}
    raw = Path(run) / "workspace/docs/raw"
    present = sorted(p.name for p in raw.iterdir()) if raw.is_dir() else []
    if present != sorted(folders):
        return {"correct": False, "reason": f"docs/raw holds {present!r}, not {sorted(folders)!r}"}
    for name, arxiv_id in sorted(folders.items()):
        pdf = raw / name / f"{arxiv_id}v1.pdf"
        if not pdf.is_file() or not is_first_version_pdf(pdf, arxiv_id):
            return {"correct": False, "reason": f"docs/raw/{name}/{arxiv_id}v1.pdf is missing or is not the PDF of version 1 of {arxiv_id}"}
    return {"correct": True, "reason": "the digest and every saved PDF are right"}
