"""read_document shows the agent a case's document; document_record, the task's reference, shows the verifier."""

from __future__ import annotations

from pathlib import Path

from contract import CaseInput, DocumentOutput, RecordOutput
from plugin import cases


def read_document(given: CaseInput, workspace: Path) -> DocumentOutput:
    return DocumentOutput(case=given.case, lines=cases.lines(given.case))


def document_record(given: CaseInput, workspace: Path) -> RecordOutput:
    return RecordOutput(case=given.case, lines=cases.lines(given.case))
