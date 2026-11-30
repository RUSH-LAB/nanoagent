"""Leaderboards an agent could submit: the right one, built with the tools as the instructions say, and
wrong ones, each changing one step."""

from __future__ import annotations

from pathlib import Path

from contract import BattleInput, BattlesOutput, Outcome
from plugin import apply_battle

OUTCOMES = {
    "model_a": Outcome.A_WINS,
    "model_b": Outcome.B_WINS,
    "tie": Outcome.TIE,
    "tie (bothbad)": Outcome.TIE,
}
WORKSPACE = Path(".")


def answer(
    record: BattlesOutput,
    *,
    k_factor: float | None = None,
    initial_rating: float | None = None,
    sort_log: bool = False,
    duplicates: str = "first",
    keep_self_play: bool = False,
    outcomes: dict[str, Outcome] = OUTCOMES,
    from_start: bool = False,
    rank_by_wins: bool = False,
    names_reversed: bool = False,
    list_skipped_models: bool = False,
    round_ratings: bool = False,
    drop_last_row: bool = False,
    forget_skipped: bool = False,
) -> dict:
    """The leaderboard the instructions give, or with one step changed by a keyword."""
    k = record.k_factor if k_factor is None else k_factor
    initial = record.initial_rating if initial_rating is None else initial_rating
    log = sorted(record.battles, key=lambda battle: battle.battle_id) if sort_log else list(record.battles)
    ids = [battle.battle_id for battle in log]

    valid, skipped = [], []
    for position, battle in enumerate(log):
        if duplicates == "first":
            repeated = battle.battle_id in ids[:position]
        elif duplicates == "last":
            repeated = battle.battle_id in ids[position + 1 :]
        else:
            repeated = False
        if repeated or (battle.model_a == battle.model_b and not keep_self_play) or battle.winner not in outcomes:
            skipped.append(battle.battle_id)
        else:
            valid.append(battle)

    ratings: dict[str, float] = {}
    tally: dict[str, list[int]] = {}
    for battle in valid:
        for model in (battle.model_a, battle.model_b):
            ratings.setdefault(model, initial)
            tally.setdefault(model, [0, 0, 0])
    start = dict(ratings)
    deltas = dict.fromkeys(ratings, 0.0)
    for battle in valid:
        a, b, outcome = battle.model_a, battle.model_b, outcomes[battle.winner]
        before = start if from_start else ratings
        step = apply_battle(BattleInput(before[a], before[b], outcome, k), WORKSPACE)
        if from_start:
            deltas[a] += step.new_rating_a - start[a]
            deltas[b] += step.new_rating_b - start[b]
        else:
            ratings[a], ratings[b] = step.new_rating_a, step.new_rating_b
        if outcome is Outcome.TIE:
            tally[a][2] += 1
            tally[b][2] += 1
        else:
            winner, loser = (a, b) if outcome is Outcome.A_WINS else (b, a)
            tally[winner][0] += 1
            tally[loser][1] += 1
    if from_start:
        ratings = {model: start[model] + deltas[model] for model in ratings}
    if list_skipped_models:
        for battle in record.battles:
            for model in (battle.model_a, battle.model_b):
                ratings.setdefault(model, initial)
                tally.setdefault(model, [0, 0, 0])

    models = sorted(ratings, reverse=names_reversed)
    if rank_by_wins:
        models.sort(key=lambda model: -tally[model][0])
    else:
        models.sort(key=lambda model: -ratings[model])
    rows = [
        {
            "rank": rank,
            "model": model,
            "rating": round(ratings[model], 2) if round_ratings else ratings[model],
            "wins": tally[model][0],
            "losses": tally[model][1],
            "ties": tally[model][2],
            "battles": sum(tally[model]),
        }
        for rank, model in enumerate(models, start=1)
    ]
    if drop_last_row:
        rows = rows[:-1]
    return {"leaderboard": rows, "skipped": [] if forget_skipped else skipped}


WITHOUT_BOTHBAD = {vote: outcome for vote, outcome in OUTCOMES.items() if vote != "tie (bothbad)"}
TIES_FOR_B = {**OUTCOMES, "tie": Outcome.B_WINS, "tie (bothbad)": Outcome.B_WINS}
UNKNOWN_AS_TIES = {**OUTCOMES, "draw": Outcome.TIE, "model_c": Outcome.TIE}

# Each wrong way to build the leaderboard, as the keywords that make it.
MUTANTS = {
    "K factor of 32 whatever the case says": {"k_factor": 32.0},
    "initial rating of 1000 whatever the case says": {"initial_rating": 1000.0},
    "battles sorted by battle_id instead of log order": {"sort_log": True},
    "a battle_id logged twice played twice": {"duplicates": "all"},
    "a battle_id logged twice played at its last record": {"duplicates": "last"},
    "a model against itself played": {"keep_self_play": True},
    "unknown votes counted as ties": {"outcomes": UNKNOWN_AS_TIES},
    "tie (bothbad) skipped": {"outcomes": WITHOUT_BOTHBAD},
    "ties scored as wins for model_b": {"outcomes": TIES_FOR_B},
    "every battle updated from the ratings before the log": {"from_start": True},
    "ranked by wins": {"rank_by_wins": True},
    "equal ratings in reverse name order": {"names_reversed": True},
    "models of skipped records listed": {"list_skipped_models": True},
    "ratings rounded to 2 decimals": {"round_ratings": True},
    "last row missing": {"drop_last_row": True},
    "skipped records not listed": {"forget_skipped": True},
}


def materially_different(submitted: dict, right: dict) -> bool:
    """Whether a leaderboard differs from the right one: any field, or a rating by more than 1e-6."""
    if submitted["skipped"] != right["skipped"] or len(submitted["leaderboard"]) != len(right["leaderboard"]):
        return True
    for got, want in zip(submitted["leaderboard"], right["leaderboard"]):
        for field, value in want.items():
            if field == "rating" and abs(got[field] - value) > 1e-6:
                return True
            if field != "rating" and got[field] != value:
                return True
    return False
