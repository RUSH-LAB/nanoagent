"""An independent brute-force solver for the generator, with the mistakes an agent might make as switches."""

from fractions import Fraction
from itertools import combinations


def standings(divisions, rows, division, *, swapped=False, other_division_left=True, postponed_left=False, cancelled_left=False, whole_league=False, makeups_dropped=False):
    teams = [t for t in sorted(divisions) if whole_league or divisions[t] == division]
    wins = {t: 0 for t in divisions}
    left = {t: 0 for t in divisions}
    among = {}
    postponed = {(r["Home"], r["Away"]) for r in rows if r["Status"] == "Postponed"}
    for r in rows:
        home, away = r["Home"], r["Away"]
        if r["Status"] == "Final":
            wins[home if (int(r["Home Score"]) > int(r["Away Score"])) != swapped else away] += 1
            continue
        if r["Status"] == "Postponed" and not postponed_left:
            continue
        if r["Status"] == "Cancelled" and not cancelled_left:
            continue
        if makeups_dropped and r["Status"] == "" and (home, away) in postponed:
            continue
        same = divisions[home] == divisions[away]
        for t in (home, away):
            if same or other_division_left:
                left[t] += 1
        if home in teams and away in teams:
            key = tuple(sorted((home, away)))
            among[key] = among.get(key, 0) + 1
    return teams, wins, left, among


def decide(teams, wins, left, among, tie_out=False, single_only=False):
    out, kinds = set(), {}
    for x in teams:
        best = wins[x] + left[x]
        others = [t for t in teams if t != x]
        if any(wins[t] > best or (tie_out and wins[t] == best) for t in others):
            out.add(x)
            kinds[x] = "single"
            continue
        if single_only:
            continue
        for size in range(2, len(others) + 1):
            for group in combinations(others, size):
                g = sum(n for (a, b), n in among.items() if a in group and b in group)
                bound = Fraction(sum(wins[t] for t in group) + g, size)
                if bound > best or (tie_out and bound == best):
                    out.add(x)
                    kinds[x] = "group"
                    break
            if x in out:
                break
    return out, kinds


def solve(divisions, rows, division, **switches):
    tie_out = switches.pop("tie_out", False)
    single_only = switches.pop("single_only", False)
    teams, wins, left, among = standings(divisions, rows, division, **switches)
    out, kinds = decide(teams, wins, left, among, tie_out, single_only)
    asked = {t for t in divisions if divisions[t] == division}
    return {"answer": frozenset(out & asked), "kinds": {t: k for t, k in kinds.items() if t in asked}}


MUTANTS = {
    "single rival only": dict(single_only=True),
    "tie counts as out": dict(tie_out=True),
    "other-division games left out": dict(other_division_left=False),
    "whole league one race": dict(whole_league=True),
    "postponed counted twice": dict(postponed_left=True),
    "cancelled still to play": dict(cancelled_left=True),
    "makeup games dropped": dict(makeups_dropped=True),
    "scores swapped": dict(swapped=True),
}


def mutants(divisions, rows, division):
    return {name: solve(divisions, rows, division, **dict(switches))["answer"] for name, switches in MUTANTS.items()}
