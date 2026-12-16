"""Duplicate contacts in a contacts export, by the skill's rules, and the check of an answer.

An export is a vCard file, an Outlook CSV or a Google CSV. A contact has a name and any number of emails and phones;
two contacts match when they share a normalized email or phone, and matches chain into groups.
"""

import csv
import json
import re
from pathlib import Path

import phonenumbers

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
OUTLOOK_EMAILS = ["E-mail Address", "E-mail 2 Address", "E-mail 3 Address"]
OUTLOOK_PHONES = ["Primary Phone", "Home Phone", "Home Phone 2", "Mobile Phone", "Business Phone", "Business Phone 2", "Car Phone", "Other Phone"]


def vcards(text: str) -> list[tuple[str, list[str], list[str]]]:
    made = []
    for card in re.findall(r"BEGIN:VCARD\n(.*?)END:VCARD", text.replace("\r\n", "\n"), re.S):
        fields = {}
        for line in card.splitlines():
            key, _, value = line.partition(":")
            fields.setdefault(key.split(";")[0], []).append(value)
        made.append((fields["FN"][0], fields.get("EMAIL", []), fields.get("TEL", [])))
    return made


def outlook(rows: list[dict]) -> list[tuple[str, list[str], list[str]]]:
    return [
        (
            " ".join(row[part] for part in ("First Name", "Middle Name", "Last Name") if row[part]),
            [row[column] for column in OUTLOOK_EMAILS],
            [row[column] for column in OUTLOOK_PHONES],
        )
        for row in rows
    ]


def google(rows: list[dict]) -> list[tuple[str, list[str], list[str]]]:
    def values(row, kind):
        return [value for column, cell in row.items() if re.fullmatch(rf"{kind} \d+ - Value", column) for value in cell.split(" ::: ")]

    return [(row["Name"], values(row, "E-mail"), values(row, "Phone")) for row in rows]


def contacts(case: str, file: str) -> list[tuple[str, list[str], list[str]]]:
    """The export's contacts, each its name, its emails and its phones as written."""
    text = (CASES / case / file).read_text(encoding="utf-8-sig")
    if file.endswith(".vcf"):
        return vcards(text)
    rows = list(csv.DictReader(text.splitlines()))
    return outlook(rows) if "E-mail Address" in rows[0] else google(rows)


def email_key(value: str) -> str | None:
    return value.strip().lower() or None


def phone_key(value: str, region: str) -> str | None:
    """The number in E.164 form, read with ``region`` as its default; None when it is empty, unreadable or invalid."""
    if not value.strip():
        return None
    try:
        number = phonenumbers.parse(value, region)
    except phonenumbers.NumberParseException:
        return None
    return phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164) if phonenumbers.is_valid_number(number) else None


def groups(people: list[tuple[str, list[str], list[str]]], region: str) -> list[list[int]]:
    """The groups of two or more contacts joined, directly or in a chain, by a shared email or phone, as 0-based positions."""
    parent = list(range(len(people)))

    def root(index: int) -> int:
        while parent[index] != index:
            index = parent[index]
        return index

    owner: dict[tuple[str, str], int] = {}
    for index, (_, emails, phones) in enumerate(people):
        keys = [("email", email_key(value)) for value in emails] + [("phone", phone_key(value, region)) for value in phones]
        for key in keys:
            if key[1] is None:
                continue
            if key in owner:
                parent[root(index)] = root(owner[key])
            else:
                owner[key] = index
    members: dict[int, list[int]] = {}
    for index in range(len(people)):
        members.setdefault(root(index), []).append(index)
    return sorted((group for group in members.values() if len(group) >= 2), key=lambda group: group[0])


def expected(case: str, file: str, region: str) -> list[str]:
    """One "Group:" line per group of duplicates, each contact as its position and name, then "Total:"."""
    people = contacts(case, file)
    found = groups(people, region)
    lines = [f"Group: {', '.join(f'{index + 1} {people[index][0]}' for index in group)}" for group in found]
    return lines + [f"Total: {sum(len(group) for group in found)}"]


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
