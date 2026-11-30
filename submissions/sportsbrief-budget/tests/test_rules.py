"""The rules: tokens, sizing, the best selection (checked against an independent dynamic program) and the
data checks; and the verifier's copy of the rules is byte-for-byte the tools'."""

from __future__ import annotations

from pathlib import Path

import pytest

from plugin import rules

ROOT = Path(__file__).resolve().parents[1]


def test_the_verifier_runs_the_very_rules_the_tools_use() -> None:
    assert (ROOT / "verifier" / "rules.py").read_bytes() == (ROOT / "src" / "plugin" / "rules.py").read_bytes()


def test_tokens_are_whitespace_separated_words() -> None:
    assert rules.tokens("Harbor Lynx 103, Lakeside Cranes 97: Okafor 28 points.") == 9  # punctuation sticks to its word
    assert rules.tokens("  two   words  ") == 2
    assert rules.tokens("") == 0


def snippet(name: str, importance: int, words: int) -> dict:
    return {"id": name, "importance": importance, "text": " ".join(["w"] * words)}


def test_sized_orders_by_id_and_counts_tokens() -> None:
    sized = rules.sized([snippet("s02", 3, 4), snippet("s01", 5, 2)])
    assert sized == [
        {"id": "s01", "importance": 5, "tokens": 2, "text": "w w"},
        {"id": "s02", "importance": 3, "tokens": 4, "text": "w w w w"},
    ]


TRAP = rules.sized([snippet("s01", 10, 30), snippet("s02", 7, 25), snippet("s03", 7, 25), snippet("s04", 1, 60)])


def test_best_is_not_the_greedy_choice() -> None:
    assert rules.best(TRAP, 50) == (14, 50, ["s02", "s03"])  # not s01, the most important and the best per token
    assert rules.best(TRAP, 55) == (17, 55, ["s01", "s02"])
    assert rules.best(TRAP, 30) == (10, 30, ["s01"])
    assert rules.best(TRAP, 29) == (7, 25, ["s02"])
    assert rules.best(TRAP, 0) == (0, 0, [])
    assert rules.best(TRAP, 10000) == (25, 140, ["s01", "s02", "s03", "s04"])
    assert rules.best([], 100) == (0, 0, [])


def test_best_breaks_ties_by_fewer_tokens_then_by_id_order() -> None:
    sized = rules.sized([snippet("s01", 5, 10), snippet("s02", 5, 8), snippet("s03", 5, 8)])
    assert rules.best(sized, 9) == (5, 8, ["s02"])  # the same importance in fewer tokens, and s02 before s03
    assert rules.best(sized, 16) == (10, 16, ["s02", "s03"])
    assert rules.best(sized, 26) == (15, 26, ["s01", "s02", "s03"])


def dynamic_best(snippets: list[dict], budget: int) -> int:
    """An independent 0/1 knapsack by dynamic programming: the most importance within the budget."""
    table = [0] * (budget + 1)
    for item in snippets:
        for used in range(budget, item["tokens"] - 1, -1):
            table[used] = max(table[used], table[used - item["tokens"]] + item["importance"])
    return max(table)


@pytest.mark.parametrize("budget", [0, 7, 19, 33, 48, 64, 90, 120, 500])
def test_best_agrees_with_dynamic_programming(budget: int) -> None:
    values = [(3, 7), (9, 19), (4, 5), (8, 23), (6, 12), (10, 29), (2, 3), (7, 16), (5, 11), (1, 2), (9, 21), (3, 6)]
    sized = rules.sized([snippet(f"s{index + 1:02d}", importance, words) for index, (importance, words) in enumerate(values)])
    importance, tokens, ids = rules.best(sized, budget)
    assert importance == dynamic_best(sized, budget)
    by_id = {item["id"]: item for item in sized}
    assert tokens == sum(by_id[name]["tokens"] for name in ids) <= budget
    assert importance == sum(by_id[name]["importance"] for name in ids)


def test_briefing_problem_names_what_is_wrong() -> None:
    assert rules.briefing_problem("evening", []) == "'evening' is not a bundled briefing"
    assert rules.briefing_problem("weekend", []) == "the briefing holds no snippet"
    good = rules.sized([snippet("s01", 5, 3)])[0]
    assert rules.briefing_problem("weekend", [good, dict(good)]) == "a snippet id appears twice"
    assert rules.briefing_problem("weekend", [{**good, "id": "x1"}]) == "'x1' is not a snippet id (s followed by two digits)"
    assert rules.briefing_problem("weekend", [{**good, "importance": 11}]) == "s01's importance is not 1 to 10"
    assert rules.briefing_problem("weekend", [{**good, "tokens": 4}]) == "s01's tokens are not its words"
    later = rules.sized([snippet("s02", 5, 3)])[0]
    assert rules.briefing_problem("weekend", [later, good]) == "the snippets are not in id order"
    assert rules.briefing_problem("weekend", rules.sized([snippet(f"s{index:02d}", 1, 1) for index in range(1, 14)])) == "the briefing holds more than 12 snippets"
    assert rules.briefing_problem("weekend", [good]).startswith("the snippets are not the bundled briefing weekend: sha256 ")
