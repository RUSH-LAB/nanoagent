"""Writes baseball-elimination-proof's five cases: a rec league's teams.csv and schedule.csv export.

    python3 gen.py <repo root>

Each case searches seeds until the case's purpose holds (checked with mutants.py's solver variants).
"""

import csv
import datetime
import io
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from league import mutants, solve  # noqa: E402

ROOT = Path(sys.argv[1]) / "tasks/baseball-elimination-proof/use-cases/files"

NAMES = [
    "Anglers", "Badgers", "Comets", "Drifters", "Ferrets", "Glaciers", "Herons", "Ironclads",
    "Jackals", "Kestrels", "Lanterns", "Moose", "Narwhals", "Otters", "Quarrymen", "Sandpipers",
]
FIELDS = ["Memorial Park 1", "Memorial Park 2", "Riverside Field", "Hollis Diamond"]


def league(seed, north, south, within, across, played_share, postponed, cancelled):
    rng = random.Random(seed)
    names = rng.sample(NAMES, north + south)
    divisions = {name: ("North" if i < north else "South") for i, name in enumerate(names)}
    strength = {name: rng.uniform(0.2, 1.0) for name in names}
    games = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            count = within if divisions[a] == divisions[b] else across
            for k in range(count):
                games.append((a, b) if k % 2 == 0 else (b, a))
    rng.shuffle(games)
    start = datetime.date(2026, 4, 11)
    rows = []
    pool = list(games)
    day_index = 0
    while pool:
        day = start + datetime.timedelta(days=7 * (day_index // 2) + day_index % 2)
        busy = set()
        today = []
        for game in list(pool):
            if len(today) < 2 * len(FIELDS) and not busy & set(game):
                today.append(game)
                busy |= set(game)
                pool.remove(game)
        for slot, (home, away) in enumerate(today):
            rows.append({"Date": day.isoformat(), "Time": ["09:00", "12:00"][slot // len(FIELDS)], "Field": FIELDS[slot % len(FIELDS)], "Home": home, "Away": away})
        day_index += 1
    played = int(len(rows) * played_share)
    for row in rows[:played]:
        p = strength[row["Home"]] / (strength[row["Home"]] + strength[row["Away"]])
        winner_home = rng.random() < p
        high, low = rng.randint(4, 13), None
        low = rng.randint(0, high - 1)
        row["Home Score"], row["Away Score"] = (high, low) if winner_home else (low, high)
        row["Status"] = "Final"
    for row in rows[played:]:
        row["Home Score"] = row["Away Score"] = ""
        row["Status"] = ""
    # Postponed games: an early slot rained out, made up on a new row after the last scheduled week.
    last = datetime.date.fromisoformat(rows[-1]["Date"])
    makeups = []
    for k, index in enumerate(rng.sample(range(played), postponed)):
        row = rows[index]
        row["Home Score"] = row["Away Score"] = ""
        row["Status"] = "Postponed"
        makeups.append({"Date": (last + datetime.timedelta(days=7 + k)).isoformat(), "Time": "18:30", "Field": FIELDS[k % len(FIELDS)], "Home": row["Home"], "Away": row["Away"], "Home Score": "", "Away Score": "", "Status": ""})
    for index in rng.sample(sorted(set(range(played)) - {i for i in range(len(rows)) if rows[i]['Status'] == 'Postponed'}), cancelled):
        rows[index].update({"Home Score": "", "Away Score": "", "Status": "Cancelled"})
    rows += makeups
    rows.sort(key=lambda row: (row["Date"], row["Time"], row["Field"]))
    return divisions, rows


def write(case, divisions, rows):
    folder = ROOT / case
    folder.mkdir(parents=True, exist_ok=True)
    teams = io.StringIO()
    writer = csv.writer(teams, lineterminator="\n")
    writer.writerow(["Team", "Division"])
    for name in sorted(divisions, key=lambda n: (divisions[n], n)):
        writer.writerow([name, divisions[name]])
    (folder / "teams.csv").write_text(teams.getvalue(), encoding="utf-8")
    schedule = io.StringIO()
    writer = csv.DictWriter(schedule, ["Date", "Time", "Field", "Home", "Away", "Home Score", "Away Score", "Status"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (folder / "schedule.csv").write_text(schedule.getvalue(), encoding="utf-8")


# Each case: the league's shape, the division asked about, and what must hold of its answer.
CASES = {
    # A team out only by a group of rivals, none of whom alone has more wins than its best.
    "001": dict(shape=dict(north=6, south=6, within=4, across=1, played_share=0.78, postponed=0, cancelled=0), division="North",
                need=lambda r, m: any(v == "group" for v in r["kinds"].values()) and m["single rival only"] != r["answer"] and m["tie counts as out"] == r["answer"]),
    # A team whose best only ties the leader: alive.
    "002": dict(shape=dict(north=5, south=5, within=5, across=1, played_share=0.8, postponed=0, cancelled=0), division="South",
                need=lambda r, m: m["tie counts as out"] != r["answer"] and any(v == "group" or v == "single" for v in r["kinds"].values())),
    # Games against the other division count toward a team's best.
    "003": dict(shape=dict(north=5, south=5, within=4, across=2, played_share=0.8, postponed=0, cancelled=0), division="North",
                need=lambda r, m: bool(r["answer"]) and m["other-division games left out"] != r["answer"] and m["whole league one race"] != r["answer"]),
    # Postponed games played on their makeup row, a cancelled game never played.
    "004": dict(shape=dict(north=6, south=5, within=4, across=1, played_share=0.8, postponed=2, cancelled=1), division="North",
                need=lambda r, m: m["postponed counted twice"] != r["answer"] and m["cancelled still to play"] != r["answer"] and m["makeup games dropped"] != r["answer"]),
    # Midseason: nobody is out yet, though one team trails far behind.
    "005": dict(shape=dict(north=5, south=6, within=4, across=1, played_share=0.55, postponed=1, cancelled=0), division="South",
                need=lambda r, m: not r["kinds"] and (m["other-division games left out"] != r["answer"] or m["makeup games dropped"] != r["answer"])),
}

for case, spec in CASES.items():
    for seed in range(1, 200000):
        divisions, rows = league(seed * 7919 + int(case), **spec["shape"])
        result = solve(divisions, rows, spec["division"])
        if spec["need"](result, mutants(divisions, rows, spec["division"])):
            break
    else:
        raise SystemExit(f"no seed for case {case}")
    write(case, divisions, rows)
    print(case, seed, sorted(result["answer"]), result["kinds"], [name for name, got in mutants(divisions, rows, spec["division"]).items() if got != result["answer"]])
