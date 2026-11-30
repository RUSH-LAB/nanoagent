"""The oracle's rules at every threshold, exactly at the limit and one unit past it, plus the tie-breaks
and the cross-policy sanity row for VT, on small synthetic worlds."""

import pytest
from helpers import itinerary_of

from plugin.fixtures import scenario as bundled_scenario
from plugin.fixtures import world as bundled_world
from plugin.rules import (
    ADVANCE_DAYS,
    entitled_cabin,
    fly_america_applies,
    fly_america_ok,
    itinerary_cabin,
    meeting_in_window,
    needs_exception,
    ranking,
)
from plugin.tools_dev.worldgen import itinerary, segment
from plugin.world import day_number, days_between, lower_cabin, utc_minutes

AIRPORTS = {
    "IAD": {"code": "IAD", "continental_us": True, "timezone": "America/New_York"},
    "SEA": {"code": "SEA", "continental_us": True, "timezone": "America/Los_Angeles"},
    "LHR": {"code": "LHR", "continental_us": False, "timezone": "Europe/London"},
    "NRT": {"code": "NRT", "continental_us": False, "timezone": "Asia/Tokyo"},
}
CARRIERS = {
    "UA": {"code": "UA", "name": "United Airlines", "us_flag_carrier": True, "codeshare_partners": []},
    "BA": {"code": "BA", "name": "British Airways", "us_flag_carrier": False, "codeshare_partners": ["UA"]},
    "QR": {"code": "QR", "name": "Qatar Airways", "us_flag_carrier": False, "codeshare_partners": []},
}


def world_of(*itineraries_spec):
    """A world with the given itineraries: each (id, [(flight, origin, destination, depart_local, minutes)], economy fare).
    A flight's marketing and operating carriers are read from its number, "UA 1" or "UA/BA 1" (UA sells, BA flies)."""
    segments, itineraries = {}, {}
    for itinerary_id, flights, economy in itineraries_spec:
        records = []
        for flight, origin, destination, depart, minutes in flights:
            marketing, _, operating = flight.split()[0].partition("/")
            operating = operating or marketing
            record = segment(AIRPORTS, f"S{len(segments) + 1}", flight, marketing, operating, origin, destination, depart, minutes)
            segments[record["segment_id"]] = record
            records.append(record)
        fares = {"economy": economy, "premium_economy": economy * 2, "business": economy * 5, "first": None}
        itineraries[itinerary_id] = itinerary(itinerary_id, records, fares)
    return {"airports": AIRPORTS, "carriers": CARRIERS, "segments": segments, "itineraries": itineraries, "travelers": {}}


def scenario(**facts):
    base = {
        "scenario": "synthetic",
        "booking_date": "2026-11-02",
        "destination": "NRT",
        "departure_date": "2026-12-01",
        "meeting_start_utc": None,
        "requested_cabin": "business",
        "funding": "non_federal",
        "personal_days": 0,
        "business_only_fare_cents": None,
        "checked_bags": 1,
        "requested_extras": [],
    }
    return {**base, **facts}


@pytest.mark.parametrize(
    ("minutes", "meeting_ok", "cabin"),
    [
        (479, True, "economy"),
        (480, True, "economy"),  # exactly 8 hours does not exceed 8
        (481, False, "premium_economy"),
        (485, False, "premium_economy"),
        (600, True, "premium_economy"),  # exactly 10 hours does not exceed 10
        (601, True, "business"),
        (601, False, "premium_economy"),  # a long flight without a meeting in the window
        (840, True, "business"),
    ],
)
def test_international_thresholds(minutes: int, meeting_ok: bool, cabin: str) -> None:
    assert entitled_cabin(True, minutes, meeting_ok) == cabin


def test_domestic_is_always_economy() -> None:
    assert entitled_cabin(False, 900, True) == "economy"


@pytest.mark.parametrize(
    ("meeting", "inside"),
    [
        ("2026-12-02T09:59Z", False),  # one minute before landing
        ("2026-12-02T10:00Z", True),  # at landing
        ("2026-12-02T13:00Z", True),  # exactly 180 minutes after
        ("2026-12-02T13:01Z", False),  # 181 minutes after
        (None, False),
    ],
)
def test_meeting_window(meeting, inside: bool) -> None:
    assert meeting_in_window("2026-12-02T10:00Z", meeting) is inside


@pytest.mark.parametrize(
    ("meeting", "inside"),
    [("2026-12-03T01:59Z", True), ("2026-12-03T02:00Z", True), ("2026-12-03T02:01Z", False), ("2026-12-02T22:59Z", False)],
)
def test_meeting_window_across_midnight_utc(meeting, inside: bool) -> None:
    # Landing at 23:00Z: the window runs to 02:00Z on the next calendar day.
    assert meeting_in_window("2026-12-02T23:00Z", meeting) is inside


def gap_and_cabin(scenario_id, first_flight):
    """(minutes from the itinerary's landing to the meeting, the cabin it allows) on the bundled fixtures."""
    world, facts = bundled_world(), bundled_scenario(scenario_id)
    record = world["itineraries"][itinerary_of(first_flight, facts["departure_date"])]
    arrive = world["segments"][record["segment_ids"][-1]]["arrive_utc"]
    return utc_minutes(facts["meeting_start_utc"]) - utc_minutes(arrive), itinerary_cabin(world, facts, record)


def test_a_meeting_before_landing_never_allows_business_on_the_bundled_fixtures() -> None:
    # tokyo-meeting: the SEA connection's 650-minute leg exceeds 600, but it lands 25 minutes after the meeting starts.
    assert gap_and_cabin("tokyo-meeting", "AA 1890") == (-25, "premium_economy")


def test_the_bundled_scenarios_straddle_the_meeting_window() -> None:
    # Agent-facing twins of the 180 and 181 rows above: seoul's UA 893 lands exactly 180 minutes before the
    # meeting and KE 94 one minute earlier (181); tokyo's Chicago connection lands 181 minutes before.
    assert gap_and_cabin("seoul-lab-visit", "UA 893") == (180, "business")
    assert gap_and_cabin("seoul-lab-visit", "KE 94") == (181, "premium_economy")
    assert gap_and_cabin("tokyo-meeting", "UA 1049") == (181, "premium_economy")
    assert gap_and_cabin("tokyo-meeting", "UA 803") == (120, "business")


def test_the_bundled_scenarios_straddle_the_eight_hour_and_ninety_day_lines() -> None:
    world = bundled_world()
    munich, paris = bundled_scenario("munich-workshop"), bundled_scenario("paris-colloquium")
    nonstop_480 = world["itineraries"][itinerary_of("UA 106", munich["departure_date"])]
    nonstop_481 = world["itineraries"][itinerary_of("UA 915", paris["departure_date"])]
    assert (nonstop_480["longest_segment_minutes"], itinerary_cabin(world, munich, nonstop_480)) == (480, "economy")
    assert (nonstop_481["longest_segment_minutes"], itinerary_cabin(world, paris, nonstop_481)) == (481, "premium_economy")
    lisbon, dublin = bundled_scenario("lisbon-field-school"), bundled_scenario("dublin-manuscript-study")
    assert (days_between(lisbon["booking_date"], lisbon["departure_date"]), needs_exception(lisbon)) == (90, False)
    assert (days_between(dublin["booking_date"], dublin["departure_date"]), needs_exception(dublin)) == (91, True)


@pytest.mark.parametrize(
    ("booking", "departure", "late"),
    [
        ("2026-11-02", "2027-01-31", False),  # exactly 90 days
        ("2026-11-02", "2027-02-01", True),  # 91
        ("2027-12-01", "2028-02-29", False),  # exactly 90 across a leap day
        ("2027-12-01", "2028-03-01", True),
        ("2026-11-02", "2026-11-02", False),  # same day
    ],
)
def test_booking_window_90_vs_91_days(booking: str, departure: str, late: bool) -> None:
    assert (days_between(booking, departure) > ADVANCE_DAYS) is late
    assert needs_exception(scenario(booking_date=booking, departure_date=departure)) is late


def test_fly_america_applies_only_to_federally_funded_international_trips() -> None:
    world = bundled_world()
    honolulu, austin = bundled_scenario("honolulu-presentation"), bundled_scenario("austin-conference")
    assert fly_america_applies(world, honolulu) is False  # non-federal
    assert fly_america_applies(world, {**honolulu, "funding": "federal_grant"}) is True  # Hawaii is outside the continental US
    assert fly_america_applies(world, {**austin, "funding": "federal_grant"}) is False  # domestic


def test_fly_america_is_judged_segment_by_segment_on_the_marketing_carrier() -> None:
    leg_to_london = ("UA 1", "IAD", "LHR", "2026-12-01T18:00", 420)
    world = world_of(
        ("US", [leg_to_london, ("UA 2", "LHR", "NRT", "2026-12-02T09:00", 700)], 100),
        ("CODESHARE", [leg_to_london, ("UA/BA 3", "LHR", "NRT", "2026-12-02T09:00", 700)], 100),  # UA sells, BA flies
        ("MIXED", [leg_to_london, ("QR 4", "LHR", "NRT", "2026-12-02T09:00", 700)], 100),  # one foreign-marketed leg
        ("FOREIGN", [("BA 5", "IAD", "LHR", "2026-12-01T18:00", 420), ("BA 6", "LHR", "NRT", "2026-12-02T09:00", 700)], 100),
    )
    complies = {name: fly_america_ok(world, record) for name, record in world["itineraries"].items()}
    assert complies == {"US": True, "CODESHARE": True, "MIXED": False, "FOREIGN": False}  # BA's UA partnership never helps BA's own number


def test_cross_policy_sanity_row_vt() -> None:
    # Cross-policy sanity row: leg 1 = 360 in air, layover 90, leg 2 = 420 in air (elapsed 870): VT gives economy,
    # even with business requested and a meeting right after landing.
    world = world_of(("X1", [("UA 1", "IAD", "SEA", "2026-12-01T08:00", 360), ("UA 2", "SEA", "NRT", "2026-12-01T12:30", 420)], 100000))
    record = world["itineraries"]["X1"]
    assert (record["layover_minutes"], record["total_elapsed_minutes"], record["total_in_air_minutes"]) == ([90], 870, 780)
    landing = world["segments"][record["segment_ids"][-1]]["arrive_utc"]
    assert itinerary_cabin(world, scenario(meeting_start_utc=landing), record) == "economy"


def test_requested_cabin_caps_the_entitlement() -> None:
    world = world_of(("X1", [("UA 7", "IAD", "NRT", "2026-12-01T12:00", 840)], 100000))
    assert itinerary_cabin(world, scenario(requested_cabin="economy"), world["itineraries"]["X1"]) == "economy"
    assert itinerary_cabin(world, scenario(requested_cabin="first"), world["itineraries"]["X1"]) == "premium_economy"


def test_ties_break_by_arrival_then_itinerary_id() -> None:
    same_time = [("UA 10", "IAD", "NRT", "2026-12-01T12:00", 700)]
    world = world_of(("X9", same_time, 90000), ("X2", [("UA 11", "IAD", "NRT", "2026-12-01T12:00", 700)], 90000))
    assert [entry["itinerary_id"] for entry in ranking(world, scenario(requested_cabin="economy"))] == ["X2", "X9"]
    world = world_of(("X2", same_time, 90000), ("X9", [("UA 12", "IAD", "NRT", "2026-12-01T11:00", 700)], 90000))
    assert [entry["itinerary_id"] for entry in ranking(world, scenario(requested_cabin="economy"))] == ["X9", "X2"]


def test_no_candidate_is_an_error_not_a_guess() -> None:
    with pytest.raises(ValueError, match="no itinerary"):
        ranking(world_of(), scenario())


@pytest.mark.parametrize("text", ["2026-02-29", "2026-13-01", "2026-1-01", "tomorrow"])
def test_dates_must_be_real(text: str) -> None:
    with pytest.raises(ValueError):
        day_number(text)


def test_minute_math_and_ladder() -> None:
    assert day_number("1970-01-01") == 0 and day_number("2024-02-29") - day_number("2024-02-28") == 1
    assert utc_minutes("2027-01-01T00:00Z") - utc_minutes("2026-12-31T23:59Z") == 1
    assert lower_cabin("first", "premium_economy") == "premium_economy"
