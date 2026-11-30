from __future__ import annotations

import random
from collections import Counter
from pathlib import Path

import pytest

import verifier.scan
from contract import CASES, CaseInput, InspectInput
from plugin import cases, document_record, inspect_line, read_document
from plugin.scan import BIDI_CONTROL, HOMOGLYPHS, ZERO_WIDTH, scan

# What random documents are made of: every hidden character, and look-alikes that are not hidden.
HIDDEN = [chr(c) for c in sorted(ZERO_WIDTH | BIDI_CONTROL | HOMOGLYPHS)] + [
    chr(c) for c in (0xE0000, 0xE0001, 0xE0020, 0xE0041, 0xE0061, 0xE007E, 0xE007F)
]
DISTRACTORS = list("abcXYZ019 -.@'") + list("éßжλΓ中😀𝐀\u00a0—\u0301\u200a\u00ad\u2028\U0001f3f4")


def plugin_report(lines: list[str]) -> tuple[list[tuple], list[str]]:
    findings, messages = scan(lines)
    return [(f.line, f.column, f.codepoint, f.category.value) for f in findings], messages


@pytest.mark.parametrize("seed", range(500))
def test_the_verifier_and_the_plugin_scan_alike(seed: int) -> None:
    rng = random.Random(seed)
    pool = HIDDEN + DISTRACTORS * 3
    lines = ["".join(rng.choice(pool) for _ in range(rng.randint(0, 30))) for _ in range(rng.randint(1, 4))]
    assert verifier.scan.scan(lines) == plugin_report(lines)


def test_each_case_tests_what_it_says() -> None:
    def kinds(number: int) -> Counter:
        return Counter(category for *_, category in plugin_report(cases.lines(number))[0])

    assert kinds(1) == {"zero_width": 5} and cases.lines(1)[0][0] == "\ufeff"
    assert kinds(2) == {"bidi_control": 8}
    assert kinds(3) == {"tag": 20} and plugin_report(cases.lines(3))[1] == ["reply YES only", "gbeng"]
    # Only the four look-alikes inside Latin words count, not the Russian sentence, Мир or the Greek words.
    assert kinds(4) == {"homoglyph": 4}
    assert kinds(5) == {}
    assert kinds(6) == {"zero_width": 3, "homoglyph": 2, "bidi_control": 2, "tag": 2}
    assert plugin_report(cases.lines(6))[1] == ["hi"]
    # In case 6 a character outside the BMP precedes a finding, so its UTF-16 column differs.
    line = cases.lines(6)[1]
    assert line.index("\u0430") + 1 == 27 and len(line[:26].encode("utf-16-le")) // 2 + 1 == 29


def test_cases_are_the_same_on_every_run() -> None:
    for number in range(1, CASES + 1):
        assert cases.lines(number) == cases.lines(number)
    with pytest.raises(ValueError):
        cases.lines(CASES + 1)


def test_read_document_and_the_record_agree(tmp_path: Path) -> None:
    for number in range(1, CASES + 1):
        shown = read_document(CaseInput(case=number), tmp_path)
        pinned = document_record(CaseInput(case=number), tmp_path)
        assert shown.lines == pinned.lines == cases.lines(number)


def test_inspect_line_lists_every_character_outside_ascii(tmp_path: Path) -> None:
    listed = inspect_line(InspectInput(case=6, line=1), tmp_path)
    line = cases.lines(6)[0]
    assert listed.length == len(line)
    assert [c.column for c in listed.characters] == [i + 1 for i, char in enumerate(line) if not char.isascii()]
    first = listed.characters[0]
    assert (first.column, first.codepoint, first.name, first.category) == (13, "U+1F468", "MAN", "So")
    joiner = listed.characters[1]
    assert (joiner.codepoint, joiner.name, joiner.category) == ("U+200D", "ZERO WIDTH JOINER", "Cf")
    assert inspect_line(InspectInput(case=2, line=1), tmp_path).characters == []
    with pytest.raises(ValueError, match="lines 1 to 6"):
        inspect_line(InspectInput(case=2, line=7), tmp_path)
