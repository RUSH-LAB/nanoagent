"""Duplicate contacts in a contacts export, found with the student's deduplicate_contacts, and the check of an answer.

An export is a vCard file (.vcf) or a CSV with a name, an email and a phone column. Each contact holds at most one
email and one phone, as the student's input does; a contact's position counts from 1 in file order.
"""

import csv
import json
import re
from pathlib import Path

from contract import ContactInput, DeduplicateContactsInput
from deduplicate_contacts import deduplicate_contacts

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def vcards(text: str) -> list[ContactInput]:
    made = []
    for card in re.findall(r"BEGIN:VCARD\n(.*?)END:VCARD", text.replace("\r\n", "\n"), re.S):
        fields = {}
        for line in card.splitlines():
            key, _, value = line.partition(":")
            fields.setdefault(key.split(";")[0], []).append(value)
        assert len(fields.get("EMAIL", [])) <= 1 and len(fields.get("TEL", [])) <= 1, fields
        made.append(ContactInput(fields["FN"][0], (fields.get("EMAIL") or [None])[0], (fields.get("TEL") or [None])[0]))
    return made


def table(text: str, name: str, email: str, phone: str) -> list[ContactInput]:
    rows = list(csv.DictReader(text.splitlines()))
    return [ContactInput(" ".join(row[part] for part in name.split("+") if row[part]), row[email] or None, row[phone] or None) for row in rows]


def contacts(case: str, file: str, columns: tuple[str, str, str] | None = None) -> list[ContactInput]:
    """The export's contacts; ``columns`` names a CSV's name (parts joined by +), email and phone columns."""
    text = (CASES / case / file).read_text(encoding="utf-8-sig")
    return vcards(text) if columns is None else table(text, *columns)


def expected(case: str, file: str, columns: tuple[str, str, str] | None = None) -> list[str]:
    """One "Group:" line per group of duplicates, each contact as its position and name, then "Total:"."""
    people = contacts(case, file, columns)
    result = deduplicate_contacts(DeduplicateContactsInput(people))
    lines = [f"Group: {', '.join(f'{index + 1} {people[index].name}' for index in group)}" for group in result.duplicate_groups]
    return lines + [f"Total: {result.duplicate_count}"]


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
    return {"correct": True, "reason": "the duplicate groups and total are right"}
