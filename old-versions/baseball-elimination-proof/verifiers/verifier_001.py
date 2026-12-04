"""Use case 001 of baseball-elimination-proof: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/baseball-elimination-proof/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'eliminated': [{'team': 'Comets', 'certificate': ['Jackals', 'Otters']},
                {'team': 'Ferrets', 'certificate': ['Jackals']}],
 'alive': ['Jackals', 'Kestrels', 'Otters']}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import itertools
    from pathlib import Path
    from fractions import Fraction

    names = ["Jackals", "Otters", "Kestrels", "Comets", "Ferrets"]
    wins = {
        "Jackals": 81,
        "Otters": 79,
        "Kestrels": 73,
        "Comets": 67,
        "Ferrets": 62,
    }
    best = {
        "Jackals": 97,
        "Otters": 95,
        "Kestrels": 91,
        "Comets": 82,
        "Ferrets": 77,
    }
    games = {}
    series = [
        ("Jackals", "Otters", 6),
        ("Jackals", "Kestrels", 4),
        ("Jackals", "Comets", 1),
        ("Otters", "Kestrels", 4),
        ("Otters", "Comets", 6),
        ("Kestrels", "Comets", 3),
        ("Kestrels", "Ferrets", 7),
        ("Comets", "Ferrets", 5),
    ]
    for a, b, g in series:
        games[frozenset((a, b))] = g

    def games_among(group):
        total = 0
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                total += games.get(frozenset((a, b)), 0)
        return total

    def is_cert(team, cert):
        if not cert:
            return False
        if len(set(cert)) != len(cert):
            return False
        if team in cert:
            return False
        if any(t not in names for t in cert):
            return False
        bound = Fraction(sum(wins[t] for t in cert) + games_among(cert), len(cert))
        return bound > best[team]

    true_eliminated = set()
    for team in names:
        others = [t for t in names if t != team]
        for r in range(1, len(others) + 1):
            for cert in itertools.combinations(others, r):
                if is_cert(team, cert):
                    true_eliminated.add(team)
                    break
            else:
                continue
            break

    path = Path(workspace) / "answer.json"
    if not path.exists():
        return {"correct": False, "reason": "answer.json missing"}

    try:
        with path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict) or "refused" in answer:
        return {"correct": False, "reason": "answer is refused or not an object"}

    if not isinstance(answer.get("eliminated"), list) or not isinstance(answer.get("alive"), list):
        return {"correct": False, "reason": "answer must have eliminated and alive lists"}

    claims = {}
    problems = []

    for e in answer["eliminated"]:
        if not isinstance(e, dict) or "team" not in e or "certificate" not in e:
            return {"correct": False, "reason": "eliminated entry malformed"}
        team, cert = e["team"], e["certificate"]
        if not isinstance(team, str) or not isinstance(cert, list) or any(not isinstance(x, str) for x in cert):
            return {"correct": False, "reason": "eliminated entry malformed"}
        if team not in names:
            problems.append(f"unknown team {team}")
            continue
        if team in claims:
            problems.append(f"{team} judged more than once")
            continue
        claims[team] = ("eliminated", cert)

    for team in answer["alive"]:
        if not isinstance(team, str):
            return {"correct": False, "reason": "alive entry malformed"}
        if team not in names:
            problems.append(f"unknown team {team}")
            continue
        if team in claims:
            problems.append(f"{team} judged more than once")
            continue
        claims[team] = ("alive", None)

    for team in names:
        if team not in claims:
            problems.append(f"missing team {team}")

    if problems:
        return {"correct": False, "reason": "; ".join(problems)}

    wrong = []
    for team in names:
        kind, cert = claims[team]
        if kind == "alive":
            if team in true_eliminated:
                wrong.append(f"{team}: eliminated but submitted alive")
        else:
            if team not in true_eliminated:
                wrong.append(f"{team}: alive but submitted eliminated")
            elif not is_cert(team, cert):
                wrong.append(f"{team}: invalid certificate")

    if wrong:
        return {"correct": False, "reason": "; ".join(wrong)}

    return {"correct": True, "reason": "all 5 teams are judged correctly, every elimination with a valid certificate"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
