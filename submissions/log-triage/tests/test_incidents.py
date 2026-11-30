"""The invariants the design rests on: every log really does carry a decoy, the decoy is not the
answer, and the lines said to show the fault are lines of that log."""

from __future__ import annotations

import pytest

from contract import Case, Fault
from plugin.incidents import INCIDENTS, evidence_of, lines_of
from verifier.checks import lines_problem


def test_every_case_has_an_incident() -> None:
    assert set(INCIDENTS) == set(Case)


def test_no_two_cases_share_a_fault() -> None:
    # Otherwise the case name alone would start to give the answer away.
    faults = [detail.fault for detail in INCIDENTS.values()]
    assert len(set(faults)) == len(faults)


@pytest.mark.parametrize("case", list(Case))
def test_each_log_is_a_log(case: Case) -> None:
    assert lines_problem(lines_of(case), "the log") is None


@pytest.mark.parametrize("case", list(Case))
def test_the_lines_that_show_the_fault_are_lines_of_that_log(case: Case) -> None:
    assert evidence_of(case)
    assert set(evidence_of(case)) <= set(lines_of(case))


@pytest.mark.parametrize("case", list(Case))
def test_every_log_carries_a_decoy_that_is_not_the_answer(case: Case) -> None:
    # Without this the task is keyword matching, not reading.
    detail = INCIDENTS[case]
    assert detail.decoy is not detail.fault
    assert detail.decoy_line in range(len(detail.lines))
    assert detail.lines[detail.decoy_line] not in evidence_of(case)


@pytest.mark.parametrize("case", list(Case))
def test_the_decoy_line_really_reads_like_its_decoy_fault(case: Case) -> None:
    # A decoy only works if it is a plausible sighting of the other fault.
    reads_like = {
        Fault.TIMEOUT: ("timed out", "timeout"),
        Fault.AUTH_REJECTED: ("401", "token", "refused credentials"),
        Fault.DISK_FULL: ("no space", "100% used"),
        Fault.RATE_LIMITED: ("429", "quota"),
        Fault.BAD_CONFIG: ("directive", "configuration"),
        Fault.OUT_OF_MEMORY: ("out of memory", "anon-rss"),
    }
    detail = INCIDENTS[case]
    line = detail.lines[detail.decoy_line].lower()
    assert any(word in line for word in reads_like[detail.decoy]), line


@pytest.mark.parametrize("case", list(Case))
def test_the_lines_that_show_the_fault_name_it(case: Case) -> None:
    names = {
        Fault.DISK_FULL: ("no space", "100% used"),
        Fault.RATE_LIMITED: ("429", "quota"),
        Fault.OUT_OF_MEMORY: ("out of memory",),
        Fault.BAD_CONFIG: ("directive", "configuration reload failed"),
        Fault.AUTH_REJECTED: ("401",),
        Fault.TIMEOUT: ("timed out",),
    }
    detail = INCIDENTS[case]
    for line in evidence_of(case):
        assert any(word in line.lower() for word in names[detail.fault]), line


@pytest.mark.parametrize("case", list(Case))
def test_no_line_is_repeated_where_it_would_make_a_citation_ambiguous(case: Case) -> None:
    # A line that shows the fault must appear once, or citing it could mean two different places.
    lines = lines_of(case)
    for line in evidence_of(case):
        assert lines.count(line) == 1, line


def test_the_logs_are_fixed_text_so_two_reads_agree() -> None:
    for case in Case:
        assert lines_of(case) == lines_of(case)
        assert evidence_of(case) == evidence_of(case)
