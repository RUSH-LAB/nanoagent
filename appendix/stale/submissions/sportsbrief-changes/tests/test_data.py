"""The bundled feeds: well formed, hashed as the rules record, and holding the cases the task is about."""

from __future__ import annotations

import pytest

from plugin import rules
from plugin.data import FEEDS

LYNX, OTT, FOX, WOLF, HER = "Harbor Lynx", "Delta Otters", "Summit Foxes", "Ridge Wolves", "Bayou Herons"


@pytest.mark.parametrize("name", sorted(FEEDS))
def test_each_feed_is_well_formed_and_matches_its_recorded_hash(name: str) -> None:
    assert rules.feed_problem(name, FEEDS[name]) is None
    assert rules.sha256(FEEDS[name]) == rules.DATA_SHA256[name]
    assert set(rules.DATA_SHA256) == set(FEEDS)


def test_feed_a_for_the_lynx_and_otters_since_november_3() -> None:
    found = rules.brief(FEEDS["feed-a"], [LYNX, OTT], "2026-11-03T00:00:00Z")
    assert [(entry["game"], entry["home_score"], entry["away_score"]) for entry in found["finals"]] == [
        ("g28", 98, 95),  # the corrected score, not the first final's 98-96
        ("g29", 103, 97),
        ("g30", 95, 90),
        ("g27", 100, 94),  # postponed, rescheduled, then played: a final, not a schedule change
        ("g33", 102, 98),  # postponed, then played
        ("g34", 94, 90),
    ]
    assert [(entry["game"], entry["status"], entry["new_date"]) for entry in found["schedule_changes"]] == [("g35", "postponed", None)]
    assert [(entry["player"], entry["status"], entry["at"]) for entry in found["availability"]] == [
        ("Mara Okafor", "available", "2026-11-07T14:00:00Z"),  # out, then questionable, then available
        ("Rosa Quintero", "available", "2026-11-06T15:00:00Z"),
    ]
    assert found["unchanged"] is False


def test_an_event_at_exactly_the_visit_time_is_not_news() -> None:
    at_midnight = rules.brief(FEEDS["feed-a"], [LYNX, OTT], "2026-11-03T00:00:00Z")
    a_second_earlier = rules.brief(FEEDS["feed-a"], [LYNX, OTT], "2026-11-02T23:59:59Z")
    assert [entry["player"] for entry in at_midnight["availability"]] == ["Mara Okafor", "Rosa Quintero"]
    assert [entry["player"] for entry in a_second_earlier["availability"]] == ["Mara Okafor", "Priya Castellanos", "Rosa Quintero"]
    assert a_second_earlier["finals"] == at_midnight["finals"]


def test_feed_a_for_a_team_nobody_plays_after_the_visit_is_unchanged() -> None:
    assert rules.brief(FEEDS["feed-a"], [WOLF], "2026-11-08T13:00:00Z") == {"finals": [], "schedule_changes": [], "availability": [], "unchanged": True}
    assert [entry["game"] for entry in rules.brief(FEEDS["feed-a"], [WOLF], "2026-11-08T11:59:59Z")["schedule_changes"]] == ["g36"]


def test_feed_b_holds_a_rescheduling_that_stands_and_a_correction_after_the_visit() -> None:
    found = rules.brief(FEEDS["feed-b"], [FOX, LYNX], "2026-11-10T00:00:00Z")
    assert [entry["game"] for entry in found["finals"]] == ["g41", "g48"]
    assert [(entry["game"], entry["status"], entry["new_date"]) for entry in found["schedule_changes"]] == [("g45", "rescheduled", "2026-11-20")]
    assert [(entry["player"], entry["status"]) for entry in found["availability"]] == [("Teo Lindqvist", "out")]
    herons = rules.brief(FEEDS["feed-b"], [HER], "2026-11-11T02:40:00Z")
    assert [(entry["game"], entry["away_score"], entry["at"]) for entry in herons["finals"]] == [("g44", 102, "2026-11-11T03:00:00Z")]
