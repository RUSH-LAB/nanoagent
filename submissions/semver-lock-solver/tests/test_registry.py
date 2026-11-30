from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from slimconfig import plain_output

from contract import SolveInput
from plugin import read_registry
from plugin.registry import build_case
from verifier.rules import best_lock, parse
from verifier.task import as_lock, key_problem


@pytest.mark.parametrize("seed", range(1, 301))
def test_every_case_has_a_confirmed_answer_that_naive_picking_misses(seed: int) -> None:
    case = build_case(seed)
    assert key_problem(seed, case) is None
    names = sorted({release.package for release in case.releases})
    newest = {
        name: max((r.version for r in case.releases if r.package == name and not r.yanked), key=parse) for name in names
    }
    assert best_lock(case.requirements, case.releases) != newest


def test_cases_are_reproducible_to_the_byte() -> None:
    digest = hashlib.sha256(json.dumps(plain_output(build_case(1)), sort_keys=True).encode()).hexdigest()
    assert digest == hashlib.sha256(json.dumps(plain_output(build_case(1)), sort_keys=True).encode()).hexdigest()
    assert digest == "111a42bef5a452b0f03ff1fc8f5aca030552563cd6a996ce2a8c48243473a973"


def test_the_agent_never_sees_the_answer(tmp_path: Path) -> None:
    case = build_case(3)
    shown = plain_output(read_registry(SolveInput(3), tmp_path))
    assert "pins" not in shown and shown["releases"] == plain_output(case)["releases"]
    assert as_lock(case.pins)


@pytest.mark.parametrize("seed", [0, -1, 100_001])
def test_refuses_a_seed_out_of_range(seed: int) -> None:
    with pytest.raises(ValueError, match="seed"):
        build_case(seed)
