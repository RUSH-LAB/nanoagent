"""Write contact-deduplicator's exports and verifiers; check that every plausible mistake changes some case.

Run: <repo>/.venv/bin/python gen.py <repo>
"""

import csv
import io
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/contact-deduplicator"
sys.path.insert(0, str(TASK / "verifiers"))
import contacts  # noqa: E402

N = None
# Each case: file name, format ("vcf", "outlook" or "google"), contacts as (given, family, email, phone).
CASES = {
    "001": ("contacts.vcf", "vcf", [
        ("Alice", "Johnson", "Alice@Example.COM ", "+1 (555) 123-4567"),
        ("A.", "Johnson", "alice@example.com", N),
        ("Bob", "Smith", "bob.smith@example.com", "1-555-123-4567"),
        ("Bobby", "", "BOB.SMITH@example.com", N),
        ("Carol", "White", "carol@example.com", "(444) 555-6666"),
        ("Carol", "W.", " Carol@Example.com", "+44 (0) 20 7946 0958"),
        ("Carol", "White Jr.", "cwhite@example.com", "44 (0) 20 7946 0958"),
        ("Alice", "Johnson", "alice.private@example.com", "999-999-9999"),
        ("David", "Brown", N, N),
        ("Eve", "Example", N, N),
    ]),
    "002": ("outlook_contacts.csv", "outlook", [
        ("Priya", "Natarajan", "priya.n@brightwell.co", "555-201-3344"),
        ("Priya", "N", "", "+1 555 201 3344"),
        ("Marcus", "Bell", "", ""),
        ("Marcus", "Bell", "", ""),
        ("Hannah", "Ortiz", "HANNAH.ORTIZ@brightwell.co", "(555) 870-1200"),
        ("H", "Ortiz", "hannah.ortiz@brightwell.co", ""),
        ("Leo", "Fischer", "leo@fischer-design.de", "+49 30 1234567"),
        ("Leonard", "Fischer", "", "+49 (30) 123-4567"),
        ("Dana", "Kim", "dana.kim@brightwell.co", "555 870 1200"),
    ]),
    "003": ("google-contacts.csv", "google", [
        ("Tom", "Reyes", "tom.reyes@gmail.com", "+1 312-555-0101"),
        ("Tommy", "", "tom.reyes@gmail.com", "+1 312-555-0177"),
        ("T", "Reyes (work)", "treyes@harlow.com", "+1 (312) 555-0177"),
        ("Thomas", "Reyes", "TReyes@Harlow.com", ""),
        ("Grace", "Liu", "grace.liu@gmail.com", "+1 646-555-0190"),
        ("Gym", "", "", "+1 312-555-0101"),
        ("Grace", "L", "grace.liu@gmail.con", "6465550190 "),
        ("Ana", "Souza", "ana@souza.br", ""),
    ]),
    "004": ("Contacts.vcf", "vcf", [
        ("Sam", "Lee", "sam.lee@outlook.com", "+1 415 555 0142"),
        ("Sam", "Lee", "samlee88@gmail.com", "415-555-0142"),
        ("Nina", "Park", "nina.park@icloud.com", N),
        ("Nina", "Park", "nina.park@icloud.co", N),
        ("Office", "", N, "+1 (415) 555-0100 ext 2"),
        ("Front Desk", "", N, "+1 (415) 555-0100"),
    ]),
    "005": ("export.vcf", "vcf", [
        ("Mum", "", N, "07700 900123"),
        ("Mom", "", "jane.doe@btinternet.com", "+44 7700 900123"),
        ("Jane", "Doe", "Jane.Doe@BTInternet.com", N),
        ("Dad", "", N, "07700 900456"),
        ("Plumber", "", N, "07700 900456"),
        ("Kev", "Plumbing", "kev@kevplumbing.co.uk", "01632 960 001"),
        ("Kevin", "Shaw", "KEV@kevplumbing.co.uk ", "(01632) 960001"),
        ("Dentist", "", N, "01632 960 222"),
        ("Liz", "", "liz.walsh@gmail.com", N),
        ("Elizabeth", "Walsh", "lizwalsh@gmail.com", "07700 900789"),
        ("Liz", "Walsh", N, "07700-900-789"),
        ("Amir", "", " ", " "),
        ("Amir", "Haddad", "", ""),
    ]),
}
COLUMNS = {"vcf": None, "outlook": ("First Name+Last Name", "E-mail Address", "Mobile Phone"), "google": ("Name", "E-mail 1 - Value", "Phone 1 - Value")}


def full(given, family):
    return " ".join(part for part in (given, family) if part)


def write(path, kind, people):
    if kind == "vcf":
        cards = []
        for given, family, email, phone in people:
            lines = ["BEGIN:VCARD", "VERSION:3.0", f"N:{family};{given};;;", f"FN:{full(given, family)}"]
            if email is not None:
                lines.append(f"EMAIL;type=INTERNET;type=HOME;type=pref:{email}")
            if phone is not None:
                lines.append(f"TEL;type=CELL;type=VOICE;type=pref:{phone}")
            cards.append("\r\n".join(lines + ["END:VCARD"]))
        path.write_text("\r\n".join(cards) + "\r\n", encoding="utf-8", newline="")
        return
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    if kind == "outlook":
        writer.writerow(["First Name", "Middle Name", "Last Name", "Company", "E-mail Address", "Business Phone", "Mobile Phone", "Notes"])
        for given, family, email, phone in people:
            writer.writerow([given, "", family, "", email or "", "", phone or "", ""])
    else:
        writer.writerow(["Name", "Given Name", "Family Name", "Nickname", "Birthday", "Notes", "E-mail 1 - Type", "E-mail 1 - Value", "Phone 1 - Type", "Phone 1 - Value"])
        for given, family, email, phone in people:
            writer.writerow([full(given, family), given, family, "", "", "", "* Home" if email else "", email or "", "Mobile" if phone else "", phone or ""])
    path.write_text(out.getvalue(), encoding="utf-8", newline="")


def solve(people, mistake=None):
    def email_key(value):
        if value is None:
            return None
        value = value if mistake == "no-strip" else value.strip()
        value = value if mistake == "case-sensitive" else value.lower()
        return value if value or mistake == "empty-match" else None

    def phone_key(value):
        digits = "".join(ch for ch in value or "" if ch.isdigit())
        if mistake == "national":
            digits = digits[-9:]
        return digits if digits or (mistake == "empty-match" and value is not None) else None

    keys = [(email_key(e), phone_key(p), full(g, f)) for g, f, e, p in people]
    n = len(people)
    link = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            a, b = keys[i], keys[j]
            link[i][j] = i != j and ((a[0] is not None and a[0] == b[0]) or (a[1] is not None and a[1] == b[1]) or (mistake == "name-match" and a[2] == b[2]))
    seen, groups = set(), []
    for i in range(n):
        if i in seen:
            continue
        group = {i} | {j for j in range(n) if link[i][j]}
        if mistake != "not-transitive":
            todo = list(group)
            while todo:
                k = todo.pop()
                for j in range(n):
                    if link[k][j] and j not in group:
                        group.add(j)
                        todo.append(j)
        group -= seen
        if len(group) >= 2:
            groups.append(sorted(group))
            seen |= group
    base = 0 if mistake == "zero-based" else 1
    lines = [f"Group: {', '.join(f'{k + base} {keys[k][2]}' for k in group)}" for group in groups]
    total = len(groups) if mistake == "count-groups" else sum(len(group) for group in groups)
    return lines + [f"Total: {total}"]


MISTAKES = ["no-strip", "case-sensitive", "empty-match", "national", "name-match", "not-transitive", "zero-based", "count-groups"]

for case, (name, kind, people) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    write(folder / name, kind, people)
    want = contacts.expected(case, name, COLUMNS[kind])
    assert solve(people) == want, (case, solve(people), want)
    print(case, " | ".join(want))
    columns = "" if COLUMNS[kind] is None else f", {COLUMNS[kind]!r}"
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of contact-deduplicator: the duplicate contacts in {name}."""

from contacts import check_lines, expected

EXPECTED = expected("{case}", {name!r}{columns})


def check(run):
    return check_lines(run, EXPECTED)
''',
        encoding="utf-8",
    )
for mistake in MISTAKES:
    hits = [case for case, (_, _, people) in CASES.items() if solve(people, mistake) != solve(people)]
    assert hits, mistake
    print(f"{mistake:16} caught by {', '.join(hits)}")
