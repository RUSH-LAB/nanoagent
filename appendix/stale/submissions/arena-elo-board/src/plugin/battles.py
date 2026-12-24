"""read_battles shows the agent a case's battle log; battle_record, the task's reference, is the same log."""

from __future__ import annotations

from pathlib import Path

from contract import BattlesOutput, CaseInput
from plugin import cases


def read_battles(given: CaseInput, workspace: Path) -> BattlesOutput:
    return cases.battle_record(given.case)


def battle_record(given: CaseInput, workspace: Path) -> BattlesOutput:
    return cases.battle_record(given.case)
