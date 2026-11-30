"""The briefing rules: pure functions of a feed's events, shared by the tools and the verifier.

verifier/rules.py is a byte-for-byte copy of this file (tests/test_rules.py enforces it), so the
verifier re-derives every final, schedule change and availability entry with the very code the
tools used, importing only pure standard-library modules. Values are plain JSON values here: an
event is a dict with every field, null where its kind has no use for it.
"""

import hashlib
import json
import re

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
KINDS = ("final", "postponed", "rescheduled", "availability")
SCHEDULE_KINDS = ("postponed", "rescheduled")
STATUSES = ("out", "questionable", "probable", "available")
GAME_ID = re.compile(r"^g[0-9]{2}$")
DATE = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})$")
STAMP = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z$")
MIN_TEAMS, MAX_TEAMS = 1, 4
RECEIPTS = "changes"  # list_events records what it read under <workspace>/changes/<feed>-<since digits>.json
# sha256 of each bundled feed's canonical JSON (src/plugin/data.py); tests/test_data.py keeps them current.
DATA_SHA256 = {
    "feed-a": "6238e127b58b8115a9527ad9dc90a010a79695249cab881f2928090bf095cc9b",
    "feed-b": "75ffcd500f09f0263ea5f5fe27bad50b74f69fdf636f880c7425c9c579192a88",
}
# What each kind of event fills; every other field is null.
FIELDS = {
    "final": ("game", "home", "away", "home_score", "away_score"),
    "postponed": ("game", "home", "away"),
    "rescheduled": ("game", "home", "away", "new_date"),
    "availability": ("player", "team", "status"),
}
EVENT_KEYS = ("seq", "at", "kind", "game", "home", "away", "home_score", "away_score", "new_date", "player", "team", "status")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year, month):
    if month == 2:
        return 29 if is_leap(year) else 28
    return 30 if month in (4, 6, 9, 11) else 31


def date_problem(text):
    """Why ``text`` is not a calendar date YYYY-MM-DD, or None."""
    found = DATE.fullmatch(text)
    if not found:
        return f"{text!r} is not a date YYYY-MM-DD"
    year, month, day = (int(part) for part in found.groups())
    if not 1 <= month <= 12 or not 1 <= day <= days_in_month(year, month):
        return f"{text!r} is not a calendar day"
    return None


def stamp_problem(text):
    """Why ``text`` is not a UTC time YYYY-MM-DDTHH:MM:SSZ, or None. Such times compare as text."""
    found = STAMP.fullmatch(text) if isinstance(text, str) else None
    if not found:
        return f"{text!r} is not a UTC time YYYY-MM-DDTHH:MM:SSZ"
    year, month, day, hour, minute, second = (int(part) for part in found.groups())
    if not 1 <= month <= 12 or not 1 <= day <= days_in_month(year, month):
        return f"{text!r} is not a calendar day"
    if hour > 23 or minute > 59 or second > 59:
        return f"{text!r} is not a time of day"
    return None


def receipt_name(feed, since):
    """The receipt file for ``feed`` and ``since``: the stamp's digits only, e.g. feed-a-20261103T000000Z.json."""
    return f"{feed}-{since.replace('-', '').replace(':', '')}.json"


def teams_problem(teams):
    """Why ``teams`` (a list of names) is not a valid set of followed teams, or None."""
    if not MIN_TEAMS <= len(teams) <= MAX_TEAMS:
        return f"teams must name {MIN_TEAMS} to {MAX_TEAMS} teams, not {len(teams)}"
    if len(set(teams)) != len(teams):
        return "teams names a team twice"
    unknown = [team for team in teams if team not in TEAMS]
    if unknown:
        return f"{unknown[0]!r} is not a league team"
    return None


def event_problem(event):
    """Why the plain ``event`` is malformed, or None: its kind's fields are set and no other."""
    if event["kind"] not in KINDS:
        return f"event {event['seq']} has no kind {event['kind']!r}"
    filled = FIELDS[event["kind"]]
    for name in EVENT_KEYS[3:]:
        if name in filled and event[name] is None:
            return f"event {event['seq']} ({event['kind']}) lacks {name}"
        if name not in filled and event[name] is not None:
            return f"event {event['seq']} ({event['kind']}) sets {name}"
    problem = stamp_problem(event["at"])
    if problem:
        return f"event {event['seq']}: {problem}"
    if event["game"] is not None:
        if not GAME_ID.fullmatch(event["game"]):
            return f"event {event['seq']}: {event['game']!r} is not a game id"
        if event["home"] not in TEAMS or event["away"] not in TEAMS or event["home"] == event["away"]:
            return f"event {event['seq']} is not between two different league teams"
    if event["kind"] == "final" and (event["home_score"] == event["away_score"] or min(event["home_score"], event["away_score"]) < 0):
        return f"event {event['seq']} is a final with no winner"
    if event["new_date"] is not None and date_problem(event["new_date"]):
        return f"event {event['seq']}: {date_problem(event['new_date'])}"
    if event["kind"] == "availability":
        if event["team"] not in TEAMS:
            return f"event {event['seq']} names no league team"
        if event["status"] not in STATUSES or not event["player"].strip():
            return f"event {event['seq']} has no player or no status"
    return None


def feed_problem(name, events):
    """What is wrong with ``events`` as the bundled feed ``name``, or None."""
    if name not in DATA_SHA256:
        return f"{name!r} is not a bundled feed"
    if not events:
        return "the feed holds no event"
    if [event["seq"] for event in events] != list(range(1, len(events) + 1)):
        return "the events are not numbered 1, 2, ... in feed order"
    for event in events:
        problem = event_problem(event)
        if problem:
            return problem
    if [event["at"] for event in events] != sorted(event["at"] for event in events):
        return "the events are not in time order"
    if sha256(events) != DATA_SHA256[name]:
        return f"the events are not the bundled feed {name}: sha256 {sha256(events)} instead of {DATA_SHA256[name]}"
    return None


def after(events, since):
    """The events published strictly after ``since``, in feed order."""
    return [event for event in events if event["at"] > since]


def about(event, teams):
    """Whether ``event`` concerns one of ``teams``."""
    if event["kind"] == "availability":
        return event["team"] in teams
    return event["home"] in teams or event["away"] in teams


def latest(events):
    """The last event of ``events`` in feed order (the greatest seq), or None."""
    return max(events, key=lambda event: event["seq"]) if events else None


def brief(events, teams, since):
    """The brief the rules give: finals, schedule changes and availability for ``teams`` after ``since``."""
    news = [event for event in after(events, since) if about(event, teams)]
    games = {event["game"] for event in news if event["game"] is not None}
    finals, schedule = [], []
    for game in sorted(games):
        final = latest([event for event in news if event["game"] == game and event["kind"] == "final"])
        change = latest([event for event in news if event["game"] == game and event["kind"] in SCHEDULE_KINDS])
        if final is not None:
            finals.append(
                {
                    "game": game,
                    "home": final["home"],
                    "away": final["away"],
                    "home_score": final["home_score"],
                    "away_score": final["away_score"],
                    "at": final["at"],
                }
            )
        # A schedule change is news only while no later final settles the game.
        if change is not None and (final is None or change["seq"] > final["seq"]):
            schedule.append(
                {
                    "game": game,
                    "home": change["home"],
                    "away": change["away"],
                    "status": change["kind"],
                    "new_date": change["new_date"],
                    "at": change["at"],
                }
            )
    players = sorted({event["player"] for event in news if event["kind"] == "availability"})
    availability = []
    for player in players:
        status = latest([event for event in news if event["kind"] == "availability" and event["player"] == player])
        availability.append({"player": player, "team": status["team"], "status": status["status"], "at": status["at"]})
    finals.sort(key=lambda entry: (entry["at"], entry["game"]))
    schedule.sort(key=lambda entry: (entry["at"], entry["game"]))
    return {
        "finals": finals,
        "schedule_changes": schedule,
        "availability": availability,
        "unchanged": not (finals or schedule or availability),
    }
