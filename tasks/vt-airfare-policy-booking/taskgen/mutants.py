"""Checks that every plausible mistake changes some case's answer: each mistake is a change to the student's rules,
run on the student's fixtures for the five cases' scenarios. Run from the worktree: uv run python mutants.py"""

import importlib
import sys
from pathlib import Path

SUB = Path.cwd() / "submissions/vt-airfare-policy-booking"
DATA = SUB / "src/plugin/data"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
rules = importlib.import_module("plugin.rules")
from plugin.world import itinerary_segments, load_scenario, load_world  # noqa: E402

SCENARIOS = ["tokyo-meeting", "munich-workshop", "frankfurt-collaborator", "san-diego-educator",
             "dublin-manuscript-study"]
world = load_world(DATA)


def answer():
    return [tuple(sorted((k, str(v)) for k, v in rules.oracle(world, load_scenario(DATA, s)).items()))
            for s in SCENARIOS]


right = answer()
MISTAKES = {
    "any airport allowed, ATL and BWI included": ("LISTED_AIRPORTS", (*rules.LISTED_AIRPORTS, "ATL", "BWI")),
    "exactly 8 hours counted as over 8": ("PREMIUM_ECONOMY_OVER", 479),
    "business on any flight over 10 hours, meeting or not": ("meeting_in_window", lambda arrive, meeting: True),
    "a meeting more than 3 hours after landing still allowing business": ("MEETING_WINDOW", 10_000),
    "Fly America read by the operating carrier": ("fly_america_ok", lambda w, i: all(
        w["carriers"][s["operating_carrier"]]["us_flag_carrier"] for s in itinerary_segments(w, i))),
    "Fly America ignored": ("fly_america_applies", lambda w, s: False),
    "booked however far ahead": ("needs_exception", lambda s: False),
    "the full fare reimbursed despite personal days": ("reimbursable_cents", lambda s, fare: fare),
    "legs added together for the cabin": ("entitled_cabin", None),
}
original_entitled = rules.entitled_cabin
for mistake, (name, value) in MISTAKES.items():
    saved = getattr(rules, name)
    if name == "entitled_cabin":
        def combined(world_, scenario, itinerary):
            segments = itinerary_segments(world_, itinerary)
            return rules.lower_cabin(scenario["requested_cabin"], original_entitled(
                rules.is_international(world_, scenario), sum(s["in_air_minutes"] for s in segments),
                rules.meeting_in_window(segments[-1]["arrive_utc"], scenario["meeting_start_utc"])))
        name, saved, value = "itinerary_cabin", rules.itinerary_cabin, combined
    setattr(rules, name, value)
    caught = [s for s, got, want in zip(SCENARIOS, answer(), right) if got != want]
    setattr(rules, name, saved)
    print(f"{mistake}: {caught}")
    assert caught, mistake
print("every mistake changes some case's answer")
