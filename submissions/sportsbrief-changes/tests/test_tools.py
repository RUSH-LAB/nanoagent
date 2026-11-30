"""The tools: the events after a time and their receipt, and the answer key, built into their contract classes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

from contract import ChangesInput, EventsInput, EventsOutput, Feed, Kind, PinChangesOutput, PlayerStatus, Team
from plugin import rules
from plugin.changes import list_events, pin_changes, receipt_path

TASK = {"feed": "feed-a", "teams": ["Harbor Lynx", "Delta Otters"], "since": "2026-11-03T00:00:00Z"}


def test_list_events_gives_the_events_after_since_and_writes_its_receipt(tmp_path: Path) -> None:
    listed = list_events(build_output({"feed": "feed-a", "since": "2026-11-03T00:00:00Z"}, EventsInput), tmp_path)
    build_output(plain_output(listed), EventsOutput)
    assert listed.feed is Feed.FEED_A and [event.seq for event in listed.events] == list(range(9, 29))
    assert listed.events[0].kind is Kind.FINAL and listed.events[0].home is Team.SUMMIT_FOXES and listed.events[0].status is None
    assert listed.events[-1].kind is Kind.AVAILABILITY and listed.events[-1].status is PlayerStatus.OUT and listed.events[-1].game is None
    receipt = json.loads(receipt_path(tmp_path, "feed-a", "2026-11-03T00:00:00Z").read_text())
    assert receipt["feed"] == "feed-a" and receipt["since"] == "2026-11-03T00:00:00Z"
    assert len(receipt["events"]) == 28, "the receipt holds the whole feed, so the verifier can check its hash"
    assert receipt["feed_sha256"] == listed.feed_sha256 == rules.sha256(receipt["events"]) == rules.DATA_SHA256["feed-a"]
    assert receipt_path(tmp_path, "feed-a", "2026-11-03T00:00:00Z").name == "feed-a-20261103T000000Z.json"


def test_pin_changes_gives_the_rules_brief(tmp_path: Path) -> None:
    pinned = pin_changes(build_output(TASK, ChangesInput), tmp_path)
    build_output(plain_output(pinned), PinChangesOutput)
    assert len(pinned.events) == 28 and pinned.feed_sha256 == rules.DATA_SHA256["feed-a"]
    assert [entry.game for entry in pinned.finals] == ["g28", "g29", "g30", "g27", "g33", "g34"]
    assert pinned.finals[0].away_score == 95 and pinned.schedule_changes[0].game == "g35" and pinned.schedule_changes[0].new_date is None
    assert [(entry.player, entry.status) for entry in pinned.availability] == [("Mara Okafor", PlayerStatus.AVAILABLE), ("Rosa Quintero", PlayerStatus.AVAILABLE)]
    assert pinned.unchanged is False and pinned.teams == [Team.HARBOR_LYNX, Team.DELTA_OTTERS]
    assert not list(tmp_path.iterdir()), "the answer key writes nothing"


@pytest.mark.parametrize("since", ["2026-11-03", "2026-11-03T00:00:00", "2026-02-30T00:00:00Z", "2026-11-03T25:00:00Z"])
def test_a_since_that_is_not_a_utc_time_is_refused(tmp_path: Path, since: str) -> None:
    with pytest.raises(ValueError, match="since"):
        list_events(build_output({"feed": "feed-a", "since": since}, EventsInput), tmp_path)
    with pytest.raises(ValueError, match="since"):
        pin_changes(build_output({**TASK, "since": since}, ChangesInput), tmp_path)


def test_too_many_or_repeated_teams_are_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="teams must name 1 to 4 teams, not 0"):
        pin_changes(build_output({**TASK, "teams": []}, ChangesInput), tmp_path)
    with pytest.raises(ValueError, match="teams names a team twice"):
        pin_changes(build_output({**TASK, "teams": ["Harbor Lynx", "Harbor Lynx"]}, ChangesInput), tmp_path)
    with pytest.raises(ValueError, match="not a valid Team"):
        build_output({**TASK, "teams": ["Houston Rockets"]}, ChangesInput)
