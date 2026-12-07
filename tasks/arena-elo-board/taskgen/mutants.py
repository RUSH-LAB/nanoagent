"""Checks that every plausible mistake changes some arena-elo-board case's answer:
python3 mutants.py <repo>. Each mistake is one keyword of board(); the right board must equal the verifiers' EXPECTED."""

import csv
import importlib
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/arena-elo-board"
sys.path.insert(0, str(TASK / "verifiers"))

CASES = {
    "001": ("votes.csv", 1000.0, 32.0),
    "002": ("small_models_votes.csv", 1200.0, 24.0),
    "003": ("arena_export.csv", 1000.0, 32.0),
    "004": ("all_votes.csv", 1500.0, 16.0),
    "005": ("pilot_votes.csv", 1000.0, 32.0),
}
VOTES = {"model_a": 1.0, "model_b": 0.0, "tie": 0.5, "tie (bothbad)": 0.5}


def board(case, *, defaults=False, file_order=False, dups="first", dups_vs_counted=False, self_play=False,
          unknown_tie=False, no_bothbad=False, from_start=False, by_wins=False, names_reversed=False,
          shared_places=False, list_skipped_models=False, round_steps=False, forget_skipped=False,
          skipped_file_order=False, ties_uncounted=False, dense_places=False):
    name, initial, k = CASES[case]
    if defaults:
        initial, k = 1000.0, 32.0
    with open(TASK / "use-cases/files" / case / name, newline="", encoding="utf-8") as f:
        file_rows = list(csv.DictReader(f))
    rows = file_rows if file_order else sorted(file_rows, key=lambda r: r["timestamp"])
    votes = {v: s for v, s in VOTES.items() if not (no_bothbad and v == "tie (bothbad)")}
    ids = [r["battle_id"] for r in rows]
    counted_ids = set()
    valid, skipped = [], []
    for i, r in enumerate(rows):
        if dups == "first":
            repeated = r["battle_id"] in (counted_ids if dups_vs_counted else ids[:i])
        elif dups == "last":
            repeated = r["battle_id"] in ids[i + 1:]
        else:
            repeated = False
        winner = r["winner"]
        if unknown_tie and winner not in votes:
            winner = "tie"
        if repeated or (r["model_a"] == r["model_b"] and not self_play) or winner not in votes:
            skipped.append(r)
        else:
            valid.append((r, votes[winner]))
            counted_ids.add(r["battle_id"])
    ratings, tally = {}, {}
    for r, _ in valid:
        for m in (r["model_a"], r["model_b"]):
            ratings.setdefault(m, initial)
            tally.setdefault(m, [0, 0, 0])
    start = dict(ratings)
    for r, s in valid:
        a, b = r["model_a"], r["model_b"]
        before = start if from_start else ratings
        ea = 1 / (1 + 10 ** ((before[b] - before[a]) / 400))
        da, db = k * (s - ea), k * ((1 - s) - (1 - ea))
        if a == b:
            ratings[a] += da + db
        else:
            ratings[a] += da
            ratings[b] += db
        if round_steps:
            ratings[a], ratings[b] = round(ratings[a], 2), round(ratings[b], 2)
        if s == 0.5:
            if not ties_uncounted:
                tally[a][2] += 1
                tally[b][2] += 1
        else:
            w, lo = (a, b) if s == 1.0 else (b, a)
            tally[w][0] += 1
            tally[lo][1] += 1
    if list_skipped_models:
        for r in skipped:
            for m in (r["model_a"], r["model_b"]):
                ratings.setdefault(m, initial)
                tally.setdefault(m, [0, 0, 0])
    models = sorted(ratings, reverse=names_reversed)
    models.sort(key=(lambda m: -tally[m][0]) if by_wins else (lambda m: -round(ratings[m], 2)))
    lines, place, last, distinct = [], 0, None, 0
    for i, m in enumerate(models, start=1):
        shown = f"{ratings[m]:.2f}"
        if shown != last:
            place, distinct, last = i, distinct + 1, shown
        n = distinct if dense_places else place if shared_places else i
        lines.append(f"{n}. {m} {shown} {tally[m][0]}-{tally[m][1]}-{tally[m][2]}")
    order = [r for r in file_rows if r in skipped] if skipped_file_order else skipped
    ids_out = [r["battle_id"] for r in order]
    return [*lines, "Skipped: " + (", ".join(ids_out) if ids_out and not forget_skipped else "none")]


MISTAKES = {
    "stated rating and K ignored": {"defaults": True},
    "rows in file order": {"file_order": True},
    "battle voted twice counted twice": {"dups": "all"},
    "battle voted twice counted at its last vote": {"dups": "last"},
    "repeat checked only against counted rows": {"dups_vs_counted": True},
    "self-play counted": {"self_play": True},
    "missing votes counted as ties": {"unknown_tie": True},
    "tie (bothbad) not a vote": {"no_bothbad": True},
    "every battle from the starting ratings": {"from_start": True},
    "ranked by wins": {"by_wins": True},
    "equal ratings in reverse name order": {"names_reversed": True},
    "shared places for equal ratings": {"shared_places": True},
    "dense places for equal ratings": {"dense_places": True},
    "models of skipped rows listed": {"list_skipped_models": True},
    "ratings rounded every battle": {"round_steps": True},
    "skipped rows not listed": {"forget_skipped": True},
    "skipped rows in file order": {"skipped_file_order": True},
    "ties not counted": {"ties_uncounted": True},
}

for case in CASES:
    expected = importlib.import_module(f"verifier_{case}").EXPECTED
    assert board(case) == expected, (case, board(case), expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [case for case in CASES if board(case, **kw) != board(case)]
    print(f"{mistake:45} {' '.join(changed) or 'NONE'}")
    bad |= not changed
for case in CASES:
    print(case, "caught:", sum(board(case, **kw) != board(case) for kw in MISTAKES.values()))
sys.exit(1 if bad else 0)
