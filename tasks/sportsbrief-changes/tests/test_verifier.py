"""The brief-changes verdict: a gold run holds every constraint on every case, and each of the 11 constraints
fails on its own case with its own message; plus the per-call checks."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import ChangesInput, ChangesOutput, EventsInput, EventsOutput, PinChangesOutput
from plugin.changes import expected_output, list_events, pin_changes, receipt_path
from verifier.task import TEXT

LYNX, OTT, FOX, WOLF, HER, BIS = "Harbor Lynx", "Delta Otters", "Summit Foxes", "Ridge Wolves", "Bayou Herons", "Prairie Bison"


class Run:
    """A brief-changes run: the answer key pinned, list_events called in the workspace (its receipt
    written), and the correct submission ready to be judged or broken."""

    def __init__(self, workspace: Path, feed: str = "feed-a", teams: list[str] | None = None, since: str = "2026-11-03T00:00:00Z", read: bool = True) -> None:
        self.workspace = workspace
        self.task = {"feed": feed, "teams": [LYNX, OTT] if teams is None else teams, "since": since}
        self.given = build_output(self.task, ChangesInput)
        self.pin = plain_output(pin_changes(self.given, workspace / "scratch"))
        if read:
            self.listed = plain_output(list_events(build_output({"feed": feed, "since": since}, EventsInput), workspace))
        self.gold = plain_output(expected_output(self.given))

    def verdict(self, submission: dict | None = None, pin: dict | None = None, reference: bool = True) -> dict:
        submission = self.gold if submission is None else submission
        pinned = None if not reference else build_output(self.pin if pin is None else pin, PinChangesOutput)
        return verifier.verify_task("brief-changes", self.given, build_output(submission, ChangesOutput), pinned, str(self.workspace))

    def bent(self, **changes) -> dict:
        return {**copy.deepcopy(self.gold), **changes}


def failed(found: dict) -> list[str]:
    return [check["id"] for check in found["details"]["constraints"] if check["ok"] is False]


def unchecked(found: dict) -> list[str]:
    return [check["id"] for check in found["details"]["constraints"] if check["ok"] is None]


CASES = [
    ("feed-a", [LYNX, OTT], "2026-11-03T00:00:00Z"),
    ("feed-a", [LYNX, OTT], "2026-11-02T23:59:59Z"),
    ("feed-a", [FOX], "2026-11-01T00:00:00Z"),
    ("feed-a", [WOLF], "2026-11-08T13:00:00Z"),
    ("feed-a", [LYNX, OTT, FOX, HER], "2026-10-01T00:00:00Z"),
    ("feed-a", [BIS], "2026-11-07T02:40:00Z"),
    ("feed-b", [FOX, LYNX], "2026-11-10T00:00:00Z"),
    ("feed-b", [HER], "2026-11-11T02:40:00Z"),
    ("feed-b", [WOLF], "2026-11-14T13:00:00Z"),
]


@pytest.mark.parametrize(("feed", "teams", "since"), CASES)
def test_a_gold_run_holds_every_constraint(tmp_path: Path, feed: str, teams: list[str], since: str) -> None:
    run = Run(tmp_path, feed, teams, since)
    found = run.verdict()
    assert found["valid"], found["message"]
    assert found["score"] == 1.0 and found["message"].startswith("All 11 checks hold")
    assert [check["ok"] for check in found["details"]["constraints"]] == [True] * 11
    assert [check["id"] for check in found["details"]["constraints"]] == list(TEXT)
    assert found["details"]["f1"] == {"finals": 1.0, "schedule_changes": 1.0, "availability": 1.0, "pooled": 1.0}
    assert len(json.dumps(found)) < 8000, "the verdict lands in the chat's context: keep it small"


def test_an_unchanged_brief_is_valid_only_with_its_flag(tmp_path: Path) -> None:
    run = Run(tmp_path, "feed-a", [WOLF], "2026-11-08T13:00:00Z")
    assert run.gold["unchanged"] is True and run.verdict()["valid"]
    found = run.verdict(run.bent(unchanged=False))
    assert failed(found) == ["unchanged-flag"] and "unchanged is false, but the lists are empty." in found["message"]


def test_no_answer_key_fails_first_and_scores_zero(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(reference=False)
    assert not found["valid"] and found["score"] == 0.0
    assert failed(found) == ["answer-key"] and "pin_changes was not run" in found["message"]
    assert unchecked(found) == list(TEXT)[1:]


def test_an_answer_key_for_other_teams_fails_answer_key(tmp_path: Path) -> None:
    run = Run(tmp_path)
    other = plain_output(pin_changes(build_output({**run.task, "teams": [OTT, LYNX]}, ChangesInput), tmp_path / "other"))
    found = run.verdict(pin=other)
    assert failed(found) == ["answer-key"] and found["score"] == 0.0 and "another task" in found["message"]


def test_a_tampered_pinned_event_fails_answer_key_data(tmp_path: Path) -> None:
    run = Run(tmp_path)
    pin = copy.deepcopy(run.pin)
    pin["events"][11]["away_score"] = 96
    found = run.verdict(pin=pin)
    assert failed(found) == ["answer-key-data"] and found["score"] == 0.0
    assert "The pinned events are not the bundled feed-a: the events are not the bundled feed feed-a: sha256" in found["message"]
    assert unchecked(found) == list(TEXT)[2:]
    pin = copy.deepcopy(run.pin)
    pin["finals"] = pin["finals"][1:]
    assert "not what the rules give" in run.verdict(pin=pin)["message"]


def test_a_submission_with_the_teams_in_another_order_fails_task_echo(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(teams=[OTT, LYNX]))
    assert failed(found) == ["task-echo"] and found["score"] == 0.0
    assert found["message"].startswith("task-echo: The submission is for {'feed': 'feed-a', 'teams': ['Delta Otters', 'Harbor Lynx']")


def test_submitting_without_calling_list_events_fails_agent_read(tmp_path: Path) -> None:
    run = Run(tmp_path, read=False)
    found = run.verdict()
    assert failed(found) == ["agent-read"] and found["score"] == 0.0
    assert "agent-read: No readable receipt at changes/feed-a-20261103T000000Z.json: list_events was not called" in found["message"]
    assert [check["ok"] for check in found["details"]["constraints"]][4:] == [True] * 7, "the brief itself is still judged"
    list_events(build_output({"feed": "feed-a", "since": "2026-11-02T23:59:59Z"}, EventsInput), tmp_path)
    assert failed(run.verdict()) == ["agent-read"], "a receipt for another since does not count"


def test_a_receipt_altered_after_list_events_fails_agent_read(tmp_path: Path) -> None:
    run = Run(tmp_path)
    path = receipt_path(tmp_path, "feed-a", "2026-11-03T00:00:00Z")
    receipt = json.loads(path.read_text())
    receipt["events"][11]["away_score"] = 96
    path.write_text(json.dumps(receipt))
    found = run.verdict()
    assert failed(found) == ["agent-read"] and "was altered after list_events" in found["message"]
    path.write_text("not json at all")
    assert "No readable receipt" in run.verdict()["message"]
    path.write_text("[" * 50000 + "]" * 50000)  # nested past the decoder's depth: not JSON the verifier can read
    assert "No readable receipt" in run.verdict()["message"]
    path.write_text(json.dumps({**receipt, "written_at": "2026-11-03T00:00:00"}))
    assert "the receipt's written_at is not a UTC time" in run.verdict()["message"]


def test_a_receipt_left_by_an_earlier_run_fails_agent_read(tmp_path: Path) -> None:
    run = Run(tmp_path)
    path = receipt_path(tmp_path, "feed-a", "2026-11-03T00:00:00Z")
    receipt = json.loads(path.read_text())
    receipt["written_at"] = "2026-10-01T00:00:00Z"  # before this task's answer key was pinned
    path.write_text(json.dumps(receipt))
    found = run.verdict()
    assert failed(found) == ["agent-read"] and found["score"] == 0.0
    assert "was written at 2026-10-01T00:00:00Z, before the answer key was pinned at" in found["message"] and "Call list_events in this run." in found["message"]
    pin = copy.deepcopy(run.pin)
    pin["pinned_at"] = "soon"
    found = run.verdict(pin=pin)
    assert failed(found) == ["answer-key-data"] and "The pinned time is not a UTC time" in found["message"]


def test_a_game_or_player_listed_twice_fails_well_formed_and_stops_the_judgement(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(finals=[run.gold["finals"][0], *run.gold["finals"]]))
    assert failed(found) == ["well-formed"] and found["score"] == 0.0
    assert "well-formed: The brief is malformed: g28 is listed more than once under finals." == found["message"]
    assert unchecked(found) == list(TEXT)[5:]
    found = run.verdict(run.bent(availability=[run.gold["availability"][0], *run.gold["availability"]]))
    assert "Mara Okafor is listed more than once under availability" in found["message"]


def test_an_unknown_game_or_player_is_a_wrong_entry_not_a_malformed_brief(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(finals=[*run.gold["finals"], {**run.gold["finals"][0], "game": "g99"}]))
    assert failed(found) == ["no-extra-finals"] and 0 < found["score"] < 1
    assert "no-extra-finals: g99 is listed as a final but is not news: the feed has no final for g99." == found["message"]
    found = run.verdict(run.bent(availability=[*run.gold["availability"], {**run.gold["availability"][0], "player": "Nobody Here"}]))
    assert failed(found) == ["availability-exact"] and "Nobody Here is not in the feed" in found["message"]
    assert found["score"] == pytest.approx(2 * 1 * (9 / 10) / (1 + 9 / 10)), "nine right entries of ten given, nine expected"


def test_a_missing_final_fails_finals_complete(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(finals=[entry for entry in run.gold["finals"] if entry["game"] != "g27"]))
    assert failed(found) == ["finals-complete"]
    assert "finals-complete: g27 (Delta Otters 100, Lakeside Cranes 94, final at 2026-11-06T02:00:00Z) is not listed." == found["message"]
    assert found["score"] == pytest.approx(2 * 1 * (8 / 9) / (1 + 8 / 9)), "eight of the nine pooled entries given, all right"
    assert found["details"]["f1"]["finals"] == pytest.approx(2 * 1 * (5 / 6) / (1 + 5 / 6))


def test_an_extra_final_fails_no_extra_finals_and_says_why(tmp_path: Path) -> None:
    run = Run(tmp_path)
    foxes = {"game": "g25", "home": FOX, "away": WOLF, "home_score": 87, "away_score": 83, "at": "2026-11-03T02:00:00Z"}
    found = run.verdict(run.bent(finals=[foxes, *run.gold["finals"]]))
    assert failed(found) == ["no-extra-finals"]
    assert "no-extra-finals: g25 is listed as a final but is not news: g25 is between Summit Foxes and Ridge Wolves, neither of them followed." == found["message"]
    early = {"game": "g21", "home": LYNX, "away": "Canyon Hawks", "home_score": 99, "away_score": 92, "at": "2026-11-01T02:05:00Z"}
    found = run.verdict(run.bent(finals=[early, *run.gold["finals"]]))
    assert "g21's final was published at 2026-11-01T02:05:00Z, not after the visit at 2026-11-03T00:00:00Z" in found["message"]


def test_the_first_of_two_finals_fails_finals_exact(tmp_path: Path) -> None:
    run = Run(tmp_path)
    finals = copy.deepcopy(run.gold["finals"])
    finals[0] = {**finals[0], "away_score": 96, "at": "2026-11-03T02:45:00Z"}
    found = run.verdict(run.bent(finals=finals))
    assert failed(found) == ["finals-exact"]
    assert found["message"] == (
        "finals-exact: g28 is listed as Prairie Bison 98, Harbor Lynx 96 at 2026-11-03T02:45:00Z, but the feed's latest final for it "
        "(event 2026-11-03T03:05:00Z) says Prairie Bison 98, Harby Lynx 95; an earlier final was corrected 1 time.".replace("Harby", "Harbor")
    )
    found = run.verdict(run.bent(finals=list(reversed(run.gold["finals"]))))
    assert failed(found) == ["finals-exact"] and "not in order of time, then game" in found["message"]


def test_a_superseded_or_missing_schedule_change_fails_schedule_exact(tmp_path: Path) -> None:
    run = Run(tmp_path)
    stale = {"game": "g27", "home": OTT, "away": "Lakeside Cranes", "status": "rescheduled", "new_date": "2026-11-06", "at": "2026-11-03T18:00:00Z"}
    found = run.verdict(run.bent(schedule_changes=[stale, *run.gold["schedule_changes"]]))
    assert failed(found) == ["schedule-exact"]
    assert "schedule-exact: g27 is listed as a schedule change, but its final at 2026-11-06T02:00:00Z came later and settles it." == found["message"]
    found = run.verdict(run.bent(schedule_changes=[]))
    assert "g35 (Summit Foxes v Delta Otters) was postponed at 2026-11-07T20:00:00Z and has no later final: list it." in found["message"]
    wrong = [{**run.gold["schedule_changes"][0], "status": "rescheduled", "new_date": "2026-11-09"}]
    found = run.verdict(run.bent(schedule_changes=wrong))
    assert "g35 is listed as rescheduled with new_date 2026-11-09, but its latest schedule event says postponed with new_date None" in found["message"]
    assert found["score"] == pytest.approx(8 / 9), "eight of nine pooled entries right, nine given"
    assert found["details"]["f1"]["schedule_changes"] == 0.0


def test_a_stale_extra_or_missing_availability_fails_availability_exact(tmp_path: Path) -> None:
    run = Run(tmp_path)
    stale = [{**run.gold["availability"][0], "status": "questionable", "at": "2026-11-04T20:00:00Z"}, run.gold["availability"][1]]
    found = run.verdict(run.bent(availability=stale))
    assert failed(found) == ["availability-exact"]
    assert "availability-exact: Mara Okafor is listed questionable at 2026-11-04T20:00:00Z, but the latest of the 2 updates after the visit, at 2026-11-07T14:00:00Z, says available." == found["message"]
    teo = {"player": "Teo Lindqvist", "team": FOX, "status": "probable", "at": "2026-11-04T12:00:00Z"}
    found = run.verdict(run.bent(availability=[run.gold["availability"][0], run.gold["availability"][1], teo]))
    assert "Teo Lindqvist plays for Summit Foxes, which is not followed." in found["message"]
    priya = {"player": "Priya Castellanos", "team": OTT, "status": "questionable", "at": "2026-11-03T00:00:00Z"}
    found = run.verdict(run.bent(availability=[run.gold["availability"][0], priya, run.gold["availability"][1]]))
    assert "Priya Castellanos's last status was published at 2026-11-03T00:00:00Z, not after the visit at 2026-11-03T00:00:00Z." in found["message"]
    found = run.verdict(run.bent(availability=run.gold["availability"][:1]))
    assert "Rosa Quintero (Delta Otters) was listed available at 2026-11-06T15:00:00Z, after the visit: include it." in found["message"]
    found = run.verdict(run.bent(availability=list(reversed(run.gold["availability"]))))
    assert "not in order of player name" in found["message"]


def test_the_wrong_unchanged_flag_fails_unchanged_flag(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(unchanged=True))
    assert failed(found) == ["unchanged-flag"] and "unchanged is true, but the lists are not empty." in found["message"]


def test_an_empty_brief_for_a_busy_week_scores_low_but_not_zero(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(finals=[], schedule_changes=[], availability=[], unchanged=True))
    assert failed(found) == ["finals-complete", "schedule-exact", "availability-exact"]
    assert found["score"] == 0.0 and found["message"].endswith("(+2 more)")


def test_every_constraint_entry_has_the_same_keys_and_is_json(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.verdict(run.bent(finals=list(reversed(run.gold["finals"])), unchanged=True))
    for check in found["details"]["constraints"]:
        assert list(check) == ["id", "constraint", "ok", "expected", "actual", "message"]
        assert check["ok"] in (True, False, None)
    json.dumps(found)


# Every tool call is checked too.
def test_verify_input_refuses_a_bad_since_or_team_list() -> None:
    assert verifier.verify_input("list_events", build_output({"feed": "feed-a", "since": "2026-11-03"}, EventsInput))["valid"] is False
    assert verifier.verify_input("list_events", build_output({"feed": "feed-a", "since": "2026-11-03T00:00:00Z"}, EventsInput))["valid"] is True
    bad = build_output({"feed": "feed-a", "teams": [LYNX, LYNX], "since": "2026-11-03T00:00:00Z"}, ChangesInput)
    assert "names a team twice" in verifier.verify_input("pin_changes", bad)["message"]
    bad = build_output({"feed": "feed-a", "teams": [LYNX, OTT, FOX, HER, WOLF], "since": "2026-11-03T00:00:00Z"}, ChangesInput)
    assert "1 to 4 teams, not 5" in verifier.verify_input("pin_changes", bad)["message"]
    assert verifier.verify_input("pin_changes", build_output({"feed": "feed-a", "teams": [LYNX], "since": "2026-11-03T00:00:00Z"}, ChangesInput))["valid"]


def test_verify_output_holds_each_tool_to_the_rules(tmp_path: Path) -> None:
    given = build_output({"feed": "feed-b", "since": "2026-11-11T00:00:00Z"}, EventsInput)
    listed = build_output(plain_output(list_events(given, tmp_path)), EventsOutput)
    assert verifier.verify_output("list_events", given, listed, str(tmp_path))["valid"] is True
    assert verifier.verify_task("list-events", given, listed, None, str(tmp_path))["valid"] is True
    bent = plain_output(listed)
    bent["events"] = bent["events"][1:]
    assert "not the receipt's events published strictly after since" in verifier.verify_output("list_events", given, build_output(bent, EventsOutput), str(tmp_path))["message"]
    assert "no readable receipt" in verifier.verify_output("list_events", given, listed, str(tmp_path / "elsewhere"))["message"]

    task = build_output({"feed": "feed-b", "teams": [FOX, LYNX], "since": "2026-11-10T00:00:00Z"}, ChangesInput)
    pinned = build_output(plain_output(pin_changes(task, tmp_path)), PinChangesOutput)
    assert verifier.verify_output("pin_changes", task, pinned, str(tmp_path))["valid"] is True
    bent = plain_output(pinned)
    bent["unchanged"] = True
    assert verifier.verify_output("pin_changes", task, build_output(bent, PinChangesOutput), str(tmp_path))["valid"] is False
