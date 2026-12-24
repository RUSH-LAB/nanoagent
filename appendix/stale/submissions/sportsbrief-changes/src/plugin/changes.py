"""The tools: the answer key (pin_changes) and the events the agent briefs from (list_events), each a
function of the bundled data and the rules."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from contract import (
    Availability,
    ChangesInput,
    ChangesOutput,
    Event,
    EventsInput,
    EventsOutput,
    Final,
    Kind,
    PinChangesOutput,
    PlayerStatus,
    ScheduleChange,
    ScheduleStatus,
    Team,
)
from plugin import rules
from plugin.data import FEEDS


def feed(name: str) -> list[dict]:
    """The bundled feed ``name``, checked against its recorded hash."""
    events = [dict(event) for event in FEEDS[name]]
    problem = rules.feed_problem(name, events)
    if problem:
        raise ValueError(f"feed {name}: {problem}")
    return events


def check_since(since: str) -> None:
    problem = rules.stamp_problem(since)
    if problem:
        raise ValueError(f"since: {problem}")


def receipt_path(workspace: Path, name: str, since: str) -> Path:
    return workspace / rules.RECEIPTS / rules.receipt_name(name, since)


def now() -> str:
    """The clock, a UTC time YYYY-MM-DDTHH:MM:SSZ: the answer key records when it was pinned and a receipt when it was
    written, so the verifier can tell a receipt of this run from one an earlier run left in the workspace."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def as_team(name: str | None) -> Team | None:
    return None if name is None else Team(name)


def as_event(event: dict) -> Event:
    return Event(
        seq=event["seq"],
        at=event["at"],
        kind=Kind(event["kind"]),
        game=event["game"],
        home=as_team(event["home"]),
        away=as_team(event["away"]),
        home_score=event["home_score"],
        away_score=event["away_score"],
        new_date=event["new_date"],
        player=event["player"],
        team=as_team(event["team"]),
        status=None if event["status"] is None else PlayerStatus(event["status"]),
    )


def as_brief(found: dict) -> dict:
    return {
        "finals": [Final(**{**entry, "home": Team(entry["home"]), "away": Team(entry["away"])}) for entry in found["finals"]],
        "schedule_changes": [
            ScheduleChange(**{**entry, "home": Team(entry["home"]), "away": Team(entry["away"]), "status": ScheduleStatus(entry["status"])})
            for entry in found["schedule_changes"]
        ],
        "availability": [
            Availability(**{**entry, "team": Team(entry["team"]), "status": PlayerStatus(entry["status"])}) for entry in found["availability"]
        ],
        "unchanged": found["unchanged"],
    }


def list_events(given: EventsInput, workspace: Path) -> EventsOutput:
    """Every event after since, about any team, with a receipt of the whole feed it read under the workspace."""
    check_since(given.since)
    events = feed(given.feed.value)
    digest = rules.sha256(events)
    receipt = {"feed": given.feed.value, "since": given.since, "feed_sha256": digest, "events": events, "written_at": now()}
    path = receipt_path(workspace, given.feed.value, given.since)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(rules.canonical(receipt) + "\n", encoding="utf-8")
    return EventsOutput(
        feed=given.feed,
        since=given.since,
        feed_sha256=digest,
        events=[as_event(event) for event in rules.after(events, given.since)],
    )


def pin_changes(given: ChangesInput, workspace: Path) -> PinChangesOutput:
    """The answer key: the whole feed and the brief the rules give for the teams after since."""
    check_since(given.since)
    teams = [team.value for team in given.teams]
    problem = rules.teams_problem(teams)
    if problem:
        raise ValueError(problem)
    events = feed(given.feed.value)
    return PinChangesOutput(
        feed=given.feed,
        teams=list(given.teams),
        since=given.since,
        pinned_at=now(),
        feed_sha256=rules.sha256(events),
        events=[as_event(event) for event in events],
        **as_brief(rules.brief(events, teams, given.since)),
    )


def expected_output(given: ChangesInput) -> ChangesOutput:
    """What a correct brief-changes submission is: the rules applied to the feed (used by tests)."""
    pinned = pin_changes(given, Path("."))
    return ChangesOutput(
        feed=pinned.feed,
        teams=pinned.teams,
        since=pinned.since,
        finals=pinned.finals,
        schedule_changes=pinned.schedule_changes,
        availability=pinned.availability,
        unchanged=pinned.unchanged,
    )
