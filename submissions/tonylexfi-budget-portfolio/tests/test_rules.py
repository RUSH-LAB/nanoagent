from dataclasses import replace

from contract import Case, CaseInput
from plugin.read_case import read_case
from verifier.rules import expected


def test_free_source_is_feasible_at_zero_budget(tmp_path):
    data = read_case(CaseInput(Case.BOUNDARY), tmp_path)
    assert expected(replace(data, required_targets=["demand"])) == {
        "rows": [{"source_id": "H"}],
        "feasible": True,
        "total_cost": 0,
        "total_value": 0,
    }


def test_empty_selection_can_satisfy_empty_requirements(tmp_path):
    data = read_case(CaseInput(Case.BOUNDARY), tmp_path)
    assert expected(replace(data, max_sources=0, required_targets=[])) == {
        "rows": [],
        "feasible": True,
        "total_cost": 0,
        "total_value": 0,
    }


def test_cost_then_lexical_ties(tmp_path):
    data = read_case(CaseInput(Case.STANDARD), tmp_path)
    a = replace(data.candidates[0], id="A", cost=2, value=7, targets=["x"])
    b = replace(a, id="B", cost=1)
    c = replace(b, id="C")
    answer = expected(replace(data, candidates=[a, b, c], required_targets=["x"], max_sources=1))
    assert answer["rows"] == [{"source_id": "B"}]


def test_unverified_high_value_source_is_never_used(tmp_path):
    data = read_case(CaseInput(Case.STANDARD), tmp_path)
    assert expected(replace(data, candidates=[data.candidates[5]]))["feasible"] is False
