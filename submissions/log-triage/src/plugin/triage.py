"""read_log and incident: the log as the model sees it, and what actually went wrong."""

from __future__ import annotations

from pathlib import Path

from contract import CaseInput, IncidentOutput, LogOutput
from plugin.incidents import INCIDENTS, evidence_of, lines_of


def read_log(given: CaseInput, workspace: Path) -> LogOutput:
    lines = lines_of(given.case)
    return LogOutput(case=given.case, lines=lines, count=len(lines))


def incident(given: CaseInput, workspace: Path) -> IncidentOutput:
    """The task's reference tool: NanoAgent runs it out of the model's sight."""
    return IncidentOutput(
        case=given.case,
        lines=lines_of(given.case),
        fault=INCIDENTS[given.case].fault,
        evidence=evidence_of(given.case),
    )
