"""The rules: times, the shape of an event, what is news, and the brief's supersession; and the verifier's
copy of the rules is byte-for-byte the tools'."""

from __future__ import annotations

from pathlib import Path

import pytest

from plugin import rules
from plugin.data import availability, final, postponed, rescheduled

ROOT = Path(__file__).resolve().parents[1]
LYNX, OTT, HER, FOX = "Harbor Lynx", "Delta Otters", "Bayou Herons", "Summit Foxes"


def test_the_verifier_runs_the_very_rules_the_tools_use() -> None:
    assert (ROOT / "verifier" / "rules.py").read_bytes() == (ROOT / "src" / "plugin" / "rules.py").read_bytes()


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("2026-11-03T00:00:00Z", None),
        ("2028-02-29T23:59:59Z", None),
        ("2026-02-29T00:00:00Z", "'2026-02-29T00:00:00Z' is not a calendar day"),
        ("2026-11-03T24:00:00Z", "'2026-11-03T24:00:00Z' is not a time of day"),
        ("2026-11-03T12:60:00Z", "'2026-11-03T12:60:00Z' is not a time of day"),
        ("2026-11-03T00:00:00", "'2026-11-03T00:00:00' is not a UTC time YYYY-MM-DDTHH:MM:SSZ"),
        ("2026-11-03 00:00:00Z", "'2026-11-03 00:00:00Z' is not a UTC time YYYY-MM-DDTHH:MM:SSZ"),
        ("2026-11-03", "'2026-11-03' is not a UTC time YYYY-MM-DDTHH:MM:SSZ"),
        ("2026-11-03T00:00:00+00:00", "'2026-11-03T00:00:00+00:00' is not a UTC time YYYY-MM-DDTHH:MM:SSZ"),
    ],
)
def test_a_since_is_a_utc_time(text: str, problem: str | None) -> None:
    assert rules.stamp_problem(text) == problem


def test_receipt_names_hold_only_the_stamps_digits() -> None:
    assert rules.receipt_name("feed-a", "2026-11-03T00:00:00Z") == "feed-a-20261103T000000Z.json"


def test_teams_are_one_to_four_distinct_league_teams() -> None:
    assert rules.teams_problem([LYNX]) is None
    assert rules.teams_problem([LYNX, OTT, HER, FOX]) is None
    assert rules.teams_problem([]) == "teams must name 1 to 4 teams, not 0"
    assert rules.teams_problem([LYNX, OTT, HER, FOX, "Ridge Wolves"]) == "teams must name 1 to 4 teams, not 5"
    assert rules.teams_problem([LYNX, LYNX]) == "teams names a team twice"
    assert rules.teams_problem(["Houston Rockets"]) == "'Houston Rockets' is not a league team"


def test_an_event_sets_exactly_its_kinds_fields() -> None:
    assert rules.event_problem(final(1, "2026-11-01T02:05:00Z", "g21", LYNX, 99, 92, HER)) is None
    assert rules.event_problem(postponed(2, "2026-11-01T02:05:00Z", "g21", LYNX, HER)) is None
    assert rules.event_problem(rescheduled(3, "2026-11-01T02:05:00Z", "g21", LYNX, HER, "2026-11-09")) is None
    assert rules.event_problem(availability(4, "2026-11-01T02:05:00Z", "Mara Okafor", LYNX, "out")) is None
    assert rules.event_problem({**final(1, "2026-11-01T02:05:00Z", "g21", LYNX, 99, 92, HER), "player": "x"}) == "event 1 (final) sets player"
    assert rules.event_problem({**postponed(2, "2026-11-01T02:05:00Z", "g21", LYNX, HER), "new_date": "2026-11-09"}) == "event 2 (postponed) sets new_date"
    assert rules.event_problem({**rescheduled(3, "2026-11-01T02:05:00Z", "g21", LYNX, HER, "2026-11-09"), "new_date": None}) == "event 3 (rescheduled) lacks new_date"
    assert rules.event_problem(final(1, "2026-11-01T02:05:00Z", "g21", LYNX, 99, 99, HER)) == "event 1 is a final with no winner"
    assert rules.event_problem(final(1, "2026-11-01T02:05:00Z", "g21", LYNX, 99, 92, LYNX)) == "event 1 is not between two different league teams"
    assert rules.event_problem(final(1, "2026-11-01T02:05:00", "g21", LYNX, 99, 92, HER)) == "event 1: '2026-11-01T02:05:00' is not a UTC time YYYY-MM-DDTHH:MM:SSZ"
    assert rules.event_problem(rescheduled(3, "2026-11-01T02:05:00Z", "g21", LYNX, HER, "2026-02-30")) == "event 3: '2026-02-30' is not a calendar day"
    assert rules.event_problem(availability(4, "2026-11-01T02:05:00Z", " ", LYNX, "out")) == "event 4 has no player or no status"
    assert rules.event_problem({**availability(4, "2026-11-01T02:05:00Z", "Mara Okafor", LYNX, "out"), "kind": "trade"}) == "event 4 has no kind 'trade'"


FEED = [
    final(1, "2026-11-01T02:00:00Z", "g01", LYNX, 99, 92, HER),
    availability(2, "2026-11-01T10:00:00Z", "Mara Okafor", LYNX, "questionable"),
    postponed(3, "2026-11-02T10:00:00Z", "g02", OTT, LYNX),
    final(4, "2026-11-03T02:00:00Z", "g03", HER, 90, 88, FOX),
    final(5, "2026-11-03T02:10:00Z", "g03", HER, 90, 89, FOX),  # a correction
    rescheduled(6, "2026-11-03T12:00:00Z", "g02", OTT, LYNX, "2026-11-05"),
    availability(7, "2026-11-03T15:00:00Z", "Mara Okafor", LYNX, "out"),
    final(8, "2026-11-05T02:00:00Z", "g02", OTT, 100, 95, LYNX),  # the rescheduled game, played
    postponed(9, "2026-11-06T10:00:00Z", "g04", FOX, HER),
    availability(10, "2026-11-06T11:00:00Z", "Teo Lindqvist", FOX, "probable"),
]


def test_after_keeps_events_strictly_later_than_since() -> None:
    assert [event["seq"] for event in rules.after(FEED, "2026-11-03T02:00:00Z")] == [5, 6, 7, 8, 9, 10]
    assert [event["seq"] for event in rules.after(FEED, "2026-11-03T01:59:59Z")] == [4, 5, 6, 7, 8, 9, 10]
    assert rules.after(FEED, "2026-11-06T11:00:00Z") == []


def test_about_reads_the_teams_of_each_kind_of_event() -> None:
    assert rules.about(FEED[0], [HER]) and rules.about(FEED[0], [LYNX]) and not rules.about(FEED[0], [OTT])
    assert rules.about(FEED[1], [LYNX]) and not rules.about(FEED[1], [HER])
    assert rules.about(FEED[2], [OTT]) and rules.about(FEED[2], [LYNX])


def test_the_brief_keeps_only_the_latest_word_on_each_game_and_player() -> None:
    found = rules.brief(FEED, [LYNX, HER], "2026-11-01T00:00:00Z")
    assert [(entry["game"], entry["home_score"], entry["away_score"], entry["at"]) for entry in found["finals"]] == [
        ("g01", 99, 92, "2026-11-01T02:00:00Z"),
        ("g03", 90, 89, "2026-11-03T02:10:00Z"),
        ("g02", 100, 95, "2026-11-05T02:00:00Z"),
    ]
    assert [(entry["game"], entry["status"], entry["new_date"]) for entry in found["schedule_changes"]] == [("g04", "postponed", None)]
    assert found["availability"] == [{"player": "Mara Okafor", "team": LYNX, "status": "out", "at": "2026-11-03T15:00:00Z"}]
    assert found["unchanged"] is False


def test_a_schedule_change_is_news_until_a_later_final_settles_the_game() -> None:
    before_the_game = rules.brief(FEED, [OTT], "2026-11-01T00:00:00Z")
    assert [(entry["game"], entry["status"], entry["new_date"]) for entry in before_the_game["schedule_changes"]] == []
    assert [entry["game"] for entry in before_the_game["finals"]] == ["g02"]
    feed_without_the_final = [event for event in FEED if event["seq"] != 8]
    found = rules.brief(feed_without_the_final, [OTT], "2026-11-01T00:00:00Z")
    assert [(entry["game"], entry["status"], entry["new_date"], entry["at"]) for entry in found["schedule_changes"]] == [
        ("g02", "rescheduled", "2026-11-05", "2026-11-03T12:00:00Z")
    ]
    assert found["finals"] == [] and found["unchanged"] is False


def test_nothing_after_the_visit_means_unchanged() -> None:
    assert rules.brief(FEED, [LYNX], "2026-11-06T11:00:00Z") == {"finals": [], "schedule_changes": [], "availability": [], "unchanged": True}
    assert rules.brief(FEED, ["Ridge Wolves"], "2026-11-01T00:00:00Z")["unchanged"] is True


def test_feed_problem_names_what_is_wrong() -> None:
    assert rules.feed_problem("feed-z", []) == "'feed-z' is not a bundled feed"
    assert rules.feed_problem("feed-a", []) == "the feed holds no event"
    assert rules.feed_problem("feed-a", FEED[1:]) == "the events are not numbered 1, 2, ... in feed order"
    assert rules.feed_problem("feed-a", [{**FEED[0], "home_score": 92}]) == "event 1 is a final with no winner"
    assert rules.feed_problem("feed-a", [{**FEED[1], "seq": 1}, {**FEED[0], "seq": 2}]) == "the events are not in time order"
    assert rules.feed_problem("feed-a", FEED).startswith("the events are not the bundled feed feed-a: sha256 ")
