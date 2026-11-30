"""The scan-document task's check: the submitted report is the document's, rescanned from scratch."""

from collections import Counter

from .checks import CODEPOINT, result, written
from .scan import scan


def describe(finding):
    line, column, codepoint, category = finding
    return f"line {line} column {column} {codepoint} ({category})"


def f1(submitted, expected):
    """F1 of two lists of items, a repeated item counting once per match."""
    if not submitted and not expected:
        return 1.0
    matched = sum((Counter(submitted) & Counter(expected)).values())
    return 2 * matched / (len(submitted) + len(expected))


def position_problem(finding, lines):
    """Why a finding that is not expected names its position wrongly, or None."""
    line, column, codepoint, category = finding
    if not 1 <= line <= len(lines):
        return f"the document has no line {line}"
    if not 1 <= column <= len(lines[line - 1]):
        return f"line {line} has no column {column}"
    held = written(lines[line - 1][column - 1])
    if held != codepoint:
        return f"line {line} column {column} holds {held}, not {codepoint}"
    return f"{held} at line {line} column {column} is not a {category} character"


def verify_task(arguments, output, reference, workspace):
    """``reference``: the contract RecordOutput of the case asked for, pinned before the agent ran."""
    if reference is None or reference.case != arguments.case:
        return result(False, f"the pinned reference is not case {arguments.case}")
    expected, expected_messages = scan(reference.lines)
    submitted = [(f.line, f.column, f.codepoint, f.category.value) for f in output.findings]
    messages = output.tag_messages
    score = f1(
        submitted + [("tag message", index, text) for index, text in enumerate(messages)],
        expected + [("tag message", index, text) for index, text in enumerate(expected_messages)],
    )
    for finding in submitted:
        if not CODEPOINT.fullmatch(finding[2]):
            return result(False, f"{finding[2]!r} is not U+ and upper-case hex of at least 4 digits", score=score)
    repeated = [finding for finding, count in Counter(submitted).items() if count > 1]
    if repeated:
        return result(False, f"{describe(repeated[0])} is reported twice", score=score)
    missed = sorted(set(expected) - set(submitted))
    extra = sorted(set(submitted) - set(expected))
    problems = []
    if missed:
        problems.append(f"missed {len(missed)}, first {describe(missed[0])}")
    if extra:
        problems.append(f"{len(extra)} wrong, first {describe(extra[0])}: {position_problem(extra[0], reference.lines)}")
    if messages != expected_messages:
        problems.append(f"tag messages are {messages!r}, expected {expected_messages!r}")
    if problems:
        return result(
            False,
            "; ".join(problems),
            score=score,
            missed=[describe(finding) for finding in missed],
            wrong=[describe(finding) for finding in extra],
        )
    return result(
        True,
        f"all {len(expected)} findings and {len(expected_messages)} tag messages match",
        findings=len(expected),
    )
