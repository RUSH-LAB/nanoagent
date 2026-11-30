from __future__ import annotations

import itertools
import random
from pathlib import Path

import pytest
from answers import answer
from slimconfig import build_output, plain_output

import verifier
from contract import CASES, Battle, BattleInput, BattlesOutput, CaseInput, LeaderboardOutput, Outcome
from plugin import apply_battle, battle_record, cases, read_battles
from verifier.elo import replay

VOTES = ["model_a", "model_b", "tie", "tie (bothbad)"]
JUNK = ["draw", "", "Model_A", "model_c"]


def random_record(rng: random.Random) -> BattlesOutput:
    models = rng.sample(["aurora", "basil", "cedar", "dune", "ember", "fjord", "garnet"], rng.randint(2, 7))
    battles = []
    for position in range(rng.randint(0, 35)):
        a, b = rng.choice(models), rng.choice(models)
        winner = rng.choice(VOTES * 6 + JUNK)
        # Now and then a battle_id logged before.
        battle_id = f"r{rng.randint(0, position)}" if position and rng.random() < 0.1 else f"r{position}"
        battles.append(Battle(battle_id=battle_id, model_a=a, model_b=b, winner=winner))
    return BattlesOutput(
        case=1,
        initial_rating=rng.choice([1000.0, 1200.0, 1500.0]),
        k_factor=rng.choice([8.0, 16.0, 24.0, 32.0, 40.0]),
        battles=battles,
    )


@pytest.mark.parametrize("seed", range(300))
def test_the_verifier_replays_as_an_agent_with_the_tools_does(seed: int, tmp_path: Path) -> None:
    record = random_record(random.Random(seed))
    agent = answer(record)
    rows, skipped = replay(record)
    # Same arithmetic in the same order, so the ratings agree to the last bit.
    assert agent == {"leaderboard": rows, "skipped": skipped}
    pinned = build_output(plain_output(record), BattlesOutput)
    verdict = verifier.verify_task(
        "rank-arena", CaseInput(case=1), build_output(agent, LeaderboardOutput), pinned, str(tmp_path)
    )
    assert verdict["valid"] is True


def test_apply_battle_is_the_elo_update(tmp_path: Path) -> None:
    even = apply_battle(BattleInput(1000.0, 1000.0, Outcome.A_WINS, 32.0), tmp_path)
    assert (even.expected_a, even.new_rating_a, even.new_rating_b) == (0.5, 1016.0, 984.0)
    tie = apply_battle(BattleInput(1000.0, 1000.0, Outcome.TIE, 32.0), tmp_path)
    assert (tie.new_rating_a, tie.new_rating_b) == (1000.0, 1000.0)
    upset = apply_battle(BattleInput(1000.0, 1400.0, Outcome.A_WINS, 32.0), tmp_path)
    assert upset.expected_a == pytest.approx(1 / 11)
    assert upset.new_rating_a == pytest.approx(1000 + 32 * 10 / 11)
    assert upset.new_rating_a + upset.new_rating_b == pytest.approx(2400.0)
    for bad in (BattleInput(1000.0, 1000.0, Outcome.TIE, 0.0), BattleInput(float("inf"), 1000.0, Outcome.TIE, 32.0)):
        with pytest.raises(ValueError):
            apply_battle(bad, tmp_path)


def test_read_battles_shows_the_reference_log(tmp_path: Path) -> None:
    for number in range(1, CASES + 1):
        assert read_battles(CaseInput(case=number), tmp_path) == battle_record(CaseInput(case=number), tmp_path)
    with pytest.raises(ValueError):
        cases.battle_record(CASES + 1)


def test_each_case_tests_what_it_says() -> None:
    def board(number: int) -> tuple[list[dict], list[str]]:
        return replay(cases.battle_record(number))

    first, fourth = cases.battle_record(1), cases.battle_record(4)
    assert sorted(first.battles, key=lambda b: b.battle_id) == sorted(fourth.battles, key=lambda b: b.battle_id)
    assert first.battles != fourth.battles
    assert abs(board(1)[0][0]["rating"] - board(4)[0][0]["rating"]) > 1
    assert {"tie", "tie (bothbad)"} <= {battle.winner for battle in cases.battle_record(2).battles}
    assert board(3)[1] == ["j02", "j03", "j05", "j06", "j01", "j04"]
    equal = [row["model"] for row in board(5)[0] if row["rating"] == 1016.0]
    assert equal == ["aurora-7b", "basil-13b", "dune-8x7b"]
    sixth = cases.battle_record(6)
    assert (len(board(6)[0]), len(sixth.battles), sixth.k_factor, sixth.initial_rating) == (8, 42, 16.0, 1500.0)


@pytest.mark.parametrize("number", range(1, CASES + 1))
def test_ratings_in_a_case_are_equal_or_far_apart(number: int) -> None:
    """So the tolerance never decides an order: two ratings are the same float or more than 1e-3 apart."""
    ratings = sorted(row["rating"] for row in replay(cases.battle_record(number))[0])
    for low, high in itertools.pairwise(ratings):
        assert low == high or high - low > 1e-3
