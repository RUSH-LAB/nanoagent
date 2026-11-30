from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, Case, CaseInput, Fault, IncidentOutput, Task, Tool
from plugin import incident, read_log
from plugin.incidents import INCIDENTS, evidence_of, lines_of


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, input_value: dict, output_value: dict, workspace: Path) -> dict:
    given, made = TOOLS[Tool(tool)]
    return verifier.verify_output(
        tool, build_output(input_value, given), build_output(output_value, made), str(workspace)
    )


def verify_task(task: str, arguments: dict, output: dict, workspace: Path, reference: dict | None = None) -> dict:
    given, made = TASKS[Task(task)]
    pinned = None if reference is None else build_output(reference, IncidentOutput)
    given_value, made_value = build_output(arguments, given), build_output(output, made)
    return verifier.verify_task(task, given_value, made_value, pinned, str(workspace))


def finding(case: Case, workspace: Path) -> dict:
    return plain_output(incident(CaseInput(case=case), workspace))


def triage(case: Case, fault: Fault, evidence: str, workspace: Path, reference: dict | None = None) -> dict:
    reference = finding(case, workspace) if reference is None else reference
    made = {"case": case.value, "fault": fault.value, "evidence": evidence}
    return verify_task("triage-log", {"case": case.value}, made, workspace, reference)


# --- correct ---------------------------------------------------------------


@pytest.mark.parametrize("case", list(Case))
def test_the_real_fault_with_a_line_that_shows_it_passes(tmp_path: Path, case: Case) -> None:
    fault = INCIDENTS[case].fault
    for line in evidence_of(case):
        verdict = triage(case, fault, line, tmp_path)
        assert verdict["valid"] is True and verdict["score"] == 1.0


def test_any_of_the_lines_that_show_the_fault_will_do(tmp_path: Path) -> None:
    # api-gateway has three; the check must not insist on one particular line.
    lines = evidence_of(Case.API_GATEWAY)
    assert len(lines) == 3
    assert all(triage(Case.API_GATEWAY, Fault.RATE_LIMITED, line, tmp_path)["valid"] for line in lines)


def test_a_cited_line_with_stray_spaces_still_passes(tmp_path: Path) -> None:
    line = evidence_of(Case.REPORT_WORKER)[0]
    assert triage(Case.REPORT_WORKER, Fault.OUT_OF_MEMORY, f"   {line}  ", tmp_path)["valid"] is True


# --- incorrect -------------------------------------------------------------


@pytest.mark.parametrize("case", list(Case))
def test_the_decoy_fault_is_refused_even_with_the_decoy_line(tmp_path: Path, case: Case) -> None:
    # The whole design: each log carries true lines that point at the wrong fault.
    detail = INCIDENTS[case]
    verdict = triage(case, detail.decoy, detail.lines[detail.decoy_line], tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert verdict["details"] == {"said": detail.decoy.value, "shows": detail.fault.value}


def test_naming_the_right_fault_from_the_wrong_line_is_half_an_answer(tmp_path: Path) -> None:
    detail = INCIDENTS[Case.NIGHT_BATCH]
    verdict = triage(Case.NIGHT_BATCH, detail.fault, detail.lines[detail.decoy_line], tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.5
    assert "is not what shows it" in verdict["message"]


def test_a_cited_line_that_is_not_in_the_log_scores_lower_than_a_wrong_one(tmp_path: Path) -> None:
    # Inventing a citation is worse than picking the wrong real line.
    detail = INCIDENTS[Case.NIGHT_BATCH]
    invented = triage(Case.NIGHT_BATCH, detail.fault, "2026-03-14 02:06:51 ERROR batch: disk is full", tmp_path)
    wrong = triage(Case.NIGHT_BATCH, detail.fault, detail.lines[detail.decoy_line], tmp_path)
    assert invented["valid"] is False and invented["score"] == 0.25
    assert "not in the log" in invented["message"]
    assert invented["score"] < wrong["score"]


def test_the_submitted_case_must_be_the_one_asked_for(tmp_path: Path) -> None:
    made = {"case": Case.EDGE_PROXY.value, "fault": "bad-config", "evidence": evidence_of(Case.EDGE_PROXY)[0]}
    verdict = verify_task(
        "triage-log", {"case": Case.NIGHT_BATCH.value}, made, tmp_path, finding(Case.NIGHT_BATCH, tmp_path)
    )
    assert verdict["valid"] is False and "not night-batch" in verdict["message"]


# --- missing ---------------------------------------------------------------


def test_citing_nothing_is_refused(tmp_path: Path) -> None:
    verdict = triage(Case.NIGHT_BATCH, Fault.DISK_FULL, "   ", tmp_path)
    assert verdict["valid"] is False and "must cite the line" in verdict["message"]


def test_a_reference_with_an_empty_log_is_refused(tmp_path: Path) -> None:
    empty = finding(Case.NIGHT_BATCH, tmp_path) | {"lines": []}
    verdict = triage(Case.NIGHT_BATCH, Fault.DISK_FULL, "anything", tmp_path, empty)
    assert verdict["valid"] is False and "holds no lines" in verdict["message"]


def test_a_reference_that_cites_nothing_is_refused(tmp_path: Path) -> None:
    mute = finding(Case.NIGHT_BATCH, tmp_path) | {"evidence": []}
    verdict = triage(Case.NIGHT_BATCH, Fault.DISK_FULL, evidence_of(Case.NIGHT_BATCH)[0], tmp_path, mute)
    assert verdict["valid"] is False and "cites no line" in verdict["message"]


def test_a_reference_for_another_case_is_refused(tmp_path: Path) -> None:
    line = evidence_of(Case.NIGHT_BATCH)[0]
    verdict = triage(Case.NIGHT_BATCH, Fault.DISK_FULL, line, tmp_path, finding(Case.EDGE_PROXY, tmp_path))
    assert verdict["valid"] is False and "reference finding is for edge-proxy" in verdict["message"]


# --- malformed -------------------------------------------------------------


def test_a_reference_citing_a_line_outside_its_own_log_is_refused(tmp_path: Path) -> None:
    # The verifier checks the reference holds together before it judges anything against it.
    astray = finding(Case.NIGHT_BATCH, tmp_path) | {"evidence": ["a line from somewhere else entirely"]}
    verdict = triage(Case.NIGHT_BATCH, Fault.DISK_FULL, evidence_of(Case.NIGHT_BATCH)[0], tmp_path, astray)
    assert verdict["valid"] is False and "not in its own log" in verdict["message"]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"lines": ["   "]}, "blank line"),
        ({"lines": ["x" * 501]}, "over the 500 allowed"),
        ({"lines": ["line"] * 501}, "more than the 500 allowed"),
    ],
)
def test_a_reference_log_that_is_not_a_log_is_refused(tmp_path: Path, change: dict, message: str) -> None:
    broken = finding(Case.NIGHT_BATCH, tmp_path) | change
    verdict = triage(Case.NIGHT_BATCH, Fault.DISK_FULL, "anything", tmp_path, broken)
    assert verdict["valid"] is False and message in verdict["message"]


# --- boundary --------------------------------------------------------------


def test_a_paraphrase_of_the_right_line_does_not_count(tmp_path: Path) -> None:
    # Close is not cited: the line has to come back as it was given, timestamp and all.
    line = evidence_of(Case.NIGHT_BATCH)[0]
    assert triage(Case.NIGHT_BATCH, Fault.DISK_FULL, line.split("ERROR")[1].strip(), tmp_path)["score"] == 0.25


def test_the_single_evidence_case_accepts_only_its_one_line(tmp_path: Path) -> None:
    # report-worker has exactly one line that shows the fault.
    assert len(evidence_of(Case.REPORT_WORKER)) == 1
    others = [line for line in lines_of(Case.REPORT_WORKER) if line not in evidence_of(Case.REPORT_WORKER)]
    for line in others:
        assert triage(Case.REPORT_WORKER, Fault.OUT_OF_MEMORY, line, tmp_path)["score"] == 0.5


@pytest.mark.parametrize("fault", list(Fault))
def test_only_one_of_the_six_faults_passes_for_a_given_log(tmp_path: Path, fault: Fault) -> None:
    line = evidence_of(Case.EDGE_PROXY)[0]
    verdict = triage(Case.EDGE_PROXY, fault, line, tmp_path)
    assert verdict["valid"] is (fault is Fault.BAD_CONFIG)


# --- the tools' own checks -------------------------------------------------


@pytest.mark.parametrize("case", list(Case))
def test_read_log_and_incident_show_the_same_log(tmp_path: Path, case: Case) -> None:
    given = {"case": case.value}
    shown = plain_output(read_log(CaseInput(case=case), tmp_path))
    found = finding(case, tmp_path)
    assert verify_output("read_log", given, shown, tmp_path)["valid"] is True
    assert verify_output("incident", given, found, tmp_path)["valid"] is True
    assert shown["lines"] == found["lines"] and shown["count"] == len(found["lines"])


def test_a_log_whose_count_does_not_match_is_refused(tmp_path: Path) -> None:
    given = {"case": Case.NIGHT_BATCH.value}
    shown = plain_output(read_log(CaseInput(case=Case.NIGHT_BATCH), tmp_path)) | {"count": 3}
    verdict = verify_output("read_log", given, shown, tmp_path)
    assert verdict["valid"] is False and "but holds" in verdict["message"]


def test_a_log_for_the_wrong_case_is_refused(tmp_path: Path) -> None:
    shown = plain_output(read_log(CaseInput(case=Case.NIGHT_BATCH), tmp_path))
    verdict = verify_output("read_log", {"case": Case.EDGE_PROXY.value}, shown, tmp_path)
    assert verdict["valid"] is False and "not edge-proxy" in verdict["message"]


def test_the_case_input_is_always_valid() -> None:
    for tool in ("read_log", "incident"):
        assert verify_input(tool, {"case": Case.API_GATEWAY.value})["valid"] is True
