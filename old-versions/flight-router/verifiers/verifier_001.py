"""Use case 001 of flight-router: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/flight-router/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'status': 'found', 'airports': ['AKN', 'ANC', 'DEN', 'FRA', 'TIA']}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path
    from collections import Counter
    from itertools import pairwise

    try:
        with (Path(workspace) / "answer.json").open(encoding="utf-8") as f:
            answer = json.load(f)
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except Exception as exc:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {exc}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "the answer refuses the task"}
    if "status" not in answer or "airports" not in answer:
        return {"correct": False, "reason": "answer must contain status and airports"}

    status = answer["status"]
    route = answer["airports"]

    data_path = (
        Path(__file__).parents[1]
        / "skill"
        / "plan-flight-route"
        / "data.json"
    )
    try:
        with data_path.open(encoding="utf-8") as f:
            data = json.load(f)
        airport_info = data["AIRPORTS"]
        departures = {}
        for code, dests in data.get("FLIGHTS", {}).items():
            departures[code] = set(dests.split()) if isinstance(dests, str) else set(dests)
        arrivals = {}
        for origin, dests in departures.items():
            for dest in dests:
                arrivals.setdefault(dest, []).append(origin)
    except Exception as exc:
        return {"correct": False, "reason": f"could not read task data: {exc}"}

    def fewest_legs(origins, destinations):
        targets = set(destinations)
        reached = set(origins)
        frontier = set(origins)
        legs = 0
        while frontier:
            legs += 1
            frontier = {
                after
                for before in frontier
                for after in departures.get(before, ())
            } - reached
            if frontier & targets:
                return legs
            reached |= frontier
        return None

    origins = [code for code in ("AKN",) if code in airport_info]
    destinations = [code for code in ("TIA",) if code in airport_info]

    if not origins:
        status_expected = "no_such_airport"
        fact = "the origin 'AKN' names no airport"
    elif not destinations:
        status_expected = "no_such_airport"
        fact = "the destination 'TIA' names no airport"
    elif set(origins) & set(destinations):
        status_expected = "same_place"
        shared = sorted(set(origins) & set(destinations))[0]
        fact = f"{shared} is both an origin and a destination airport"
    elif not any(code in departures for code in origins):
        status_expected = "no_flight"
        fact = f"no origin airport {origins} has a flight out"
    elif not any(code in arrivals for code in destinations):
        status_expected = "no_flight"
        fact = f"no destination airport {destinations} has a flight in"
    else:
        fewest = fewest_legs(origins, destinations)
        if fewest is None:
            status_expected = "no_route"
            fact = "no route of any length joins them"
        else:
            status_expected = "found"
            fact = f"a route of {fewest} flight(s) is the shortest"

    if status != status_expected:
        return {
            "correct": False,
            "reason": f"{fact}, so the status is {status_expected}, but the answer says {status}",
        }

    if status_expected != "found":
        if route != []:
            return {"correct": False, "reason": "airports must be empty unless status is found"}
        return {"correct": True, "reason": f"{fact}, as the answer says"}

    if not isinstance(route, list):
        return {"correct": False, "reason": "airports must be a list"}
    if not all(isinstance(code, str) for code in route):
        return {"correct": False, "reason": "every airport must be a known IATA code, none twice"}

    def route_problem(route, origins, destinations):
        legs = len(route) - 1
        if legs < 1:
            return {"message": "a route needs at least two airports, an origin and a destination"}
        unknown = sorted({code for code in route if code not in airport_info})
        repeated = sorted(code for code, count in Counter(route).items() if count > 1)
        if unknown or repeated:
            return {
                "message": "every airport must be a known IATA code, none twice",
                "unknown": unknown,
                "repeated": repeated,
            }
        if route[0] not in origins:
            return {
                "message": f"the route starts at {route[0]}, which is not an origin airport",
                "origins": origins,
            }
        if route[-1] not in destinations:
            return {
                "message": f"the route ends at {route[-1]}, which is not a destination airport",
                "destinations": destinations,
            }
        missing = [
            f"{before}-{after}"
            for before, after in pairwise(route)
            if after not in departures.get(before, ())
        ]
        if missing:
            return {
                "message": f"{len(missing)} of the route's {legs} flights do not exist",
                "missing": missing,
            }
        return None

    problem = route_problem(route, origins, destinations)
    if problem:
        detail = ""
        if "unknown" in problem:
            detail += f"; unknown={problem['unknown']}"
        if "repeated" in problem:
            detail += f"; repeated={problem['repeated']}"
        if "missing" in problem:
            detail += f"; missing={problem['missing']}"
        return {"correct": False, "reason": problem["message"] + detail}

    legs = len(route) - 1
    return {"correct": True, "reason": f"a route of {legs} real flight(s); the fewest is {fewest}"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
