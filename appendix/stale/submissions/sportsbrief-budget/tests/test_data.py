"""The bundled briefings: well formed, hashed as the rules record, and holding the cases the task is about."""

from __future__ import annotations

import itertools

import pytest

from plugin import rules
from plugin.data import BRIEFINGS


def sized(name: str) -> list[dict]:
    return rules.sized(BRIEFINGS[name])


@pytest.mark.parametrize("name", sorted(BRIEFINGS))
def test_each_briefing_is_well_formed_and_matches_its_recorded_hash(name: str) -> None:
    assert rules.briefing_problem(name, sized(name)) is None
    assert rules.sha256(sized(name)) == rules.DATA_SHA256[name]
    assert set(rules.DATA_SHA256) == set(BRIEFINGS)


def greedy(snippets: list[dict], budget: int, key) -> int:
    """The importance a greedy packer reaches, taking snippets in ``key`` order while they fit."""
    used = reached = 0
    for snippet in sorted(snippets, key=key):
        if used + snippet["tokens"] <= budget:
            used += snippet["tokens"]
            reached += snippet["importance"]
    return reached


def optimal_sets(snippets: list[dict], budget: int) -> list[tuple[str, ...]]:
    by_id = {snippet["id"]: snippet for snippet in snippets}
    best = rules.best(snippets, budget)[0]
    return [
        chosen
        for size in range(len(by_id) + 1)
        for chosen in itertools.combinations(sorted(by_id), size)
        if sum(by_id[name]["tokens"] for name in chosen) <= budget and sum(by_id[name]["importance"] for name in chosen) == best
    ]


def test_morning_brief_within_60_tokens_beats_most_important_first() -> None:
    snippets = sized("morning-brief")
    assert rules.best(snippets, 60) == (22, 59, ["s02", "s03", "s09"])
    assert greedy(snippets, 60, lambda s: (-s["importance"], s["id"])) == 18  # s01 (31 tokens) and s09
    assert "s01" not in rules.best(snippets, 60)[2]


def test_morning_brief_within_80_tokens_beats_both_greedy_packers() -> None:
    snippets = sized("morning-brief")
    assert rules.best(snippets, 80) == (28, 80, ["s01", "s02", "s03", "s04"])  # an exact fit
    assert greedy(snippets, 80, lambda s: (-s["importance"], s["id"])) == 25
    assert greedy(snippets, 80, lambda s: (-s["importance"] / s["tokens"], s["id"])) == 26


def test_late_night_within_45_tokens_has_two_best_selections() -> None:
    snippets = sized("late-night")
    assert rules.best(snippets, 45) == (14, 39, ["s02", "s08"])
    assert optimal_sets(snippets, 45) == [("s02", "s08"), ("s03", "s08")]


def test_weekend_within_60_tokens_has_two_best_selections_and_beats_both_greedy_packers() -> None:
    snippets = sized("weekend")
    assert rules.best(snippets, 60) == (29, 56, ["s01", "s02", "s03", "s06"])
    assert len(optimal_sets(snippets, 60)) == 2
    assert greedy(snippets, 60, lambda s: (-s["importance"], s["id"])) == 25
    assert greedy(snippets, 60, lambda s: (-s["importance"] / s["tokens"], s["id"])) == 28


def test_the_budget_boundaries() -> None:
    snippets = sized("weekend")
    assert rules.best(snippets, 0) == (0, 0, [])
    assert rules.best(snippets, 6) == (0, 0, []), "no snippet is 6 words or fewer: the best is to choose nothing"
    assert rules.best(snippets, 7) == (1, 7, ["s09"]), "the 7-word snippet is the only one that fits"
    assert rules.best(snippets, 9) == (8, 9, ["s01"]), "s01 (8 in 9 words) beats s09 (1 in 7)"
    assert rules.best(snippets, 10000) == (57, 158, [f"s{index:02d}" for index in range(1, 11)])
    assert "s05" not in rules.best(snippets, 20)[2], "a 30-token snippet never fits a 20-token budget"
