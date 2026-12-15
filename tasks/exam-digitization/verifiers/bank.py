"""Source locations are layout annotations. All text and part lists come from the attachments."""

import hashlib
import json
import re
import runpy
import unicodedata
from functools import cache
from itertools import zip_longest
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
LABEL = re.compile(r"((?:Concept Problem|Concept|Problem) (?:I{1,2}\.)?\d+)\.\s*")


def build(case, selections, *, reading_pages=None):
    files = json.loads((ROOT / "use-cases" / f"{case}.json").read_text())["files"]

    @cache
    def reader(source):
        path = ROOT / files[source]
        if source == "regents.pdf":
            spec = json.loads((ROOT / "verifiers/regents.json").read_text())[case]
            digest = spec["excerpt_sha256"] if "pages" in spec else spec["sha256"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Unexpected Regents attachment in case {case}")
        return PdfReader(path)

    @cache
    def lines(source, page):
        return reader(source).pages[page - 1].extract_text().splitlines()

    bank = []
    for source, spans in selections:
        body = []
        for page, first, last in spans:
            body.extend(lines(source, page)[first - 1 : last])
        if source == "regents.pdf":
            # Science items can have a stimulus before the numbered question.
            headings = [(i, m) for i, line in enumerate(body) if (m := re.match(r"\s*(\d+)\s+[A-Z]", line))]
            ((index, match),) = headings
            body[index] = body[index][match.end(1):].lstrip()
        else:
            match = LABEL.match(body[0])
            if not match:
                raise ValueError(f"No item heading at {source} {spans}")
            body[0] = body[0][match.end() :]
        parts = []
        if match[1].startswith("Problem"):
            for line in body:
                letter = chr(97 + len(parts))
                if f"({letter})" in line:
                    parts.append(letter)
        bank.append(dict(source=source, label=match[1], pages=[p for p, _, _ in spans], parts=parts, text=" ".join(body)))
        if reading_pages:
            bank[-1]["reading_pages"] = reading_pages
    return output(bank)


def output(bank):
    return {"bank.json": json.dumps(bank, ensure_ascii=False, indent=2) + "\n"}


def proof(directory, expected):
    # Always load the repository tool, never code from the run.
    export = runpy.run_path(str(ROOT / "skill/build-question-bank/tools/proof.py"))["export"]
    return export(directory, json.loads(expected["bank.json"]))


def right_workspace(workspace, expected):
    (workspace / "proof.pdf").write_bytes(proof(workspace, expected))


def check_bank(run, expected, *, proof_case=None, reading_case=None):
    wanted = json.loads(expected["bank.json"])
    try:
        rows = json.loads((Path(run) / "workspace/bank.json").read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return {"correct": False, "reason": str(exc)}
    if not isinstance(rows, list) or len(rows) != len(wanted):
        return {"correct": False, "reason": f"Expected a list of {len(wanted)} items"}
    for i, (row, ref) in enumerate(zip(rows, wanted), 1):
        if not isinstance(row, dict) or row.keys() != ref.keys():
            return {"correct": False, "reason": f"Wrong fields for item {i}"}
        for key, value in ref.items():
            got = row[key]
            if key == "text" and isinstance(got, str):
                words, target = (unicodedata.normalize("NFC", s).split() for s in (got, value))
                if "".join(words) == "".join(target):
                    continue
                actual, correct = next((a, b) for a, b in zip_longest(words, target) if a != b)
                return {"correct": False, "reason": f"Item {i} ({ref['label']}) text differs near {json.dumps(actual, ensure_ascii=False)}, expected {json.dumps(correct, ensure_ascii=False)}"}
            if got != value or (key in ("pages", "reading_pages") and any(type(p) is not int for p in got)):
                return {"correct": False, "reason": f"Item {i} ({ref['label']}) differs in {key}: got {got!r}, expected {value!r}"}
    if reading_case:
        source = wanted[0]["source"]
        try:
            linked = (Path(run) / "workspace" / source).read_bytes()
        except OSError as exc:
            return {"correct": False, "reason": f"Cannot open linked reading: {exc}"}
        if linked != (ROOT / "use-cases/files" / reading_case / source).read_bytes():
            return {"correct": False, "reason": f"Linked reading {source} has changed"}
    if proof_case:
        original = ROOT / "use-cases/files" / proof_case
        try:
            actual = (Path(run) / "workspace/proof.pdf").read_bytes()
        except OSError as exc:
            return {"correct": False, "reason": f"Cannot read proof.pdf: {exc}"}
        if actual != proof(original, expected):
            return {"correct": False, "reason": "proof.pdf differs from the required original pages, including their graphics"}
    return {"correct": True, "reason": "All items and source locations match"}
