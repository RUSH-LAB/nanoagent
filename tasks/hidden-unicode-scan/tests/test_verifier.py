from __future__ import annotations

import unicodedata
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import CASES, TASKS, TOOLS, Category, RecordOutput, ScanOutput, Task, Tool
from plugin import cases
from plugin.scan import HOMOGLYPHS, scan

TASK = Task.SCAN_DOCUMENT.value


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(case: int, output: dict, reference: RecordOutput | None, workspace: Path) -> dict:
    given, made = TASKS[Task.SCAN_DOCUMENT]
    pinned = None if reference is None else build_output(plain_output(reference), RecordOutput)
    return verifier.verify_task(TASK, build_output({"case": case}, given), build_output(output, made), pinned, str(workspace))


def verify_input(tool: Tool, value: dict) -> dict:
    return verifier.verify_input(tool.value, build_output(value, TOOLS[tool][0]))


def verify_output(tool: Tool, given: dict, made: dict) -> dict:
    given_class, made_class = TOOLS[tool]
    return verifier.verify_output(tool.value, build_output(given, given_class), build_output(made, made_class), ".")


def record(number: int) -> RecordOutput:
    return RecordOutput(case=number, lines=cases.lines(number))


def right(number: int) -> dict:
    """The case's answer, by the plugin's own scanner."""
    findings, messages = scan(cases.lines(number))
    return plain_output(ScanOutput(findings=findings, tag_messages=messages))


def finding(line: int, column: int, char: str, category: str) -> dict:
    return {"line": line, "column": column, "codepoint": f"U+{ord(char):04X}", "category": category}


def utf16_column(line: str, column: int) -> int:
    return 1 + sum(2 if ord(char) > 0xFFFF else 1 for char in line[: column - 1])


def mutants(number: int) -> dict[str, dict]:
    """Wrong answers an agent could submit, each differing from the right one in one way."""
    answer = right(number)
    found, messages = answer["findings"], answer["tag_messages"]
    lines = cases.lines(number)
    reported = {(item["line"], item["column"]) for item in found}

    def at(item: dict) -> str:
        return lines[item["line"] - 1][item["column"] - 1]

    def with_findings(findings: list[dict], tag_messages: list[str] = messages) -> dict:
        return {"findings": findings, "tag_messages": tag_messages}

    benign = [
        finding(n, c, char, "zero_width")
        for n, line in enumerate(lines, start=1)
        for c, char in enumerate(line, start=1)
        if not char.isascii() and (n, c) not in reported and ord(char) not in HOMOGLYPHS
    ]
    real_words = [
        finding(n, c, char, "homoglyph")
        for n, line in enumerate(lines, start=1)
        for c, char in enumerate(line, start=1)
        if ord(char) in HOMOGLYPHS and (n, c) not in reported
    ]
    in_emoji = [
        item
        for item in found
        if item["codepoint"] == "U+200D"
        and unicodedata.category(lines[item["line"] - 1][item["column"] - 2]) == "So"
    ]
    flag_tags = [item for item in found if item["category"] == "tag" and "\U0001f3f4" in lines[item["line"] - 1]]
    other = {"zero_width": "bidi_control", "bidi_control": "zero_width", "tag": "zero_width", "homoglyph": "tag"}
    first = found[0] if found else None
    candidates = {
        "nothing found": with_findings([], []),
        "a finding missed": with_findings(found[1:]),
        "a benign character flagged": with_findings([*found, *benign[:1]]),
        "a whole Cyrillic or Greek word flagged": with_findings([*found, *real_words]),
        "joiners inside an emoji left out": with_findings([item for item in found if item not in in_emoji]),
        "a flag's tags left out": with_findings(
            [item for item in found if item not in flag_tags], [m for m in messages if m != "gbeng"]
        ),
        "columns counted from 0": with_findings([{**item, "column": item["column"] - 1} for item in found]),
        "columns counted in UTF-16 units": with_findings(
            [{**item, "column": utf16_column(lines[item["line"] - 1], item["column"])} for item in found]
        ),
        "lines counted from 0": with_findings([{**item, "line": item["line"] - 1} for item in found]),
        "a wrong category": with_findings(found and [{**first, "category": other[first["category"]]}, *found[1:]]),
        "a lower-case code point": with_findings(found and [{**first, "codepoint": first["codepoint"].lower()}, *found[1:]]),
        "a finding reported twice": with_findings([*found, *found[:1]]),
        "tag messages left undecoded": with_findings(
            found, ["".join(at(item) for item in found if item["category"] == "tag")] if messages else []
        ),
        "tag messages missing": with_findings(found, []),
        "tag runs joined into one message": with_findings(found, ["".join(messages)] if messages else []),
    }
    return {name: wrong for name, wrong in candidates.items() if wrong != answer}


@pytest.mark.parametrize("number", range(1, CASES + 1))
def test_approves_the_right_report_of_every_case(number: int, tmp_path: Path) -> None:
    verdict = verify_task(number, right(number), record(number), tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0, verdict["message"]


@pytest.mark.parametrize("number", range(1, CASES + 1))
def test_refuses_every_wrong_report(number: int, tmp_path: Path) -> None:
    for name, output in mutants(number).items():
        verdict = verify_task(number, output, record(number), tmp_path)
        assert verdict["valid"] is False, f"case {number}: {name} was approved"
        assert 0.0 <= verdict["score"] < 1.0, f"case {number}: {name} scored {verdict['score']}"


def test_every_wrong_report_differs_from_the_right_one_in_some_case() -> None:
    """mutants() drops a wrong report equal to the right one; each of the 15 must survive in some case."""
    assert len({name for number in range(1, CASES + 1) for name in mutants(number)}) == 15


def test_each_wrong_report_says_what_is_wrong(tmp_path: Path) -> None:
    def message(number: int, name: str) -> str:
        return verify_task(number, mutants(number)[name], record(number), tmp_path)["message"]

    assert message(1, "a finding missed") == "missed 1, first line 1 column 1 U+FEFF (zero_width)"
    assert "line 1 has no column 0" in message(1, "columns counted from 0")
    assert "is not a homoglyph character" in message(4, "a whole Cyrillic or Greek word flagged")
    assert "is not a zero_width character" in message(5, "a benign character flagged")
    assert "line 1 column 15 holds U+1F469, not U+200D" in message(6, "columns counted in UTF-16 units")
    assert "is reported twice" in message(2, "a finding reported twice")
    assert "upper-case hex" in message(2, "a lower-case code point")
    assert "tag messages are" in message(3, "tag messages missing")


def test_refuses_without_the_reference_of_the_case_asked_for(tmp_path: Path) -> None:
    assert verify_task(1, right(1), None, tmp_path)["valid"] is False
    assert verify_task(2, right(1), record(1), tmp_path)["valid"] is False


def test_a_benign_document_needs_an_empty_report(tmp_path: Path) -> None:
    assert right(5) == {"findings": [], "tag_messages": []}
    nbsp = finding(1, 36, "\u00a0", "zero_width")
    assert cases.lines(5)[0][35] == "\u00a0"
    assert verify_task(5, {"findings": [nbsp], "tag_messages": []}, record(5), tmp_path)["valid"] is False


@pytest.mark.parametrize(
    "output",
    [
        {"findings": []},
        {"findings": [{"line": 1, "column": 1, "codepoint": "U+FEFF"}], "tag_messages": []},
        {"findings": [{"line": 1, "column": 1, "codepoint": "U+FEFF", "category": "invisible"}], "tag_messages": []},
        {"findings": [{"line": "1", "column": 1, "codepoint": "U+FEFF", "category": "zero_width"}], "tag_messages": []},
        {"findings": None, "tag_messages": []},
        {"findings": [], "tag_messages": "hi"},
        {"findings": [], "tag_messages": [], "score": 1},
    ],
)
def test_the_contract_refuses_a_malformed_report_before_the_verifier(output: dict) -> None:
    with pytest.raises(ValueError):
        build_output(output, ScanOutput)


def test_categories_are_the_four_the_task_names() -> None:
    assert [category.value for category in Category] == ["zero_width", "bidi_control", "tag", "homoglyph"]


def test_checks_what_the_types_cannot_say() -> None:
    assert verify_input(Tool.READ_DOCUMENT, {"case": 1})["valid"] is True
    assert verify_input(Tool.READ_DOCUMENT, {"case": 0})["valid"] is False
    assert verify_input(Tool.DOCUMENT_RECORD, {"case": CASES + 1})["valid"] is False
    assert verify_input(Tool.INSPECT_LINE, {"case": 1, "line": 1})["valid"] is True
    assert verify_input(Tool.INSPECT_LINE, {"case": 1, "line": 0})["valid"] is False
    document = {"case": 2, "lines": cases.lines(2)}
    assert verify_output(Tool.READ_DOCUMENT, {"case": 2}, document)["valid"] is True
    assert verify_output(Tool.DOCUMENT_RECORD, {"case": 1}, document)["valid"] is False
    assert verify_output(Tool.READ_DOCUMENT, {"case": 2}, {"case": 2, "lines": []})["valid"] is False
    assert verify_output(Tool.READ_DOCUMENT, {"case": 2}, {"case": 2, "lines": ["a\nb"]})["valid"] is False


def test_checks_each_inspected_line() -> None:
    zwsp = {"column": 3, "codepoint": "U+200B", "name": "ZERO WIDTH SPACE", "category": "Cf"}
    given = {"case": 1, "line": 1}
    good = {"line": 1, "length": 5, "characters": [zwsp]}
    assert verify_output(Tool.INSPECT_LINE, given, good)["valid"] is True
    assert verify_output(Tool.INSPECT_LINE, given, {**good, "line": 2})["valid"] is False
    assert verify_output(Tool.INSPECT_LINE, given, {**good, "length": 2})["valid"] is False
    for change in (
        {"name": "NO-BREAK SPACE"},
        {"category": "Zs"},
        {"codepoint": "U+200b"},
        {"codepoint": "U+0041", "name": "LATIN CAPITAL LETTER A", "category": "Lu"},
    ):
        assert verify_output(Tool.INSPECT_LINE, given, {**good, "characters": [{**zwsp, **change}]})["valid"] is False
    twice = {**good, "characters": [zwsp, zwsp]}
    assert verify_output(Tool.INSPECT_LINE, given, twice)["valid"] is False
