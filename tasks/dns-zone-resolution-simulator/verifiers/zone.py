"""Lookups against a BIND zone file, resolved with the student's simulate_dns_resolution, and the check of an answer.

The zone file is read as BIND reads it: $ORIGIN and $TTL, comments after ";", "@" for the origin, a name without a
trailing dot relative to the origin (owners and CNAME targets alike), a line starting with blank space owned by the
previous owner, and an SOA's parentheses spanning lines. The student's input holds only A, AAAA and CNAME records;
a case never asks about a name whose existence would depend on its other records, which expected() asserts.
"""

import json
import re
from pathlib import Path

from contract import DNSQuery, DNSRecord, DNSZoneInput, QueryType, RecordType, ResolutionStatus
from rules import simulate_dns_resolution

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CLASSES = {"IN", "CH", "HS"}


def absolute(name: str, origin: str) -> str:
    name = name.lower()
    return origin if name == "@" else name if name.endswith(".") else f"{name}.{origin}"


def records(text: str) -> tuple[str, list[tuple[str, str, str, int]]]:
    """The zone's origin (its first $ORIGIN) and every record as (owner, type, value, ttl)."""
    zone, origin, default_ttl, owner, made = None, None, None, None, []
    text = re.sub(r"\(([^)]*)\)", lambda found: " ".join(found.group(1).split("\n")), text)
    for raw in text.splitlines():
        line = raw.split(";")[0].rstrip()
        if not line.strip():
            continue
        fields = line.split()
        if fields[0] == "$ORIGIN":
            origin = fields[1].lower()
            zone = zone or origin
            continue
        if fields[0] == "$TTL":
            default_ttl = int(fields[1])
            continue
        if not raw[0].isspace():
            owner = absolute(fields.pop(0), origin)
        ttl = default_ttl
        while fields[0].isdigit() or fields[0].upper() in CLASSES:
            item = fields.pop(0)
            if item.isdigit():
                ttl = int(item)
        kind, value = fields[0].upper(), " ".join(fields[1:])
        if kind == "CNAME":
            value = absolute(value, origin)
        made.append((owner, kind, value, ttl))
    return zone, made


def expected(case: str, name: str, lookups: list[tuple[str, str]]) -> list[str]:
    """One line per lookup (type, name as the person writes it), in order."""
    origin, every = records((CASES / case / name).read_text(encoding="utf-8"))
    kept = [DNSRecord(owner, RecordType(kind), value, ttl) for owner, kind, value, ttl in every if kind in ("A", "AAAA", "CNAME")]
    queries = [DNSQuery(absolute(query + ".", origin), QueryType(kind)) for kind, query in lookups]
    results = simulate_dns_resolution(DNSZoneInput(origin, kept, queries))
    owners = {owner for owner, *_ in every}
    lines = []
    for (kind, query), result in zip(lookups, results):
        if result.status is ResolutionStatus.NXDOMAIN:
            examined = result.canonical_name
            assert examined not in owners and not any(owner.endswith("." + examined) for owner in owners), examined
        addresses = "".join(f" {record.value}" for record in result.answers)
        lines.append(f"{kind} {query}: {result.status.value} {result.canonical_name.removesuffix('.')}{addresses}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "every lookup is right"}
