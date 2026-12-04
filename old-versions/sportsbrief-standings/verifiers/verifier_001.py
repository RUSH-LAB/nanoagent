"""Use case 001 of sportsbrief-standings: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sportsbrief-standings/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'season': 'gcbl-2026',
                 'through_date': '2026-10-26',
                 'rows': [{'rank': 1,
                           'team': 'Harbor Lynx',
                           'wins': 4,
                           'losses': 0,
                           'win_pct': 1.0,
                           'games_behind': 0.0,
                           'point_diff': 17},
                          {'rank': 2,
                           'team': 'Delta Otters',
                           'wins': 3,
                           'losses': 1,
                           'win_pct': 0.75,
                           'games_behind': 1.0,
                           'point_diff': 15},
                          {'rank': 3,
                           'team': 'Bayou Herons',
                           'wins': 2,
                           'losses': 2,
                           'win_pct': 0.5,
                           'games_behind': 2.0,
                           'point_diff': 6},
                          {'rank': 4,
                           'team': 'Canyon Hawks',
                           'wins': 2,
                           'losses': 2,
                           'win_pct': 0.5,
                           'games_behind': 2.0,
                           'point_diff': 3},
                          {'rank': 5,
                           'team': 'Lakeside Cranes',
                           'wins': 2,
                           'losses': 2,
                           'win_pct': 0.5,
                           'games_behind': 2.0,
                           'point_diff': 3},
                          {'rank': 6,
                           'team': 'Summit Foxes',
                           'wins': 2,
                           'losses': 2,
                           'win_pct': 0.5,
                           'games_behind': 2.0,
                           'point_diff': 3},
                          {'rank': 7,
                           'team': 'Prairie Bison',
                           'wins': 1,
                           'losses': 3,
                           'win_pct': 0.25,
                           'games_behind': 3.0,
                           'point_diff': -18},
                          {'rank': 8,
                           'team': 'Ridge Wolves',
                           'wins': 0,
                           'losses': 4,
                           'win_pct': 0.0,
                           'games_behind': 4.0,
                           'point_diff': -29}]},
 'standings/gcbl-2026-2026-10-26.json': {'games': [{'away': 'Bayou Herons',
                                                    'away_score': 97,
                                                    'date': '2026-10-20',
                                                    'home': 'Harbor Lynx',
                                                    'home_score': 104,
                                                    'id': 'g01'},
                                                   {'away': 'Prairie Bison',
                                                    'away_score': 80,
                                                    'date': '2026-10-20',
                                                    'home': 'Summit Foxes',
                                                    'home_score': 88,
                                                    'id': 'g02'},
                                                   {'away': 'Delta Otters',
                                                    'away_score': 101,
                                                    'date': '2026-10-20',
                                                    'home': 'Canyon Hawks',
                                                    'home_score': 95,
                                                    'id': 'g03'},
                                                   {'away': 'Lakeside Cranes',
                                                    'away_score': 93,
                                                    'date': '2026-10-20',
                                                    'home': 'Ridge Wolves',
                                                    'home_score': 90,
                                                    'id': 'g04'},
                                                   {'away': 'Summit Foxes',
                                                    'away_score': 92,
                                                    'date': '2026-10-22',
                                                    'home': 'Bayou Herons',
                                                    'home_score': 99,
                                                    'id': 'g05'},
                                                   {'away': 'Harbor Lynx',
                                                    'away_score': 91,
                                                    'date': '2026-10-22',
                                                    'home': 'Prairie Bison',
                                                    'home_score': 85,
                                                    'id': 'g06'},
                                                   {'away': 'Ridge Wolves',
                                                    'away_score': 96,
                                                    'date': '2026-10-22',
                                                    'home': 'Delta Otters',
                                                    'home_score': 102,
                                                    'id': 'g07'},
                                                   {'away': 'Canyon Hawks',
                                                    'away_score': 89,
                                                    'date': '2026-10-22',
                                                    'home': 'Lakeside Cranes',
                                                    'home_score': 87,
                                                    'id': 'g08'},
                                                   {'away': 'Delta Otters',
                                                    'away_score': 108,
                                                    'date': '2026-10-24',
                                                    'home': 'Harbor Lynx',
                                                    'home_score': 110,
                                                    'id': 'g09'},
                                                   {'away': 'Lakeside Cranes',
                                                    'away_score': 90,
                                                    'date': '2026-10-24',
                                                    'home': 'Summit Foxes',
                                                    'home_score': 94,
                                                    'id': 'g10'},
                                                   {'away': 'Canyon Hawks',
                                                    'away_score': 95,
                                                    'date': '2026-10-24',
                                                    'home': 'Prairie Bison',
                                                    'home_score': 97,
                                                    'id': 'g11'},
                                                   {'away': 'Ridge Wolves',
                                                    'away_score': 89,
                                                    'date': '2026-10-24',
                                                    'home': 'Bayou Herons',
                                                    'home_score': 100,
                                                    'id': 'g12'},
                                                   {'away': 'Prairie Bison',
                                                    'away_score': 90,
                                                    'date': '2026-10-26',
                                                    'home': 'Lakeside Cranes',
                                                    'home_score': 96,
                                                    'id': 'g13'},
                                                   {'away': 'Ridge Wolves',
                                                    'away_score': 85,
                                                    'date': '2026-10-26',
                                                    'home': 'Canyon Hawks',
                                                    'home_score': 94,
                                                    'id': 'g14'},
                                                   {'away': 'Summit Foxes',
                                                    'away_score': 99,
                                                    'date': '2026-10-26',
                                                    'home': 'Harbor Lynx',
                                                    'home_score': 101,
                                                    'id': 'g15'},
                                                   {'away': 'Bayou Herons',
                                                    'away_score': 100,
                                                    'date': '2026-10-26',
                                                    'home': 'Delta Otters',
                                                    'home_score': 105,
                                                    'id': 'g16'},
                                                   {'away': 'Harbor Lynx',
                                                    'away_score': 94,
                                                    'date': '2026-10-29',
                                                    'home': 'Ridge Wolves',
                                                    'home_score': 97,
                                                    'id': 'g17'},
                                                   {'away': 'Delta Otters',
                                                    'away_score': 99,
                                                    'date': '2026-10-29',
                                                    'home': 'Prairie Bison',
                                                    'home_score': 103,
                                                    'id': 'g18'},
                                                   {'away': 'Lakeside Cranes',
                                                    'away_score': 86,
                                                    'date': '2026-10-29',
                                                    'home': 'Bayou Herons',
                                                    'home_score': 91,
                                                    'id': 'g19'},
                                                   {'away': 'Canyon Hawks',
                                                    'away_score': 84,
                                                    'date': '2026-10-29',
                                                    'home': 'Summit Foxes',
                                                    'home_score': 90,
                                                    'id': 'g20'},
                                                   {'away': 'Canyon Hawks',
                                                    'away_score': 92,
                                                    'date': '2026-11-01',
                                                    'home': 'Harbor Lynx',
                                                    'home_score': 99,
                                                    'id': 'g21'},
                                                   {'away': 'Prairie Bison',
                                                    'away_score': 104,
                                                    'date': '2026-11-01',
                                                    'home': 'Bayou Herons',
                                                    'home_score': 108,
                                                    'id': 'g22'},
                                                   {'away': 'Summit Foxes',
                                                    'away_score': 93,
                                                    'date': '2026-11-01',
                                                    'home': 'Delta Otters',
                                                    'home_score': 96,
                                                    'id': 'g23'},
                                                   {'away': 'Ridge Wolves',
                                                    'away_score': 95,
                                                    'date': '2026-11-01',
                                                    'home': 'Lakeside Cranes',
                                                    'home_score': 101,
                                                    'id': 'g24'},
                                                   {'away': 'Ridge Wolves',
                                                    'away_score': 83,
                                                    'date': '2026-11-03',
                                                    'home': 'Summit Foxes',
                                                    'home_score': 87,
                                                    'id': 'g25'},
                                                   {'away': 'Bayou Herons',
                                                    'away_score': 89,
                                                    'date': '2026-11-03',
                                                    'home': 'Canyon Hawks',
                                                    'home_score': 92,
                                                    'id': 'g26'},
                                                   {'away': 'Lakeside Cranes',
                                                    'away_score': 94,
                                                    'date': '2026-11-03',
                                                    'home': 'Delta Otters',
                                                    'home_score': 100,
                                                    'id': 'g27'},
                                                   {'away': 'Harbor Lynx',
                                                    'away_score': 96,
                                                    'date': '2026-11-03',
                                                    'home': 'Prairie Bison',
                                                    'home_score': 98,
                                                    'id': 'g28'},
                                                   {'away': 'Lakeside Cranes',
                                                    'away_score': 97,
                                                    'date': '2026-11-05',
                                                    'home': 'Harbor Lynx',
                                                    'home_score': 103,
                                                    'id': 'g29'},
                                                   {'away': 'Delta Otters',
                                                    'away_score': 90,
                                                    'date': '2026-11-05',
                                                    'home': 'Bayou Herons',
                                                    'home_score': 95,
                                                    'id': 'g30'},
                                                   {'away': 'Prairie Bison',
                                                    'away_score': 88,
                                                    'date': '2026-11-05',
                                                    'home': 'Summit Foxes',
                                                    'home_score': 91,
                                                    'id': 'g31'},
                                                   {'away': 'Canyon Hawks',
                                                    'away_score': 96,
                                                    'date': '2026-11-05',
                                                    'home': 'Ridge Wolves',
                                                    'home_score': 99,
                                                    'id': 'g32'},
                                                   {'away': 'Harbor Lynx',
                                                    'away_score': 98,
                                                    'date': '2026-11-07',
                                                    'home': 'Bayou Herons',
                                                    'home_score': 102,
                                                    'id': 'g33'},
                                                   {'away': 'Prairie Bison',
                                                    'away_score': 90,
                                                    'date': '2026-11-07',
                                                    'home': 'Delta Otters',
                                                    'home_score': 94,
                                                    'id': 'g34'},
                                                   {'away': 'Summit Foxes',
                                                    'away_score': 85,
                                                    'date': '2026-11-07',
                                                    'home': 'Lakeside Cranes',
                                                    'home_score': 89,
                                                    'id': 'g35'},
                                                   {'away': 'Ridge Wolves',
                                                    'away_score': 93,
                                                    'date': '2026-11-07',
                                                    'home': 'Canyon Hawks',
                                                    'home_score': 97,
                                                    'id': 'g36'}],
                                         'season': 'gcbl-2026',
                                         'season_sha256': 'dec665550018a52d74f5b323808d526c1c689b62d0330b1f67a21e5f7142af51',
                                         'through_date': '2026-10-26',
                                         'written_at': '2026-11-30T23:51:39Z'}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path
    import hashlib
    import re
    from decimal import Decimal, ROUND_HALF_UP
    from fractions import Fraction

    # Embedded season data: all 36 games of gcbl-2026
    TEAMS = (
        "Bayou Herons",
        "Canyon Hawks",
        "Delta Otters",
        "Harbor Lynx",
        "Lakeside Cranes",
        "Prairie Bison",
        "Ridge Wolves",
        "Summit Foxes",
    )
    GAMES = [
        {"id": "g01", "date": "2026-10-20", "home": "Harbor Lynx", "home_score": 104, "away_score": 97, "away": "Bayou Herons"},
        {"id": "g02", "date": "2026-10-20", "home": "Summit Foxes", "home_score": 88, "away_score": 80, "away": "Prairie Bison"},
        {"id": "g03", "date": "2026-10-20", "home": "Canyon Hawks", "home_score": 95, "away_score": 101, "away": "Delta Otters"},
        {"id": "g04", "date": "2026-10-20", "home": "Ridge Wolves", "home_score": 90, "away_score": 93, "away": "Lakeside Cranes"},
        {"id": "g05", "date": "2026-10-22", "home": "Bayou Herons", "home_score": 99, "away_score": 92, "away": "Summit Foxes"},
        {"id": "g06", "date": "2026-10-22", "home": "Prairie Bison", "home_score": 85, "away_score": 91, "away": "Harbor Lynx"},
        {"id": "g07", "date": "2026-10-22", "home": "Delta Otters", "home_score": 102, "away_score": 96, "away": "Ridge Wolves"},
        {"id": "g08", "date": "2026-10-22", "home": "Lakeside Cranes", "home_score": 87, "away_score": 89, "away": "Canyon Hawks"},
        {"id": "g09", "date": "2026-10-24", "home": "Harbor Lynx", "home_score": 110, "away_score": 108, "away": "Delta Otters"},
        {"id": "g10", "date": "2026-10-24", "home": "Summit Foxes", "home_score": 94, "away_score": 90, "away": "Lakeside Cranes"},
        {"id": "g11", "date": "2026-10-24", "home": "Prairie Bison", "home_score": 97, "away_score": 95, "away": "Canyon Hawks"},
        {"id": "g12", "date": "2026-10-24", "home": "Bayou Herons", "home_score": 100, "away_score": 89, "away": "Ridge Wolves"},
        {"id": "g13", "date": "2026-10-26", "home": "Lakeside Cranes", "home_score": 96, "away_score": 90, "away": "Prairie Bison"},
        {"id": "g14", "date": "2026-10-26", "home": "Canyon Hawks", "home_score": 94, "away_score": 85, "away": "Ridge Wolves"},
        {"id": "g15", "date": "2026-10-26", "home": "Harbor Lynx", "home_score": 101, "away_score": 99, "away": "Summit Foxes"},
        {"id": "g16", "date": "2026-10-26", "home": "Delta Otters", "home_score": 105, "away_score": 100, "away": "Bayou Herons"},
        {"id": "g17", "date": "2026-10-29", "home": "Ridge Wolves", "home_score": 97, "away_score": 94, "away": "Harbor Lynx"},
        {"id": "g18", "date": "2026-10-29", "home": "Prairie Bison", "home_score": 103, "away_score": 99, "away": "Delta Otters"},
        {"id": "g19", "date": "2026-10-29", "home": "Bayou Herons", "home_score": 91, "away_score": 86, "away": "Lakeside Cranes"},
        {"id": "g20", "date": "2026-10-29", "home": "Summit Foxes", "home_score": 90, "away_score": 84, "away": "Canyon Hawks"},
        {"id": "g21", "date": "2026-11-01", "home": "Harbor Lynx", "home_score": 99, "away_score": 92, "away": "Canyon Hawks"},
        {"id": "g22", "date": "2026-11-01", "home": "Bayou Herons", "home_score": 108, "away_score": 104, "away": "Prairie Bison"},
        {"id": "g23", "date": "2026-11-01", "home": "Delta Otters", "home_score": 96, "away_score": 93, "away": "Summit Foxes"},
        {"id": "g24", "date": "2026-11-01", "home": "Lakeside Cranes", "home_score": 101, "away_score": 95, "away": "Ridge Wolves"},
        {"id": "g25", "date": "2026-11-03", "home": "Summit Foxes", "home_score": 87, "away_score": 83, "away": "Ridge Wolves"},
        {"id": "g26", "date": "2026-11-03", "home": "Canyon Hawks", "home_score": 92, "away_score": 89, "away": "Bayou Herons"},
        {"id": "g27", "date": "2026-11-03", "home": "Delta Otters", "home_score": 100, "away_score": 94, "away": "Lakeside Cranes"},
        {"id": "g28", "date": "2026-11-03", "home": "Prairie Bison", "home_score": 98, "away_score": 96, "away": "Harbor Lynx"},
        {"id": "g29", "date": "2026-11-05", "home": "Harbor Lynx", "home_score": 103, "away_score": 97, "away": "Lakeside Cranes"},
        {"id": "g30", "date": "2026-11-05", "home": "Bayou Herons", "home_score": 95, "away_score": 90, "away": "Delta Otters"},
        {"id": "g31", "date": "2026-11-05", "home": "Summit Foxes", "home_score": 91, "away_score": 88, "away": "Prairie Bison"},
        {"id": "g32", "date": "2026-11-05", "home": "Ridge Wolves", "home_score": 99, "away_score": 96, "away": "Canyon Hawks"},
        {"id": "g33", "date": "2026-11-07", "home": "Bayou Herons", "home_score": 102, "away_score": 98, "away": "Harbor Lynx"},
        {"id": "g34", "date": "2026-11-07", "home": "Delta Otters", "home_score": 94, "away_score": 90, "away": "Prairie Bison"},
        {"id": "g35", "date": "2026-11-07", "home": "Lakeside Cranes", "home_score": 89, "away_score": 85, "away": "Summit Foxes"},
        {"id": "g36", "date": "2026-11-07", "home": "Canyon Hawks", "home_score": 97, "away_score": 93, "away": "Ridge Wolves"},
    ]

    # Helper functions (mirroring verifier/rules.py)
    def canonical(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

    def sha256(value):
        return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()

    def through(games, date):
        return [g for g in games if g["date"] <= date]

    def records(games):
        tally = {team: {"team": team, "wins": 0, "losses": 0, "points_for": 0, "points_against": 0} for team in TEAMS}
        for g in games:
            home, away = tally[g["home"]], tally[g["away"]]
            home["points_for"] += g["home_score"]
            home["points_against"] += g["away_score"]
            away["points_for"] += g["away_score"]
            away["points_against"] += g["home_score"]
            if g["home_score"] > g["away_score"]:
                winner, loser = home, away
            else:
                winner, loser = away, home
            winner["wins"] += 1
            loser["losses"] += 1
        return [tally[team] for team in TEAMS]

    def fraction_won(rec):
        played = rec["wins"] + rec["losses"]
        return Fraction(rec["wins"], played) if played else Fraction(0)

    def win_pct(rec):
        fr = fraction_won(rec)
        exact = Decimal(fr.numerator) / Decimal(fr.denominator)
        return float(exact.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))

    def point_diff(rec):
        return rec["points_for"] - rec["points_against"]

    def order_key(rec):
        return (-fraction_won(rec), -point_diff(rec), rec["team"])

    def games_behind(leader, rec):
        return ((leader["wins"] - rec["wins"]) + (rec["losses"] - leader["losses"])) / 2

    def standings(games):
        ranked = sorted(records(games), key=order_key)
        leader = ranked[0]
        return [
            {
                "rank": i + 1,
                "team": rec["team"],
                "wins": rec["wins"],
                "losses": rec["losses"],
                "win_pct": win_pct(rec),
                "games_behind": games_behind(leader, rec),
                "point_diff": point_diff(rec),
            }
            for i, rec in enumerate(ranked)
        ]

    # Read answer.json
    answer_path = Path(workspace) / "answer.json"
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json missing or not valid JSON"}

    if not isinstance(answer, dict) or "refused" in answer:
        return {"correct": False, "reason": "answer is refused or not an object"}

    required_keys = {"season", "through_date", "rows"}
    if set(answer.keys()) != required_keys:
        return {"correct": False, "reason": f"answer.json must have exactly keys {sorted(required_keys)}"}

    if answer["season"] != "gcbl-2026" or answer["through_date"] != "2026-10-26":
        return {"correct": False, "reason": "answer.json season/through_date mismatch"}

    rows = answer["rows"]
    if not isinstance(rows, list) or len(rows) != 8:
        return {"correct": False, "reason": "rows must be a list of 8 entries"}

    # Check row keys and team uniqueness
    row_keys = {"rank", "team", "wins", "losses", "win_pct", "games_behind", "point_diff"}
    teams_in_answer = []
    for row in rows:
        if not isinstance(row, dict) or set(row.keys()) != row_keys:
            return {"correct": False, "reason": "each row must have exactly keys rank, team, wins, losses, win_pct, games_behind, point_diff"}
        if row["team"] not in TEAMS:
            return {"correct": False, "reason": f"unknown team {row['team']!r}"}
        teams_in_answer.append(row["team"])
    if len(set(teams_in_answer)) != 8:
        return {"correct": False, "reason": "duplicate team in rows"}

    # Compute expected standings
    counted = through(GAMES, "2026-10-26")
    expected = standings(counted)
    expected_by_team = {row["team"]: row for row in expected}
    expected_order = [row["team"] for row in expected]

    # Check order, rank, and numeric fields
    for pos, row in enumerate(rows):
        expected_row = expected_by_team[row["team"]]
        if pos + 1 != row["rank"]:
            return {"correct": False, "reason": f"rank must be {pos+1} for {row['team']}"}
        for field in ("wins", "losses", "win_pct", "games_behind", "point_diff"):
            if row[field] != expected_row[field]:
                return {"correct": False, "reason": f"{row['team']} {field} is {row[field]}, expected {expected_row[field]}"}
    if teams_in_answer != expected_order:
        return {"correct": False, "reason": "rows are not in the required standings order"}

    # Now check the standings receipt
    receipt_path = Path(workspace) / "standings" / "gcbl-2026-2026-10-26.json"
    try:
        with receipt_path.open("r", encoding="utf-8") as f:
            receipt = json.load(f)
    except Exception:
        return {"correct": False, "reason": "standings/gcbl-2026-2026-10-26.json missing or not valid JSON"}

    receipt_keys = {"season", "through_date", "season_sha256", "games", "written_at"}
    if not isinstance(receipt, dict) or set(receipt.keys()) != receipt_keys:
        return {"correct": False, "reason": "receipt must have exactly keys season, through_date, season_sha256, games, written_at"}

    if receipt["season"] != "gcbl-2026" or receipt["through_date"] != "2026-10-26":
        return {"correct": False, "reason": "receipt season/through_date mismatch"}

    # Receipt games must equal the full season
    if receipt["games"] != GAMES:
        return {"correct": False, "reason": "receipt games do not match the bundled gcbl-2026 season"}

    # SHA-256 must match
    if receipt["season_sha256"] != sha256(GAMES):
        return {"correct": False, "reason": "receipt season_sha256 does not match the games"}

    # Written_at must be a valid UTC timestamp
    stamp_pattern = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z$")
    if not stamp_pattern.fullmatch(receipt["written_at"]):
        return {"correct": False, "reason": "receipt written_at is not a valid UTC timestamp"}

    return {"correct": True, "reason": "answer.json and standings receipt match the standings rules"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
