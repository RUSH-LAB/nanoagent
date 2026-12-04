"""Use case 001 of arena-elo-board: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/arena-elo-board/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'leaderboard': [{'rank': 1,
                  'model': 'aurora-7b',
                  'rating': 1016.0,
                  'wins': 1,
                  'losses': 0,
                  'ties': 1,
                  'battles': 2},
                 {'rank': 2,
                  'model': 'basil-13b',
                  'rating': 1016.0,
                  'wins': 1,
                  'losses': 0,
                  'ties': 1,
                  'battles': 2},
                 {'rank': 3,
                  'model': 'dune-8x7b',
                  'rating': 1016.0,
                  'wins': 1,
                  'losses': 0,
                  'ties': 0,
                  'battles': 1},
                 {'rank': 4,
                  'model': 'lynx-7b',
                  'rating': 1000.0,
                  'wins': 0,
                  'losses': 0,
                  'ties': 1,
                  'battles': 1},
                 {'rank': 5,
                  'model': 'orca-7b',
                  'rating': 1000.0,
                  'wins': 0,
                  'losses': 0,
                  'ties': 1,
                  'battles': 1},
                 {'rank': 6,
                  'model': 'cedar-70b',
                  'rating': 984.0,
                  'wins': 0,
                  'losses': 1,
                  'ties': 0,
                  'battles': 1},
                 {'rank': 7,
                  'model': 'ember-3b',
                  'rating': 984.0,
                  'wins': 0,
                  'losses': 1,
                  'ties': 0,
                  'battles': 1},
                 {'rank': 8,
                  'model': 'fjord-34b',
                  'rating': 984.0,
                  'wins': 0,
                  'losses': 1,
                  'ties': 0,
                  'battles': 1}],
 'skipped': []}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    # Case 5 data (from the task)
    initial_rating = 1000.0
    k_factor = 32.0
    battles = [
        {"battle_id": "e01", "model_a": "lynx-7b", "model_b": "orca-7b", "winner": "tie"},
        {"battle_id": "e02", "model_a": "aurora-7b", "model_b": "ember-3b", "winner": "model_a"},
        {"battle_id": "e03", "model_a": "basil-13b", "model_b": "fjord-34b", "winner": "model_a"},
        {"battle_id": "e04", "model_a": "cedar-70b", "model_b": "dune-8x7b", "winner": "model_b"},
        {"battle_id": "e05", "model_a": "aurora-7b", "model_b": "basil-13b", "winner": "tie"},
    ]

    # Replay the log (mirrors verifier/elo.py)
    def expected_score(rating_a, rating_b):
        return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

    def replay():
        seen = set()
        skipped = []
        ratings = {}
        tally = {}
        k = k_factor
        scores = {"model_a": 1.0, "model_b": 0.0, "tie": 0.5, "tie (bothbad)": 0.5}
        for battle in battles:
            repeated = battle["battle_id"] in seen
            seen.add(battle["battle_id"])
            a, b = battle["model_a"], battle["model_b"]
            if repeated or a == b or battle["winner"] not in scores:
                skipped.append(battle["battle_id"])
                continue
            for model in (a, b):
                if model not in ratings:
                    ratings[model] = initial_rating
                    tally[model] = {"wins": 0, "losses": 0, "ties": 0}
            score = scores[battle["winner"]]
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
            rows.append({
                "rank": rank,
                "model": model,
                "rating": ratings[model],
                "wins": counts["wins"],
                "losses": counts["losses"],
                "ties": counts["ties"],
                "battles": counts["wins"] + counts["losses"] + counts["ties"],
            })
        return rows, skipped

    expected_rows, expected_skipped = replay()

    # Read answer.json
    answer_path = Path(workspace) / "answer.json"
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception as e:
        return {"correct": False, "reason": f"answer.json: {e}"}

    if isinstance(answer, dict) and answer.get("refused") is not None:
        return {"correct": False, "reason": "answer refused"}

    if not isinstance(answer, dict) or "leaderboard" not in answer or "skipped" not in answer:
        return {"correct": False, "reason": "answer must have leaderboard and skipped"}

    submitted_rows = answer["leaderboard"]
    submitted_skipped = answer["skipped"]

    if len(submitted_rows) != len(expected_rows):
        return {
            "correct": False,
            "reason": f"{len(submitted_rows)} rows submitted, expected {len(expected_rows)}",
        }

    TOLERANCE = 1e-6
    for i, (submitted, expected) in enumerate(zip(submitted_rows, expected_rows), start=1):
        for field in ("rank", "model", "rating", "wins", "losses", "ties", "battles"):
            if field not in submitted:
                return {"correct": False, "reason": f"row {i}: missing {field}"}
            got = submitted[field]
            want = expected[field]
            if field == "rating":
                if not isinstance(got, (int, float)) or not isinstance(want, (int, float)):
                    wrong = True
                else:
                    wrong = not abs(got - want) <= TOLERANCE
            else:
                wrong = got != want
            if wrong:
                return {
                    "correct": False,
                    "reason": f"row {i} ({expected['model']}): {field} is {got!r}, expected {want!r}",
                }

    if list(submitted_skipped) != expected_skipped:
        return {
            "correct": False,
            "reason": f"skipped {list(submitted_skipped)}, expected {expected_skipped}",
        }

    return {
        "correct": True,
        "reason": f"all {len(expected_rows)} rows and the skipped records match",
    }


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
