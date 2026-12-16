"""The five cases' shared solver and check (copied into tasks/tonylexfi-evidence-audit/verifiers/evidence.py): reads a
draft's footnotes (a cited link, then the quoted passage after a dash, or no quote) and the archiver's capture log (one
JSON object per line: the link requested, the link the page finally loaded from, the HTTP status, the page's text),
judges each footnote with the student's rules.expected, and checks the final reply's answer.

The student's case maps onto these files as: page id = the link the archiver requested, page url = the link the page
finally loaded from, claim page id and claim url = the footnote's link, excerpt = its quote ("" when it quotes nothing)."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from rules import expected

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
WORDS = {"missing_page": "no capture", "http_error": "HTTP error", "url_mismatch": "redirected",
         "empty_excerpt": "no quote", "nonverbatim": "not verbatim", "verified": "verified"}
FOOTNOTE = re.compile(r'^\[\^(\d+)\]: (\S+)(?: — "(.*)")?$')


def read_case(case, draft, log):
    claims = []
    for line in (FILES / case / draft).read_text(encoding="utf-8").splitlines():
        match = FOOTNOTE.match(line)
        if match:
            claims.append(SimpleNamespace(id=f"{int(match[1]):03d}", page_id=match[2], url=match[2],
                                          excerpt=match[3] or ""))
    pages = [SimpleNamespace(id=c["requested_url"], url=c["final_url"], http_status=c["status"], text=c["text"])
             for c in map(json.loads, (FILES / case / log).read_text(encoding="utf-8").splitlines())]
    return SimpleNamespace(pages=pages, claims=claims)


def solve(case, draft, log):
    """One line per footnote, in footnote order: "Footnote N: <verdict>"."""
    return [f"Footnote {int(row['claim_id'])}: {WORDS[row['reason']]}"
            for row in expected(read_case(case, draft, log))["rows"]]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(line.casefold() for line in lines) != sorted(line.casefold() for line in expected_lines):
        return {"correct": False, "reason": f"the footnotes' verdicts are {expected_lines!r}, not {lines!r}"}
    return {"correct": True, "reason": "every footnote's verdict is right"}
