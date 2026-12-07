"""Finds, for each case, a group whose table one plausible mistake changes, writes its teams.csv and results.csv,
use case and verifier.

python3 gen.py <task folder>
"""

import csv
import json
import random
import sys
from itertools import groupby
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import standings  # noqa: E402
from group import CARD_KINDS, FILES, Group, read  # noqa: E402
from table import answer  # noqa: E402


class NoReapply(standings.Table):
    """uefa without (5): a set head to head splits only partly is ranked by the overall criteria."""

    def head_to_head(self, tied):
        if len(tied) == 1:
            return tied
        head = self.mini(tied)
        ranked = sorted(tied, key=lambda team: self.score(head[team]), reverse=True)
        buckets = [list(b) for _, b in groupby(ranked, key=lambda team: self.score(head[team]))]
        if len(buckets) == 1:
            return sorted(tied, key=self.overall_key)
        return [team for bucket in buckets for team in sorted(bucket, key=self.overall_key)]


class Recompute(standings.Table):
    """fifa with head to head recomputed for a smaller part of a set, as uefa does."""

    def fifa(self):
        order = []
        level = sorted(self.teams, key=lambda team: self.score(self.overall[team]), reverse=True)
        for _, tied in groupby(level, key=lambda team: self.score(self.overall[team])):
            order += self.split(list(tied))
        return order

    def split(self, tied):
        if len(tied) == 1:
            return tied
        head = self.mini(tied)
        ranked = sorted(tied, key=lambda team: self.score(head[team]), reverse=True)
        buckets = [list(b) for _, b in groupby(ranked, key=lambda team: self.score(head[team]))]
        if len(buckets) == 1:
            return sorted(tied, key=lambda team: (-self.overall[team].fair_play, self.seeds[team]))
        return [team for bucket in buckets for team in self.split(bucket)]


def ranked(table_class, group, ruleset, through, card_points=None, seeds=None):
    saved = standings.CARD_POINTS
    if card_points:
        standings.CARD_POINTS = card_points
    try:
        if seeds:
            group = Group(group.tournament, group.letter, seeds, group.games)
        table = table_class(group, standings.counted(group, through))
        order = table.fifa() if ruleset == "fifa" else table.uefa()
        return [(team, table.overall[team].points) for team in order]
    finally:
        standings.CARD_POINTS = saved


PAIRS = [[(0, 1), (2, 3)], [(0, 2), (1, 3)], [(0, 3), (1, 2)]]


def random_rows(rng, teams, postponed=False):
    rows = []
    for matchday, pairs in enumerate(PAIRS, 1):
        for a, b in pairs:
            home, away = (teams[a], teams[b]) if rng.random() < 0.5 else (teams[b], teams[a])
            row = {"matchday": matchday, "home": home, "away": away, "status": "played",
                   "home_goals": rng.choice([0, 0, 1, 1, 2, 3]), "away_goals": rng.choice([0, 0, 1, 1, 2, 3])}
            for side in ("home", "away"):
                for kind, weight in zip(CARD_KINDS, (2.0, 0.15, 0.1, 0.05)):
                    row[f"{side}_{kind}"] = sum(rng.random() < weight / 3 for _ in range(3)) if kind == "yellow" else int(rng.random() < weight)
            rows.append(row)
    if postponed:
        row = rng.choice([r for r in rows if r["matchday"] == 2])
        row.update({"status": "postponed", "home_goals": "", "away_goals": ""})
        for side in ("home", "away"):
            for kind in CARD_KINDS:
                row[f"{side}_{kind}"] = ""
    return rows


def write(case, teams, rows):
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "teams.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["team", "seed"])
        writer.writerows([team, n] for n, team in enumerate(teams, 1))
    columns = ["matchday", "home", "away", "status", "home_goals", "away_goals"]
    columns += [f"{side}_{kind}" for side in ("home", "away") for kind in CARD_KINDS]
    with (folder / "results.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def search(case, teams, condition, postponed=False, seed=0):
    rng = random.Random(seed)
    for _ in range(200000):
        rows = random_rows(rng, teams, postponed)
        write(case, teams, rows)
        group = read(case)
        if condition(group):
            return group
    raise SystemExit(f"no group found for case {case}")


def differs(table_class, ruleset, through=3, **kw):
    return lambda g: ranked(table_class, g, ruleset, through, **kw) != ranked(standings.Table, g, ruleset, through)


CASES = {
    "001": (["Riverside Rovers", "Hillcrest United", "Old Mill Athletic", "Canal Street FC"], "uefa", None,
            differs(NoReapply, "uefa"), False,
            "I'm running the stats for our charity five-a-side tournament and we use the UEFA tiebreak rules for the"
            " group stage. Group A's teams are in teams.csv (with their seeding from the draw) and every result is in"
            " results.csv. What's the final group table?"),
    "002": (["Northgate Wanderers", "St Anne's Juniors", "Parkside Albion", "Harbour Lights"], "fifa", None,
            differs(Recompute, "fifa"), False,
            "Can you work out the final standings for our under-14 group? The tournament follows FIFA's World Cup"
            " tiebreakers. teams.csv has the teams and seeds, results.csv has all six matches with the cards."),
    "003": (["Elm Park", "Railway Inn XI", "Foundry Lane", "The Gasworks"], "fifa", 2,
            lambda g: ranked(standings.Table, g, "fifa", 2) != ranked(standings.Table, g, "fifa", 3), True,
            "For the club newsletter I need the group table as it stood after matchday 2, under the FIFA tiebreakers"
            " we use. Everything's in teams.csv and results.csv (one game got postponed)."),
    "004": (["Westbrook Town", "Kingsley Park", "Abbey Road Rangers", "Fenwick Colts"], "fifa", None,
            lambda g: differs(standings.Table, "fifa", card_points=(-1, -1, -1, -1))(g)
            and ranked(standings.Table, g, "fifa", 3)[:2] != ranked(standings.Table, g, "fifa", 3, card_points=(-1, -1, -1, -1))[:2], False,
            "results.csv and teams.csv for group C attached. FIFA tiebreakers. who finishes where?"),
    "005": (["Lakeside Lions", "Moor Lane", "Bridgefield", "Quarry Bank"], "uefa", None,
            lambda g: ranked(standings.Table, g, "uefa", 3, seeds={t: -s for t, s in g.seeds.items()}) != ranked(standings.Table, g, "uefa", 3), False,
            "Forwarding from our league secretary: \"Group D is done. We go by UEFA's rules for ties. Could someone"
            " give me the final table? teams.csv and results.csv attached.\""),
}
for case, (teams, ruleset, through, condition, postponed, prompt) in CASES.items():
    search(case, teams, condition, postponed, seed=int(case))
    files = {n: f"use-cases/files/{case}/{n}" for n in ["teams.csv", "results.csv"]}
    (task / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    after = f", {through}" if through else ""
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of group-stage-standings: {ruleset} tiebreakers{f", after matchday {through}" if through else ""}."""\n\n'
        "from table import answer, check_answer\n\n"
        "# The tiebreakers the prompt names, and the matchday it asks about.\n"
        f'EXPECTED = answer("{case}", "{ruleset}"{after})\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(case, ruleset, through))
print("each case was found by the mistake it turns on: uefa (5) skipped, fifa head to head recomputed, matchday"
      " cutoff ignored, every card counted as -1, seeds read backwards")
