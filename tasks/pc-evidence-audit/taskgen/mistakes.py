"""Checks that no pc-evidence-audit case is degenerate: each plausible mistake, another reading of the audit rules,
changes at least one case's audit.csv. Run from tasks/pc-evidence-audit/verifiers."""

import importlib
import re
import sys

sys.path.insert(0, ".")
import audit  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
right_status, right_parse = audit.status, audit.parse_line


def outcomes(case):
    pages, facts = audit.read_case(case)
    return [audit.status(pages, fact) for fact in facts]


WANT = {case: outcomes(case) for case in CASES}


def stripped(pages, fact):
    pages = {where: "\n".join(line.strip() for line in text.splitlines()) for where, text in pages.items()}
    return right_status(pages, {**fact, "evidence": fact["evidence"].strip(), "value": fact["value"].strip()})


def substring(pages, fact):
    text = pages.get((fact["document"], fact["page"]))
    if text is not None and fact["evidence"] and fact["evidence"] not in text.splitlines():
        found = [line for line in text.splitlines() if fact["evidence"] in line]
        if found:
            fact = {**fact, "evidence": found[0]}
    return right_status(pages, fact)


def any_page(pages, fact):
    """The quote looked for on every page of the document."""
    for (document, page), text in pages.items():
        if document == fact["document"] and (document, fact["page"]) in pages and fact["evidence"] in text.splitlines():
            merged = {**pages, (document, fact["page"]): pages[(document, fact["page"])] + "\n" + fact["evidence"]}
            return right_status(merged, fact)
    return right_status(pages, fact)


def with_parse(parse):
    def status(pages, fact):
        audit.parse_line = parse
        try:
            return right_status(pages, fact)
        finally:
            audit.parse_line = right_parse
    return status


def duplicates_conflict(pages, fact):
    result = right_status(pages, fact)
    text = pages.get((fact["document"], fact["page"]))
    if result == "supported":
        count = sum(1 for line in text.splitlines() if (right_parse(line) or ("",))[0] == fact["field"])
        return "source_conflict" if count > 1 else result
    return result


def conflicts_ignored(pages, fact):
    result = right_status(pages, fact)
    return "supported" if result == "source_conflict" else result


def no_missing_page(pages, fact):
    result = right_status(pages, fact)
    return "missing_document" if result == "missing_page" else result


def mistake(name, status):
    audit.status = status
    changed = [case for case in CASES if outcomes(case) != WANT[case]]
    audit.status = right_status
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


def last_equals(line):
    key, delimiter, value = line.rpartition("=")
    return (key, value) if delimiter and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key) else None


def any_key(line):
    key, delimiter, value = line.partition("=")
    return (key.strip().lower(), value) if delimiter and key.strip() else None


def empty_value_invalid(line):
    pair = right_parse(line)
    return pair if pair and pair[1] else None


results = [
    mistake("spaces trimmed", stripped),
    mistake("the quote matched inside a longer line", substring),
    mistake("the quote looked for on any page of the document", any_page),
    mistake("the key split at the last equals sign", with_parse(last_equals)),
    mistake("any key accepted, trimmed and lower-cased", with_parse(any_key)),
    mistake("an empty value read as malformed", with_parse(empty_value_invalid)),
    mistake("a repeated identical line read as a conflict", duplicates_conflict),
    mistake("conflicts ignored", conflicts_ignored),
    mistake("a missing page reported as a missing document", no_missing_page),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
