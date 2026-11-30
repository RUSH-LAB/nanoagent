"""The verifier's own replay of a battle log, written apart from the plugin's tools.

A record is skipped when its battle_id is an earlier record's (skipped or not), when a model plays itself,
or when its winner is none of the four votes. Valid battles update both ratings in log order.
"""

SCORES = {"model_a": 1.0, "model_b": 0.0, "tie": 0.5, "tie (bothbad)": 0.5}


def expected_score(rating_a, rating_b):
    return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))


def replay(record):
    """``record``: a contract BattlesOutput. Its leaderboard rows as dicts, and the skipped battle_ids."""
    seen = set()
    skipped = []
    ratings = {}
    tally = {}
    k = record.k_factor
    for battle in record.battles:
        repeated = battle.battle_id in seen
        seen.add(battle.battle_id)
        a, b = battle.model_a, battle.model_b
        if repeated or a == b or battle.winner not in SCORES:
            skipped.append(battle.battle_id)
            continue
        for model in (a, b):
            if model not in ratings:
                ratings[model] = record.initial_rating
                tally[model] = {"wins": 0, "losses": 0, "ties": 0}
        score = SCORES[battle.winner]
        rating_a, rating_b = ratings[a], ratings[b]
        expected_a = expected_score(rating_a, rating_b)
        ratings[a] = rating_a + k * (score - expected_a)
        ratings[b] = rating_b + k * ((1 - score) - (1 - expected_a))
        if score == 0.5:
            tally[a]["ties"] += 1
            tally[b]["ties"] += 1
        else:
            winner, loser = (a, b) if score == 1.0 else (b, a)
            tally[winner]["wins"] += 1
            tally[loser]["losses"] += 1
    order = sorted(ratings, key=lambda model: (-ratings[model], model))
    rows = []
    for rank, model in enumerate(order, start=1):
        counts = tally[model]
        rows.append(
            {
                "rank": rank,
                "model": model,
                "rating": ratings[model],
                "wins": counts["wins"],
                "losses": counts["losses"],
                "ties": counts["ties"],
                "battles": counts["wins"] + counts["losses"] + counts["ties"],
            }
        )
    return rows, skipped
