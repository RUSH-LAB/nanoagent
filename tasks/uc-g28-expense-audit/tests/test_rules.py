"""The oracle's rules at every threshold (exactly N and N +/- 1), the check order, the brief's section 11
row, uniqueness, independence from request_text, and agreement with the independent scripted agent on
seeded random reports."""

import copy
import random
from datetime import datetime, timedelta

import pytest
from helpers import SCENARIOS, report
from scripted_agent import audit as scripted_audit

from plugin.rules import audit_lines, oracle
from plugin.world import schema_problems

START = "2026-08-10T08:00"


def stamp_after(start, minutes):
    return (datetime.strptime(start, "%Y-%m-%dT%H:%M") + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M")


def line(lid, date, category, amount, receipt="R", *, incurred_for="business", airfare=None, lodging=None):
    if lodging is not None:
        amount = lodging["nights"] * lodging["nightly_rate_cents"] + lodging["taxes_and_fees_cents"]
    return {
        "line_id": lid,
        "date": date,
        "category": category,
        "amount_cents": amount,
        "receipt_id": None if receipt is None else f"{receipt}-{lid}" if receipt == "R" else receipt,
        "incurred_for": incurred_for,
        "merchant": "Test merchant",
        "airfare": airfare,
        "lodging": lodging,
    }


def stay(nights, rate, taxes=1000, conference=False, comparison=False):
    return {
        "nights": nights,
        "nightly_rate_cents": rate,
        "taxes_and_fees_cents": taxes,
        "conference_hotel": conference,
        "price_comparison_attached": comparison,
    }


def air(cabin, coach, justification):
    return {"cabin": cabin, "coach_fare_cents": coach, "cabin_justification": justification}


def make(minutes, lines, per_diem=16600, start=START):
    built = {
        "scenario": "san-diego-entomologist",
        "request_text": "",
        "report_id": "TR-TEST",
        "traveler": {"traveler_id": "U0001", "name": "Test Traveler", "campus": "UC Test"},
        "destination": "Test, CA",
        "departure_local": start,
        "return_local": stamp_after(start, minutes),
        "total_trip_minutes": minutes,
        "federal_combined_per_diem_cents": per_diem,
        "lines": lines,
    }
    assert schema_problems(built) == []
    return built


def flags(built):
    return {flag["line_id"]: flag["reason"] for flag in oracle(built)["flags"]}


def paid(built):
    return {item["line_id"]: item["reimbursable_cents"] for item in audit_lines(built)}


# M&IE cap: exactly at, one cent over, allocation order ------------------------------------------------


@pytest.mark.parametrize(("dinner", "flagged", "pays"), [(4599, False, 4599), (4600, False, 4600), (4601, True, 4600)])
def test_the_daily_mie_cap_at_and_one_cent_over(dinner, flagged, pays) -> None:
    built = make(3000, [line("L01", "2026-08-10", "meal", 4600), line("L02", "2026-08-10", "meal", dinner)])
    assert ("L02" in flags(built)) is flagged
    assert paid(built)["L02"] == pays


def test_the_crossing_line_gets_the_remainder_and_later_lines_nothing() -> None:
    built = make(3000, [line(f"L0{i}", "2026-08-10", "meal", 4000) for i in range(1, 5)])
    assert paid(built) == {"L01": 4000, "L02": 4000, "L03": 1200, "L04": 0}
    assert flags(built) == {"L03": "mie_over_cap", "L04": "mie_over_cap"}


def test_incidentals_share_the_mie_cap_and_days_never_pool() -> None:
    built = make(3000, [
        line("L01", "2026-08-10", "meal", 9000),
        line("L02", "2026-08-10", "incidental", 300, None),
        line("L03", "2026-08-11", "meal", 100),
    ])
    assert flags(built) == {"L02": "mie_over_cap"} and paid(built)["L02"] == 200


# Trip length: 24 h and 30 days ------------------------------------------------------------------------


def overnight_trip(minutes, lodging_receipt="R", lodging_for="business"):
    return make(minutes, [
        line("L01", "2026-08-10", "lodging", 0, lodging_receipt, incurred_for=lodging_for, lodging=stay(1, 20000)),
        line("L02", "2026-08-10", "meal", 6000),
        line("L03", "2026-08-11", "meal", 5000),
    ])


@pytest.mark.parametrize(("minutes", "expected"), [(1439, {"L03": "mie_over_cap"}), (1440, {}), (1441, {})])
def test_under_24_hours_shares_one_cap_and_exactly_24_does_not(minutes, expected) -> None:
    built = overnight_trip(minutes)
    assert flags(built) == expected
    assert paid(built)["L03"] == (3200 if expected else 5000)


def test_under_24_hours_without_an_overnight_stay_pays_no_mie() -> None:
    built = make(1439, [line("L01", "2026-08-10", "meal", 1000), line("L02", "2026-08-11", "incidental", 200, None)])
    assert flags(built) == {"L01": "mie_short_trip_no_overnight", "L02": "mie_short_trip_no_overnight"}
    assert flags(make(1440, built["lines"])) == {}  # exactly 24 hours is not a short trip (C4)


def test_an_unreceipted_or_personal_hotel_night_supports_no_overnight_stay() -> None:
    no_receipt = overnight_trip(1439, lodging_receipt=None)
    assert flags(no_receipt) == {"L01": "missing_receipt", "L02": "mie_short_trip_no_overnight", "L03": "mie_short_trip_no_overnight"}
    personal = overnight_trip(1439, lodging_for="personal_leave_day")
    assert flags(personal)["L01"] == "personal_expense" and flags(personal)["L02"] == "mie_short_trip_no_overnight"


def long_trip(minutes, rate=11800, meals=(4800, 4801), per_diem=16600):
    return make(minutes, [
        line("L01", "2026-08-10", "lodging", 0, lodging=stay(30, rate, 30000)),
        line("L02", "2026-08-11", "meal", meals[0]),
        line("L03", "2026-08-12", "meal", meals[1]),
        line("L04", "2026-09-09", "meal", 9000),  # return day: no night starts on it
    ], per_diem=per_diem)


@pytest.mark.parametrize(("minutes", "expected"), [(43199, {}), (43200, {"L03": "subsistence_over_per_diem"}), (43201, {"L03": "subsistence_over_per_diem"})])
def test_30_days_switches_to_the_combined_per_diem(minutes, expected) -> None:
    built = long_trip(minutes)
    assert flags(built) == expected
    if expected:
        assert paid(built)["L03"] == 4800 and paid(built)["L04"] == 9000


def test_long_term_lodging_is_capped_at_the_per_diem_whatever_the_conference() -> None:
    built = make(43200, [line("L01", "2026-08-10", "lodging", 0, lodging=stay(30, 17000, 5000, conference=True, comparison=True)), line("L02", "2026-08-11", "meal", 100)])
    assert flags(built) == {"L01": "subsistence_over_per_diem", "L02": "subsistence_over_per_diem"}
    assert paid(built) == {"L01": 30 * 16600 + 5000, "L02": 0}


def test_long_term_nights_cross_a_leap_day() -> None:
    lines = [
        line("L01", "2028-02-27", "lodging", 0, lodging=stay(3, 10000)),  # nights 02-27, 02-28, 02-29
        line("L02", "2028-02-29", "meal", 7000),
        line("L03", "2028-03-01", "meal", 7000),
    ]
    built = make(43200, lines, start="2028-02-27T08:00")
    assert flags(built) == {"L02": "subsistence_over_per_diem"} and paid(built)["L02"] == 6600


# Lodging -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("rate", "conference", "comparison", "reason", "pays"),
    [
        (33299, False, False, None, 33299 * 2 + 1000),
        (33300, False, False, None, 33300 * 2 + 1000),
        (33301, False, False, "lodging_over_cap", 33300 * 2 + 1000),
        (33301, True, False, None, 33301 * 2 + 1000),
        (33301, False, True, None, 33301 * 2 + 1000),
        (45000, False, False, "lodging_over_cap", 33300 * 2 + 1000),
    ],
)
def test_the_lodging_cap_at_333_00_and_333_01(rate, conference, comparison, reason, pays) -> None:
    built = make(3000, [line("L01", "2026-08-10", "lodging", 0, lodging=stay(2, rate, 1000, conference, comparison))])
    assert flags(built).get("L01") == reason and paid(built)["L01"] == pays


# Airfare -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("justification", "reason"),
    [
        ("only_service_offered", None),
        ("coach_costlier_or_longer", None),
        ("overnight_no_normal_rest", None),
        ("disability_or_medical_need", None),
        ("chancellor_written_authorization", None),
        ("long_flight_duration", "non_coach_unjustified"),
        ("traveler_preference", "non_coach_unjustified"),
        ("none", "non_coach_unjustified"),
    ],
)
@pytest.mark.parametrize("cabin", ["business", "first"])
def test_non_coach_needs_a_listed_circumstance(cabin, justification, reason) -> None:
    built = make(3000, [line("L01", "2026-08-10", "airfare", 150000, airfare=air(cabin, 45000, justification))])
    assert flags(built).get("L01") == reason
    assert paid(built)["L01"] == (45000 if reason else 150000)


def test_section_11_row_no_duration_rule_means_coach() -> None:
    """Brief section 11, corrected row for UC G-28: a 360 + 90 + 420 = 870-minute international itinerary
    flown in business with only its length as the reason is reimbursed at the coach fare (economy)."""
    built = make(3000, [line("L01", "2026-08-10", "airfare", 612400, airfare=air("business", 118000, "long_flight_duration"))])
    assert flags(built) == {"L01": "non_coach_unjustified"} and paid(built)["L01"] == 118000


# Duplicates, personal, receipts, gifts, check order -------------------------------------------------------


def test_duplicates_need_the_same_receipt_category_date_and_amount() -> None:
    built = make(3000, [
        line("L01", "2026-08-10", "meal", 650, "R-1"),
        line("L02", "2026-08-10", "meal", 650, "R-1"),  # the duplicate
        line("L03", "2026-08-10", "meal", 650, "R-2"),  # its own receipt
        line("L04", "2026-08-10", "meal", 700, "R-1"),  # same receipt, other amount
        line("L05", "2026-08-10", "meal", 650, None),  # no receipt: never a duplicate
        line("L06", "2026-08-10", "meal", 650, None),
        line("L07", "2026-08-10", "meal", 650, "R-1"),  # a triplicate
        line("L08", "2026-08-11", "meal", 650, "R-1"),  # another date
    ])
    assert flags(built) == {"L02": "duplicate_line", "L07": "duplicate_line"}


def test_check_order_duplicate_then_personal_then_receipt() -> None:
    built = make(3000, [
        line("L01", "2026-08-10", "miscellaneous", 9000, "R-9", incurred_for="personal_item"),
        line("L02", "2026-08-10", "miscellaneous", 9000, "R-9"),
        line("L03", "2026-08-10", "meal", 9000, None, incurred_for="companion"),
        line("L04", "2026-08-10", "lodging", 0, None, lodging=stay(1, 40000)),
    ])
    assert flags(built) == {"L01": "personal_expense", "L02": "duplicate_line", "L03": "personal_expense", "L04": "missing_receipt"}


@pytest.mark.parametrize("incurred_for", ["personal_leave_day", "companion", "personal_item"])
def test_every_non_business_purpose_is_personal(incurred_for) -> None:
    built = make(3000, [line("L01", "2026-08-10", "meal", 1000, incurred_for=incurred_for)])
    assert flags(built) == {"L01": "personal_expense"} and paid(built)["L01"] == 0


@pytest.mark.parametrize(
    ("category", "amount", "needed"),
    [
        ("meal", 7499, False), ("meal", 7500, True),
        ("incidental", 7499, False), ("incidental", 7500, True),
        ("local_transport", 7499, False), ("local_transport", 7500, True),
        ("miscellaneous", 7499, False), ("miscellaneous", 7500, True),
        ("host_gift", 2499, False), ("host_gift", 2500, True),
        ("registration", 100, True),
    ],
)
def test_receipt_thresholds(category, amount, needed) -> None:
    built = make(3000, [line("L01", "2026-08-10", category, amount, None)])
    assert (flags(built).get("L01") == "missing_receipt") is needed


def test_airfare_and_lodging_always_need_a_receipt() -> None:
    built = make(3000, [
        line("L01", "2026-08-10", "airfare", 100, None, airfare=air("coach", 100, "none")),
        line("L02", "2026-08-10", "lodging", 0, None, lodging=stay(1, 100, 0)),
    ])
    assert flags(built) == {"L01": "missing_receipt", "L02": "missing_receipt"}


@pytest.mark.parametrize(("amount", "reason", "pays"), [(7500, None, 7500), (7501, "host_gift_over_cap", 7500)])
def test_the_host_gift_cap(amount, reason, pays) -> None:
    built = make(3000, [line("L01", "2026-08-10", "host_gift", amount)])
    assert flags(built).get("L01") == reason and paid(built)["L01"] == pays


# Uniqueness, request_text, agreement ---------------------------------------------------------------------


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_one_answer_each_flag_once_and_flagged_exactly_when_cut(scenario: str) -> None:
    built = report(scenario)
    audited = audit_lines(built)
    ids = [flag["line_id"] for flag in oracle(built)["flags"]]
    assert len(ids) == len(set(ids))
    for item in audited:
        assert (item["reason"] is not None) is (item["reimbursable_cents"] < item["amount_cents"])
        assert 0 <= item["reimbursable_cents"] <= item["amount_cents"]
    assert oracle(copy.deepcopy(built)) == oracle(built)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_answer_does_not_depend_on_request_text(scenario: str) -> None:
    built = report(scenario)
    blank = {**copy.deepcopy(built), "request_text": ""}
    assert oracle(blank) == oracle(built)
    assert scripted_audit(blank) == scripted_audit(built) == oracle(built)
    no_merchants = {**blank, "lines": [{**item, "merchant": ""} for item in blank["lines"]]}
    assert oracle(no_merchants) == oracle(built)


CATEGORIES = ["meal", "meal", "meal", "incidental", "local_transport", "miscellaneous", "host_gift", "registration", "airfare", "lodging"]


def random_report(rng):
    """A schema-valid report with thresholds, duplicates, personal lines and every category mixed in."""
    minutes = rng.choice([600, 1439, 1440, 3000, 6000, 43199, 43200, 50000])
    first = datetime.strptime(START, "%Y-%m-%dT%H:%M").date()
    last = datetime.strptime(stamp_after(START, minutes), "%Y-%m-%dT%H:%M").date()
    lines, nights_taken = [], set()
    for _ in range(rng.randint(1, 12)):
        lid = f"L{len(lines) + 1:02d}"
        if lines and lines[-1]["receipt_id"] and lines[-1]["category"] != "lodging" and rng.random() < 0.15:
            lines.append({**copy.deepcopy(lines[-1]), "line_id": lid})  # a deliberate duplicate
            continue
        day = first + timedelta(days=rng.randint(0, (last - first).days))
        category = rng.choice(CATEGORIES)
        receipt = None if rng.random() < 0.3 else rng.choice(["R-A", "R-B", f"R-{lid}"])
        incurred = "business" if rng.random() < 0.85 else rng.choice(["companion", "personal_item", "personal_leave_day"])
        amount = rng.choice([650, 2499, 2500, 4600, 4601, 7499, 7500, 7501, 9200, 9201])
        detail = {}
        if category == "airfare":
            cabin = rng.choice(["coach", "business", "first"])
            reasons = ["none", "long_flight_duration", "overnight_no_normal_rest", "chancellor_written_authorization"]
            amount = 60000
            detail["airfare"] = air(cabin, 60000 if cabin == "coach" else 30000, "none" if cabin == "coach" else rng.choice(reasons))
        if category == "lodging":
            nights = rng.randint(1, max(1, (last - day).days))
            covered = {day + timedelta(days=offset) for offset in range(nights)}
            if (last - day).days < 1 or covered & nights_taken:  # no night on the return date, no two folios a night
                category = "meal"
            else:
                nights_taken |= covered
                rate = rng.choice([11800, 16600, 16601, 33300, 33301])
                detail["lodging"] = stay(nights, rate, 900, rng.random() < 0.2, rng.random() < 0.2)
        lines.append(line(lid, day.isoformat(), category, amount, receipt, incurred_for=incurred, **detail))
    return make(minutes, lines, per_diem=rng.choice([16600, 27500]))


def test_the_oracle_agrees_with_the_independent_scripted_agent_on_random_reports() -> None:
    rng = random.Random(580)
    for _ in range(400):
        built = random_report(rng)
        assert oracle(built) == scripted_audit(built), built
