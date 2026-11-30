"""The oracle's rules at every threshold, exactly at the limit and one unit past it, plus the award
dates, the step-down, the exception's three conditions, the route key, and the brief's section 11
cross-policy row for the FTR, on the bundled fixtures and small variations of them."""

import pytest

from plugin.fixtures import scenario as bundled
from plugin.fixtures import world
from plugin.rules import (
    award_in_effect,
    cabin_ceiling,
    contract_booking,
    exception_c_applies,
    is_eligible,
    mie_cents,
    oracle,
    three_quarters,
)
from plugin.world import awards, iso_date, lookup, route_key


def variant(name, **facts):
    return {**bundled(name), **facts}


@pytest.mark.parametrize(
    ("oconus", "minutes", "cabin"),
    [
        (True, 479, "economy"),
        (True, 480, "economy"),  # exactly eight hours is not in excess of eight hours
        (True, 481, "premium_economy"),
        (True, 840, "premium_economy"),  # exactly 14 hours is not more than 14 hours
        (True, 841, "business"),
        (False, 841, "economy"),  # both ends in CONUS: the time rule never applies
        (False, 2000, "economy"),
    ],
)
def test_cabin_ceiling_thresholds(oconus: bool, minutes: int, cabin: str) -> None:
    assert cabin_ceiling(oconus, minutes) == cabin


def test_section_11_cross_policy_row() -> None:
    """Brief section 11, corrected for the FTR: 360 in air + 90 connection + 420 in air = 870 scheduled
    minutes including the stopover, > 840 and OCONUS, so business is the most that can be authorized."""
    segments = [360, 420]
    scheduled = segments[0] + 90 + segments[1]
    assert scheduled == 870
    assert cabin_ceiling(True, scheduled) == "business"
    assert cabin_ceiling(True, max(segments)) == "economy"  # a per-segment reading would be wrong here
    assert cabin_ceiling(True, sum(segments)) == "premium_economy"  # and so would summing in-air minutes


@pytest.mark.parametrize(
    ("minutes", "fare_type", "fare_cents", "ceiling"),
    [
        (840, "_CA", 112700, "premium_economy"),  # PE allowed, but TYO-WAS has no _CP: step down to economy
        (841, "_CB", 473900, "business"),
    ],
)
def test_tokyo_at_the_14_hour_boundary(minutes: int, fare_type: str, fare_cents: int, ceiling: str) -> None:
    answer = oracle(world(), variant("tokyo-negotiation", scheduled_journey_minutes=minutes))
    assert (answer["fare_type"], answer["fare_cents"], answer["max_authorizable_cabin"]) == (fare_type, fare_cents, ceiling)


def test_london_one_minute_past_eight_hours_books_premium_economy() -> None:
    answer = oracle(world(), variant("london-briefing", scheduled_journey_minutes=481))
    assert (answer["fare_type"], answer["fare_cents"], answer["max_authorizable_cabin"]) == ("_CP", 190000, "premium_economy")


@pytest.mark.parametrize(
    ("requested", "fare_type"),
    [("economy", "_CA"), ("premium_economy", "_CP"), ("business", "_CP"), ("first", "_CP")],
)
def test_the_lower_of_requested_and_ceiling(requested: str, fare_type: str) -> None:
    assert oracle(world(), variant("frankfurt-consultation", requested_cabin=requested))["fare_type"] == fare_type


@pytest.mark.parametrize(
    ("date", "airline"),
    [("2026-10-01", "UA"), ("2026-10-20", "UA"), ("2026-10-22", "DL"), ("2026-11-10", "DL"), ("2027-09-30", "DL")],
)
def test_the_award_in_effect_on_each_date_both_ends_included(date: str, airline: str) -> None:
    assert award_in_effect(world(), variant("catania-port-visit", travel_date=date))["airline"] == airline


@pytest.mark.parametrize("date", ["2026-10-21", "2027-10-01", "2026-09-30"])
def test_a_date_no_award_covers_is_refused_not_guessed(date: str) -> None:
    # 2026-10-21 is GSA's own one-day hole between the two ATL-CTA rows; no scenario travels then.
    with pytest.raises(ValueError, match="0 awards"):
        award_in_effect(world(), variant("catania-port-visit", travel_date=date))


def test_economy_fare_ca_versus_yca() -> None:
    assert contract_booking(world(), variant("atlanta-site-visit", ca_seats_available=True))["fare_type"] == "_CA"
    assert contract_booking(world(), variant("atlanta-site-visit", ca_seats_available=False))["fare_type"] == "YCA"
    # No _CA awarded (CSV 0): YCA whether or not _CA seats are "available".
    assert contract_booking(world(), variant("chicago-review", ca_seats_available=True))["fare_cents"] == 11200


def offer(fare, restricted=False, added=0):
    return {"carrier": "SG", "carrier_name": "Sagebrush Air (fictional)", "fare_cents": fare, "restricted_to_government": restricted, "added_trip_costs_cents": added}


@pytest.mark.parametrize(
    ("public", "applies"),
    [
        (offer(11699), True),  # one cent below the contract YCA of 11700
        (offer(11700), False),  # the contract carrier offers the same fare
        (offer(11701), False),
        (offer(9600, added=2099), True),  # total 11699 < 11700
        (offer(9600, added=2100), False),  # total 11700 is not lower
        (offer(9600, restricted=True), False),  # a YDG-type government fare never qualifies
        (None, False),
    ],
)
def test_the_non_contract_exception(public, applies: bool) -> None:
    facts = variant("denver-water-workshop", public_fare_offer=public)
    booking = contract_booking(world(), facts)
    assert booking["fare_cents"] == 11700
    assert exception_c_applies(public, booking) is applies
    assert (oracle(world(), facts)["decision"] == "use_non_contract_fare") is applies


def test_the_exception_is_only_weighed_for_economy() -> None:
    booking = contract_booking(world(), bundled("frankfurt-consultation"))
    assert booking["cabin"] == "premium_economy"
    assert exception_c_applies(offer(100), booking) is False


@pytest.mark.parametrize(
    ("rate", "minutes", "days", "cents"),
    [
        (9200, 720, 1, 0),  # exactly 12 hours: not more than 12
        (9200, 721, 1, 6900),
        (8000, 780, 1, 6000),
        (9200, 1200, 2, 13800),  # 20 hours across midnight: 75% for each of the 2 calendar days
        (9200, 1439, 2, 13800),
        (9200, 1440, 2, 13800),  # exactly 24 hours: first and last days at 75%
        (9200, 3795, 3, 23000),
        (9200, 5190, 4, 32200),
        (6800, 3000, 3, 5100 + 6800 + 5100),
    ],
)
def test_mie_at_every_threshold(rate: int, minutes: int, days: int, cents: int) -> None:
    assert mie_cents(rate, minutes, days) == cents


@pytest.mark.parametrize(("tier", "first_last"), [(6800, 5100), (7400, 5550), (8000, 6000), (8600, 6450), (9200, 6900)])
def test_75_percent_of_every_gsa_tier_is_whole_cents(tier: int, first_last: int) -> None:
    assert three_quarters(tier) == first_last


def test_a_rate_whose_75_percent_is_not_whole_cents_is_refused() -> None:
    with pytest.raises(ValueError, match="not a whole number"):
        three_quarters(9201)


def test_24_hours_must_span_two_days() -> None:
    with pytest.raises(ValueError):
        mie_cents(9200, 1440, 1)


@pytest.mark.parametrize(
    ("employer", "eligible"), [("federal_civilian", True), ("dc_courts", True), ("dc_government", False), ("contractor", False)]
)
def test_eligibility(employer: str, eligible: bool) -> None:
    facts = variant("boston-records-conference", traveler={**bundled("boston-records-conference")["traveler"], "employer_type": employer})
    assert is_eligible(facts) is eligible
    assert (oracle(world(), facts)["decision"] != "not_eligible") is eligible


def test_route_keys_are_alphabetical_and_direction_free() -> None:
    assert route_key("ORD", "DCA") == route_key("DCA", "ORD") == "DCA-ORD"
    assert lookup(world(), "WAS", "TYO") == lookup(world(), "TYO", "WAS")
    assert lookup(world(), "WAS", "TYO")["route_key"] == "TYO-WAS"


def test_a_csv_row_out_of_alphabetical_order_is_still_found_from_both_ends() -> None:
    # FY27 item 3753 lists ORIGIN ORD, DESTINATION DJT although DJT sorts first.
    for first, second in (("ORD", "DJT"), ("DJT", "ORD")):
        found = lookup(world(), first, second)
        assert found["route_key"] == "DJT-ORD" and [award["item_num"] for award in found["awards"]] == [3753]


def test_airport_codes_never_find_an_international_pair() -> None:
    assert lookup(world(), "DCA", "LHR") == {"status": "not_a_contract_pair", "route_key": "DCA-LHR", "snapshot_date": "2026-11-02", "awards": []}
    assert lookup(world(), "WAS", "LON")["status"] == "contract_pair"


def test_csv_zero_means_no_fare_and_dates_become_iso() -> None:
    (award,) = awards(world(), "DCA", "ORD")
    assert award == {
        "item_num": 1701,
        "airline": "UA",
        "yca_fare_cents": 11200,
        "ca_fare_cents": None,
        "cp_fare_cents": None,
        "business_fare_cents": None,
        "effective_date": "2026-10-01",
        "expiration_date": "2027-09-30",
    }
    assert iso_date("02/29/2028") == "2028-02-29"
    with pytest.raises(ValueError):
        iso_date("02/29/2027")
