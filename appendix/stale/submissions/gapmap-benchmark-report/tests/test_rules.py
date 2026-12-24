"""The rules one at a time: failed runs ignored (B1), sufficiency (B2), the lower median of each metric on its
own (B3), the half-up speedup (B4), strict wins (B5) and one row per size (B6), plus the checks on a log and
on min_runs, and integer arithmetic throughout."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from plugin.rules import (
    count_problem,
    lower_median,
    method_summary,
    min_runs_problem,
    report,
    runs_problem,
    speedup_pct,
)

RULES = Path(__file__).resolve().parents[1] / "src" / "plugin" / "rules.py"


def run(run_id: str, method: str, size: int, wall: int, peak: int, tokens: int, status: str = "ok") -> dict:
    return {"run_id": run_id, "method": method, "corpus_size": size, "status": status, "wall_ms": wall, "peak_mb": peak, "tokens": tokens}


def test_b1_ignores_failed_runs_entirely() -> None:
    runs = [run("R1", "naive", 10, 100, 10, 10), run("R2", "naive", 10, 1, 1, 1, "failed")]
    assert report(runs, 1)[0]["naive"] == {"runs": 1, "wall_ms": 100, "peak_mb": 10, "tokens": 10}


def test_b2_reports_medians_only_for_a_sufficient_group() -> None:
    group = [run("R1", "lsh", 10, 5, 5, 5), run("R2", "lsh", 10, 7, 7, 7)]
    assert method_summary(group, 2) == {"runs": 2, "wall_ms": 5, "peak_mb": 5, "tokens": 5}
    assert method_summary(group, 3) == {"runs": 2, "wall_ms": None, "peak_mb": None, "tokens": None}
    assert method_summary([], 1) == {"runs": 0, "wall_ms": None, "peak_mb": None, "tokens": None}


@pytest.mark.parametrize(("values", "median"), [([3, 5, 8, 9], 5), ([9, 3, 8, 5], 5), ([7], 7), ([4, 1, 9], 4), ([2, 2], 2), ([10, 1], 1)])
def test_b3_takes_the_lower_median(values: list, median: int) -> None:
    assert lower_median(values) == median


def test_b3_sorts_each_metric_on_its_own() -> None:
    group = [run("R1", "naive", 10, 100, 30, 20), run("R2", "naive", 10, 200, 10, 30), run("R3", "naive", 10, 300, 20, 10)]
    assert method_summary(group, 1) == {"runs": 3, "wall_ms": 200, "peak_mb": 20, "tokens": 20}


@pytest.mark.parametrize(("naive", "lsh", "pct"), [(201, 200, 101), (200, 200, 100), (900, 1000, 90), (2010, 400, 503), (1990, 400, 498), (3, 2, 150), (1, 3, 33), (5, 3, 167)])
def test_b4_rounds_the_speedup_half_up(naive: int, lsh: int, pct: int) -> None:
    assert speedup_pct(naive, lsh) == pct


def test_b5_lsh_wins_only_strictly_on_every_metric() -> None:
    base = [run("R1", "naive", 10, 100, 100, 100)]
    assert report([*base, run("R2", "lsh", 10, 50, 50, 50)], 1)[0]["lsh_wins"] is True
    assert report([*base, run("R2", "lsh", 10, 50, 50, 100)], 1)[0]["lsh_wins"] is False, "a tie"
    assert report([*base, run("R2", "lsh", 10, 50, 150, 50)], 1)[0]["lsh_wins"] is False


def test_b4_and_b5_need_both_groups_sufficient() -> None:
    row = report([run("R1", "naive", 10, 100, 100, 100)], 1)[0]
    assert row["lsh"]["runs"] == 0 and row["speedup_pct"] is None and row["lsh_wins"] is False


def test_b6_gives_one_row_per_size_ascending_failed_sizes_included() -> None:
    runs = [run("R1", "naive", 30, 1, 1, 1), run("R2", "lsh", 10, 1, 1, 1), run("R3", "naive", 20, 1, 1, 1, "failed")]
    rows = report(runs, 1)
    assert [row["corpus_size"] for row in rows] == [10, 20, 30]
    assert rows[1]["naive"]["runs"] == 0 and rows[1]["naive"]["wall_ms"] is None and rows[1]["speedup_pct"] is None


@pytest.mark.parametrize(("value", "words"), [(0, "not positive"), (-3, "not positive"), (True, "not an int"), (2.0, "not an int"), ("5", "not an int")])
def test_count_problem_wants_a_positive_int(value, words: str) -> None:
    assert words in count_problem(value)
    assert count_problem(1) is None


@pytest.mark.parametrize("value", [0, 11, True, 3.0, "3", None])
def test_min_runs_problem_wants_an_int_from_1_to_10(value) -> None:
    assert "min_runs must be an int from 1 to 10" in min_runs_problem(value)
    assert min_runs_problem(1) is None and min_runs_problem(10) is None


@pytest.mark.parametrize(
    ("runs", "words"),
    [
        ([run("R1", "fast", 10, 1, 1, 1)], "method 'fast' is not one of naive, lsh"),
        ([run("R1", "lsh", 10, 1, 1, 1, "crashed")], "status 'crashed' is not one of ok, failed"),
        ([run("R1", "lsh", 0, 1, 1, 1)], "corpus_size is not positive: 0"),
        ([run("R1", "lsh", 10, -5, 1, 1)], "wall_ms is not positive: -5"),
        ([run("R1", "lsh", 10, 1, 1.5, 1)], "peak_mb is not an int: 1.5"),
        ([run("R1", "lsh", 10, 1, 1, True)], "tokens is not an int: True"),
        ([run("R1", "lsh", 10, 1, 1, 1), run("R1", "lsh", 10, 1, 1, 1)], "run id 'R1' is listed more than once"),
        ([run("R2", "lsh", 10, 1, 1, 1), run("R1", "lsh", 10, 1, 1, 1)], "run ids are not sorted ascending: 'R2' comes before 'R1'"),
        ([run("", "lsh", 10, 1, 1, 1)], "is not a non-empty string"),
    ],
)
def test_runs_problem_names_what_is_wrong(runs: list, words: str) -> None:
    assert words in runs_problem(runs)


def test_the_rules_use_integer_arithmetic_only() -> None:
    tree = ast.parse(RULES.read_text(encoding="utf-8"))
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, float)]
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.BinOp | ast.AugAssign) and isinstance(node.op, ast.Div)]
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id == "float"]
