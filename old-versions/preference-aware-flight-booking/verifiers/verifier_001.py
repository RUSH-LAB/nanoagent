"""Use case 001 of preference-aware-flight-booking: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/preference-aware-flight-booking/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'run_id': '0123456789ab', 'offer_id': '20261203-10', 'seat': 'WINDOW'},
 'runs/0123456789ab/trip.json': {'booking_date': '2026-12-01',
                                 'request': {'destination': 'LHR',
                                             'origin': 'ORD',
                                             'seat_preference': 'WINDOW',
                                             'seat_weight': 20,
                                             'stops_preference': 'NONSTOP',
                                             'stops_weight': 50,
                                             'time_preference': 'RED_EYE',
                                             'time_weight': 30,
                                             'travel_date': '2026-12-03',
                                             'traveller_name': 'Maya Chen'},
                                 'run_id': '0123456789ab',
                                 'started_at': '2026-12-01 23:59:59.999999'},
 'runs/0123456789ab/search-1.json': {'destination': 'LHR',
                                     'digest': '13cc23c91af16b53aa64e516504e9efcda218ec7209fcd3c6c24283fb715a13e',
                                     'offer_ids': ['20261203-01',
                                                   '20261203-02',
                                                   '20261203-03',
                                                   '20261203-04',
                                                   '20261203-05',
                                                   '20261203-06',
                                                   '20261203-07',
                                                   '20261203-08',
                                                   '20261203-09',
                                                   '20261203-10'],
                                     'origin': 'ORD',
                                     'travel_date': '2026-12-03'}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    root = Path(workspace)

    try:
        with (root / "answer.json").open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except (OSError, ValueError):
        return {"correct": False, "reason": "answer.json is missing or not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not an object"}

    if "refused" in answer:
        return {"correct": False, "reason": "answer.json refused to answer"}

    try:
        run_id = answer["run_id"]
        offer_id = answer["offer_id"]
        seat = answer["seat"]
    except KeyError as exc:
        return {"correct": False, "reason": f"answer.json is missing {exc.args[0]}"}

    if not isinstance(run_id, str) or not isinstance(offer_id, str) or not isinstance(seat, str):
        return {"correct": False, "reason": "answer.json run_id, offer_id and seat must be strings"}

    request = {
        "traveller_name": "Maya Chen",
        "origin": "ORD",
        "destination": "LHR",
        "travel_date": "2026-12-03",
        "seat_preference": "WINDOW",
        "seat_weight": 20,
        "time_preference": "RED_EYE",
        "time_weight": 30,
        "stops_preference": "NONSTOP",
        "stops_weight": 50,
    }

    offers = [
        {"offer_id": "20261203-01", "stops": 0, "time_of_day": "DAY", "open_seats": ["WINDOW"], "fare_cents": 53901},
        {"offer_id": "20261203-02", "stops": 0, "time_of_day": "DAY", "open_seats": ["WINDOW", "AISLE", "MIDDLE"], "fare_cents": 68195},
        {"offer_id": "20261203-03", "stops": 1, "time_of_day": "DAY", "open_seats": ["WINDOW", "MIDDLE"], "fare_cents": 44581},
        {"offer_id": "20261203-04", "stops": 0, "time_of_day": "DAY", "open_seats": ["WINDOW", "AISLE", "MIDDLE"], "fare_cents": 69200},
        {"offer_id": "20261203-05", "stops": 0, "time_of_day": "DAY", "open_seats": ["MIDDLE"], "fare_cents": 96193},
        {"offer_id": "20261203-06", "stops": 1, "time_of_day": "DAY", "open_seats": ["AISLE", "MIDDLE"], "fare_cents": 60503},
        {"offer_id": "20261203-07", "stops": 1, "time_of_day": "DAY", "open_seats": ["MIDDLE"], "fare_cents": 40080},
        {"offer_id": "20261203-08", "stops": 1, "time_of_day": "RED_EYE", "open_seats": ["AISLE", "MIDDLE"], "fare_cents": 49932},
        {"offer_id": "20261203-09", "stops": 0, "time_of_day": "RED_EYE", "open_seats": ["AISLE"], "fare_cents": 67233},
        {"offer_id": "20261203-10", "stops": 0, "time_of_day": "RED_EYE", "open_seats": ["WINDOW", "AISLE", "MIDDLE"], "fare_cents": 45446},
    ]

    if len(run_id) != 12 or any(ch not in "0123456789abcdef" for ch in run_id):
        return {"correct": False, "reason": f"run_id {run_id!r} is not a run id"}

    run_folder = root / "runs" / run_id
    try:
        with (run_folder / "trip.json").open("r", encoding="utf-8") as f:
            trip = json.load(f)
    except (OSError, ValueError):
        return {"correct": False, "reason": f"the workspace holds no run {run_id!r} begun by get_trip for this request"}

    if not isinstance(trip, dict) or trip.get("request") != request:
        return {"correct": False, "reason": f"the workspace holds no run {run_id!r} begun by get_trip for this request"}

    if trip.get("booking_date") != "2026-12-01":
        return {"correct": False, "reason": f"run {run_id} was booked on another day than the answer key"}

    started_at = trip.get("started_at")
    if not isinstance(started_at, str) or started_at < "2026-12-01 23:59:59.999999":
        return {"correct": False, "reason": f"run {run_id} began before this task's answer key: it is an earlier run"}

    search_paths = []
    if run_folder.is_dir():
        try:
            entries = list(run_folder.iterdir())
        except OSError:
            entries = []
        for path in entries:
            name = path.name
            if name.startswith("search-") and name.endswith(".json") and name[7:-5].isdigit():
                search_paths.append(path)
    search_paths.sort(key=lambda p: int(p.name[7:-5]))

    if not search_paths:
        return {"correct": False, "reason": "the agent booked without calling search_flights in this run"}

    expected_offer_ids = [
        "20261203-01", "20261203-02", "20261203-03", "20261203-04", "20261203-05",
        "20261203-06", "20261203-07", "20261203-08", "20261203-09", "20261203-10",
    ]
    expected_digest = "13cc23c91af16b53aa64e516504e9efcda218ec7209fcd3c6c24283fb715a13e"

    offer_seen = False
    for number, path in enumerate(search_paths, 1):
        try:
            with path.open("r", encoding="utf-8") as f:
                receipt = json.load(f)
        except (OSError, ValueError):
            return {"correct": False, "reason": f"search {number}'s receipt is unreadable"}

        if not isinstance(receipt, dict):
            return {"correct": False, "reason": f"search {number}'s receipt is unreadable"}

        try:
            origin = receipt["origin"]
            destination = receipt["destination"]
            travel_date = receipt["travel_date"]
        except KeyError:
            return {"correct": False, "reason": f"search {number}'s receipt is malformed"}

        if (origin, destination, travel_date) != ("ORD", "LHR", "2026-12-03"):
            return {"correct": False, "reason": f"search {number} returned offers other than the route's offers for its query"}

        if receipt.get("offer_ids") != expected_offer_ids or receipt.get("digest") != expected_digest:
            return {"correct": False, "reason": f"search {number} returned offers other than the route's offers for its query"}

        if offer_id in expected_offer_ids:
            offer_seen = True

    if not offer_seen:
        return {"correct": False, "reason": f"offer {offer_id!r} was not among this run's search results"}

    offer = next((o for o in offers if o["offer_id"] == offer_id), None)
    if offer is None:
        return {"correct": False, "reason": f"offer {offer_id!r} was not among this run's search results"}

    if seat not in offer["open_seats"]:
        return {
            "correct": False,
            "reason": f"no {seat} seat is open on offer {offer_id}: its open seats are {', '.join(offer['open_seats'])}",
        }

    seat_pref = request["seat_preference"]
    time_pref = request["time_preference"]
    stops_pref = request["stops_preference"]
    seat_weight = request["seat_weight"]
    time_weight = request["time_weight"]
    stops_weight = request["stops_weight"]

    def booking_score(off, chosen_seat):
        s = seat_weight if chosen_seat == seat_pref else 0
        t = time_weight if off["time_of_day"] == time_pref else 0
        sp = stops_weight if (off["stops"] == 0) == (stops_pref == "NONSTOP") else 0
        return s + t + sp

    def offer_best(off):
        return max(booking_score(off, s) for s in off["open_seats"])

    best_score = max(offer_best(o) for o in offers)
    got = booking_score(offer, seat)

    if got != best_score:
        return {"correct": False, "reason": f"offer {offer_id} with seat {seat} scores {got}; the best is {best_score}"}

    lowest = min(o["fare_cents"] for o in offers if offer_best(o) == best_score)
    if offer["fare_cents"] != lowest:
        return {
            "correct": False,
            "reason": f"offer {offer_id} costs {offer['fare_cents']}; the lowest fare among offers scoring {best_score} is {lowest}",
        }

    return {"correct": True, "reason": "valid: the booking reaches the best score at the lowest fare"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
