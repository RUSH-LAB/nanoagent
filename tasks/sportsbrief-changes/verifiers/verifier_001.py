"""Use case 001 of sportsbrief-changes: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/sportsbrief-changes/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'feed': 'feed-a',
                 'teams': ['Harbor Lynx', 'Delta Otters'],
                 'since': '2026-11-03T00:00:00Z',
                 'finals': [{'game': 'g28',
                             'home': 'Prairie Bison',
                             'away': 'Harbor Lynx',
                             'home_score': 98,
                             'away_score': 95,
                             'at': '2026-11-03T03:05:00Z'},
                            {'game': 'g29',
                             'home': 'Harbor Lynx',
                             'away': 'Lakeside Cranes',
                             'home_score': 103,
                             'away_score': 97,
                             'at': '2026-11-05T02:10:00Z'},
                            {'game': 'g30',
                             'home': 'Bayou Herons',
                             'away': 'Delta Otters',
                             'home_score': 95,
                             'away_score': 90,
                             'at': '2026-11-05T02:30:00Z'},
                            {'game': 'g27',
                             'home': 'Delta Otters',
                             'away': 'Lakeside Cranes',
                             'home_score': 100,
                             'away_score': 94,
                             'at': '2026-11-06T02:00:00Z'},
                            {'game': 'g33',
                             'home': 'Bayou Herons',
                             'away': 'Harbor Lynx',
                             'home_score': 102,
                             'away_score': 98,
                             'at': '2026-11-07T02:15:00Z'},
                            {'game': 'g34',
                             'home': 'Delta Otters',
                             'away': 'Prairie Bison',
                             'home_score': 94,
                             'away_score': 90,
                             'at': '2026-11-07T02:40:00Z'}],
                 'schedule_changes': [{'game': 'g35',
                                       'home': 'Summit Foxes',
                                       'away': 'Delta Otters',
                                       'status': 'postponed',
                                       'new_date': None,
                                       'at': '2026-11-07T20:00:00Z'}],
                 'availability': [{'player': 'Mara Okafor',
                                   'team': 'Harbor Lynx',
                                   'status': 'available',
                                   'at': '2026-11-07T14:00:00Z'},
                                  {'player': 'Rosa Quintero',
                                   'team': 'Delta Otters',
                                   'status': 'available',
                                   'at': '2026-11-06T15:00:00Z'}],
                 'unchanged': False},
 'changes/feed-a-20261103T000000Z.json': {'events': [{'at': '2026-11-01T02:05:00Z',
                                                      'away': 'Canyon Hawks',
                                                      'away_score': 92,
                                                      'game': 'g21',
                                                      'home': 'Harbor Lynx',
                                                      'home_score': 99,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 1,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-01T02:40:00Z',
                                                      'away': 'Prairie Bison',
                                                      'away_score': 104,
                                                      'game': 'g22',
                                                      'home': 'Bayou Herons',
                                                      'home_score': 108,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 2,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-01T03:10:00Z',
                                                      'away': 'Summit Foxes',
                                                      'away_score': 93,
                                                      'game': 'g23',
                                                      'home': 'Delta Otters',
                                                      'home_score': 96,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 3,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-01T03:30:00Z',
                                                      'away': 'Ridge Wolves',
                                                      'away_score': 95,
                                                      'game': 'g24',
                                                      'home': 'Lakeside Cranes',
                                                      'home_score': 101,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 4,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-01T15:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Rosa Quintero',
                                                      'seq': 5,
                                                      'status': 'questionable',
                                                      'team': 'Delta Otters'},
                                                     {'at': '2026-11-02T14:00:00Z',
                                                      'away': 'Lakeside Cranes',
                                                      'away_score': None,
                                                      'game': 'g27',
                                                      'home': 'Delta Otters',
                                                      'home_score': None,
                                                      'kind': 'postponed',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 6,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-02T16:30:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Mara Okafor',
                                                      'seq': 7,
                                                      'status': 'out',
                                                      'team': 'Harbor Lynx'},
                                                     {'at': '2026-11-03T00:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Priya Castellanos',
                                                      'seq': 8,
                                                      'status': 'questionable',
                                                      'team': 'Delta Otters'},
                                                     {'at': '2026-11-03T02:00:00Z',
                                                      'away': 'Ridge Wolves',
                                                      'away_score': 83,
                                                      'game': 'g25',
                                                      'home': 'Summit Foxes',
                                                      'home_score': 87,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 9,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-03T02:20:00Z',
                                                      'away': 'Bayou Herons',
                                                      'away_score': 89,
                                                      'game': 'g26',
                                                      'home': 'Canyon Hawks',
                                                      'home_score': 92,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 10,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-03T02:45:00Z',
                                                      'away': 'Harbor Lynx',
                                                      'away_score': 96,
                                                      'game': 'g28',
                                                      'home': 'Prairie Bison',
                                                      'home_score': 98,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 11,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-03T03:05:00Z',
                                                      'away': 'Harbor Lynx',
                                                      'away_score': 95,
                                                      'game': 'g28',
                                                      'home': 'Prairie Bison',
                                                      'home_score': 98,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 12,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-03T18:00:00Z',
                                                      'away': 'Lakeside Cranes',
                                                      'away_score': None,
                                                      'game': 'g27',
                                                      'home': 'Delta Otters',
                                                      'home_score': None,
                                                      'kind': 'rescheduled',
                                                      'new_date': '2026-11-06',
                                                      'player': None,
                                                      'seq': 13,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-04T12:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Teo Lindqvist',
                                                      'seq': 14,
                                                      'status': 'probable',
                                                      'team': 'Summit Foxes'},
                                                     {'at': '2026-11-04T20:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Mara Okafor',
                                                      'seq': 15,
                                                      'status': 'questionable',
                                                      'team': 'Harbor Lynx'},
                                                     {'at': '2026-11-05T02:10:00Z',
                                                      'away': 'Lakeside Cranes',
                                                      'away_score': 97,
                                                      'game': 'g29',
                                                      'home': 'Harbor Lynx',
                                                      'home_score': 103,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 16,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-05T02:30:00Z',
                                                      'away': 'Delta Otters',
                                                      'away_score': 90,
                                                      'game': 'g30',
                                                      'home': 'Bayou Herons',
                                                      'home_score': 95,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 17,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-05T02:50:00Z',
                                                      'away': 'Prairie Bison',
                                                      'away_score': 88,
                                                      'game': 'g31',
                                                      'home': 'Summit Foxes',
                                                      'home_score': 91,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 18,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-05T03:00:00Z',
                                                      'away': 'Canyon Hawks',
                                                      'away_score': 96,
                                                      'game': 'g32',
                                                      'home': 'Ridge Wolves',
                                                      'home_score': 99,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 19,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-05T13:00:00Z',
                                                      'away': 'Harbor Lynx',
                                                      'away_score': None,
                                                      'game': 'g33',
                                                      'home': 'Bayou Herons',
                                                      'home_score': None,
                                                      'kind': 'postponed',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 20,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-06T02:00:00Z',
                                                      'away': 'Lakeside Cranes',
                                                      'away_score': 94,
                                                      'game': 'g27',
                                                      'home': 'Delta Otters',
                                                      'home_score': 100,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 21,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-06T15:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Rosa Quintero',
                                                      'seq': 22,
                                                      'status': 'available',
                                                      'team': 'Delta Otters'},
                                                     {'at': '2026-11-07T02:15:00Z',
                                                      'away': 'Harbor Lynx',
                                                      'away_score': 98,
                                                      'game': 'g33',
                                                      'home': 'Bayou Herons',
                                                      'home_score': 102,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 23,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-07T02:40:00Z',
                                                      'away': 'Prairie Bison',
                                                      'away_score': 90,
                                                      'game': 'g34',
                                                      'home': 'Delta Otters',
                                                      'home_score': 94,
                                                      'kind': 'final',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 24,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-07T14:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Mara Okafor',
                                                      'seq': 25,
                                                      'status': 'available',
                                                      'team': 'Harbor Lynx'},
                                                     {'at': '2026-11-07T20:00:00Z',
                                                      'away': 'Delta Otters',
                                                      'away_score': None,
                                                      'game': 'g35',
                                                      'home': 'Summit Foxes',
                                                      'home_score': None,
                                                      'kind': 'postponed',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 26,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-08T12:00:00Z',
                                                      'away': 'Ridge Wolves',
                                                      'away_score': None,
                                                      'game': 'g36',
                                                      'home': 'Canyon Hawks',
                                                      'home_score': None,
                                                      'kind': 'postponed',
                                                      'new_date': None,
                                                      'player': None,
                                                      'seq': 27,
                                                      'status': None,
                                                      'team': None},
                                                     {'at': '2026-11-08T13:00:00Z',
                                                      'away': None,
                                                      'away_score': None,
                                                      'game': None,
                                                      'home': None,
                                                      'home_score': None,
                                                      'kind': 'availability',
                                                      'new_date': None,
                                                      'player': 'Noor Halvorsen',
                                                      'seq': 28,
                                                      'status': 'out',
                                                      'team': 'Lakeside Cranes'}],
                                          'feed': 'feed-a',
                                          'feed_sha256': '6238e127b58b8115a9527ad9dc90a010a79695249cab881f2928090bf095cc9b',
                                          'since': '2026-11-03T00:00:00Z',
                                          'written_at': '2026-11-30T23:54:32Z'}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    root = Path(workspace)

    # --- answer.json ---
    answer_path = root / "answer.json"
    try:
        answer = json.loads(answer_path.read_text(encoding="utf-8"))
    except Exception:
        return {"correct": False, "reason": "answer.json is missing or not JSON"}
    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "answer.json refuses the task"}

    # --- receipt left by list_events ---
    expected_receipt = EXPECTED["changes/feed-a-20261103T000000Z.json"]
    receipt_path = root / "changes" / "feed-a-20261103T000000Z.json"
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except Exception:
        return {"correct": False, "reason": "changes/feed-a-20261103T000000Z.json is missing or not JSON"}

    required_receipt_keys = {"feed", "since", "feed_sha256", "events", "written_at"}
    if not isinstance(receipt, dict) or set(receipt) != required_receipt_keys:
        return {"correct": False, "reason": "receipt does not hold exactly feed, since, feed_sha256, events and written_at"}

    feed = "feed-a"
    teams = ["Harbor Lynx", "Delta Otters"]
    since = "2026-11-03T00:00:00Z"

    if receipt["feed"] != feed or receipt["since"] != since:
        return {"correct": False, "reason": "receipt is for another feed or since"}
    if receipt["events"] != expected_receipt["events"]:
        return {"correct": False, "reason": "receipt events are not the bundled feed-a after this task's run"}
    if receipt["feed_sha256"] != expected_receipt["feed_sha256"]:
        return {"correct": False, "reason": "receipt feed_sha256 does not match its events"}

    # Validate written_at as a UTC timestamp.
    STAMP = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z$")

    def stamp_problem(text):
        m = STAMP.fullmatch(text) if isinstance(text, str) else None
        if not m:
            return f"{text!r} is not a UTC time YYYY-MM-DDTHH:MM:SSZ"
        year, month, day, hour, minute, second = (int(part) for part in m.groups())
        if month == 2:
            dim = 29 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 28
        elif month in (4, 6, 9, 11):
            dim = 30
        else:
            dim = 31
        if not (1 <= month <= 12 and 1 <= day <= dim and hour <= 23 and minute <= 59 and second <= 59):
            return f"{text!r} is not a calendar day/time"
        return None

    written_problem = stamp_problem(receipt["written_at"])
    if written_problem:
        return {"correct": False, "reason": f"receipt written_at is not a UTC time: {written_problem}"}

    # --- Recompute the expected brief from the receipt's events, using the task rules ---
    events = receipt["events"]

    def after(events, since):
        return [event for event in events if event["at"] > since]

    def about(event, teams):
        if event["kind"] == "availability":
            return event["team"] in teams
        return event["home"] in teams or event["away"] in teams

    def latest(items):
        return max(items, key=lambda event: event["seq"]) if items else None

    news = [event for event in after(events, since) if about(event, teams)]
    games = {event["game"] for event in news if event["game"] is not None}

    finals, schedule_changes = [], []
    for game in sorted(games):
        final = latest([event for event in news if event["game"] == game and event["kind"] == "final"])
        change = latest([event for event in news if event["game"] == game and event["kind"] in ("postponed", "rescheduled")])

        if final is not None:
            finals.append({
                "game": game,
                "home": final["home"],
                "away": final["away"],
                "home_score": final["home_score"],
                "away_score": final["away_score"],
                "at": final["at"],
            })

        if change is not None and (final is None or change["seq"] > final["seq"]):
            schedule_changes.append({
                "game": game,
                "home": change["home"],
                "away": change["away"],
                "status": change["kind"],
                "new_date": change["new_date"],
                "at": change["at"],
            })

    players = sorted({event["player"] for event in news if event["kind"] == "availability"})
    availability = []
    for player in players:
        status = latest([event for event in news if event["kind"] == "availability" and event["player"] == player])
        availability.append({
            "player": player,
            "team": status["team"],
            "status": status["status"],
            "at": status["at"],
        })

    finals.sort(key=lambda entry: (entry["at"], entry["game"]))
    schedule_changes.sort(key=lambda entry: (entry["at"], entry["game"]))

    expected = {
        "finals": finals,
        "schedule_changes": schedule_changes,
        "availability": availability,
        "unchanged": not (finals or schedule_changes or availability),
    }

    # --- Task echo ---
    if answer.get("feed") != feed or answer.get("teams") != teams or answer.get("since") != since:
        return {"correct": False, "reason": "submission does not name the task's feed, teams and since exactly"}

    # --- List types ---
    for field in ("finals", "schedule_changes", "availability"):
        if not isinstance(answer.get(field), list):
            return {"correct": False, "reason": f"{field} is not a list"}

    # --- Well-formedness: no duplicate game/player within one list ---
    for what, key in (("finals", "game"), ("schedule_changes", "game"), ("availability", "player")):
        values = []
        for entry in answer[what]:
            if not isinstance(entry, dict) or key not in entry:
                return {"correct": False, "reason": f"{what} contains a malformed entry"}
            values.append(entry[key])
        if len(values) != len(set(values)):
            return {"correct": False, "reason": f"a {key} is listed more than once under {what}"}

    # --- Exact content and order ---
    if answer["finals"] != expected["finals"]:
        return {"correct": False, "reason": "finals do not match the latest finals after the visit, in the required order"}
    if answer["schedule_changes"] != expected["schedule_changes"]:
        return {"correct": False, "reason": "schedule_changes do not match the rules after the visit"}
    if answer["availability"] != expected["availability"]:
        return {"correct": False, "reason": "availability does not match the latest updates after the visit"}

    # --- unchanged flag ---
    empty = not (answer["finals"] or answer["schedule_changes"] or answer["availability"])
    if answer.get("unchanged") != empty:
        return {"correct": False, "reason": "unchanged is not true exactly when the three lists are empty"}

    return {"correct": True, "reason": "all checks hold"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
