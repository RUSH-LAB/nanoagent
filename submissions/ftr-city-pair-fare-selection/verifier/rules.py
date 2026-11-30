"""The Federal Travel Regulation (41 CFR 301-10 and 301-11) and the GSA City Pair Program as this plugin's
toy handbook states them (src/plugin/data/handbook.md): the oracle that the reference tool and the
verifier both run on the bundled fixtures.

Byte-identical in src/plugin/ and verifier/ (a test checks the two copies), so it keeps to the
verifier's pure-stdlib rules. Every function is a pure function of the fixtures and one scenario, and
all money is int cents.
"""

from .world import awards, lower_cabin

ELIGIBLE = ("federal_civilian", "dc_courts")  # may use contract fares (C2); contractor, dc_government may not
PREMIUM_ECONOMY_OVER = 480  # scheduled journey minutes must exceed this for premium economy (C5)
BUSINESS_OVER = 840  # ... and this for business
NO_MIE_AT_MOST = 720  # travel status of at most 12 hours earns no M&IE (C9)
FULL_DAYS_FROM = 1440  # from 24 hours on, only the first and last calendar days are at 75%
STEP_DOWN = ("business", "premium_economy", "economy")
CONTRACT_FARE_TYPES = ("_CA", "YCA", "_CP", "_CB")


def endpoint(world, code):
    airport = world["airports"][code]
    return {key: airport[key] for key in ("code", "city_code", "city", "country", "conus")}


def trip_request(world, scenario):
    """The trip request get_trip_request shows: the scenario's facts, with its endpoints and M&IE rate."""
    per_diem = scenario["per_diem"]
    location = world["per_diem"][per_diem["location_id"]]
    offer = scenario["public_fare_offer"]
    return {
        "scenario": scenario["scenario"],
        "request_text": scenario["request_text"],
        "traveler": dict(scenario["traveler"]),
        "origin": endpoint(world, scenario["origin"]),
        "destination": endpoint(world, scenario["destination"]),
        "travel_date": scenario["travel_date"],
        "requested_cabin": scenario["requested_cabin"],
        "segments": [
            {key: segment[key] for key in ("flight", "origin", "destination", "depart_local", "arrive_local", "in_air_minutes")}
            for segment in scenario["segments"]
        ],
        "scheduled_journey_minutes": scenario["scheduled_journey_minutes"],
        "ca_seats_available": scenario["ca_seats_available"],
        "public_fare_offer": None if offer is None else dict(offer),
        "per_diem": {
            "location": location["location"],
            "mie_rate_cents": None if location["meals_usd"] is None else location["meals_usd"] * 100,
            "travel_status_start_local": per_diem["travel_status_start_local"],
            "travel_status_end_local": per_diem["travel_status_end_local"],
            "travel_status_minutes": per_diem["travel_status_minutes"],
            "calendar_days": per_diem["calendar_days"],
        },
    }


def is_eligible(scenario):
    """The traveler may use contract City Pair fares (C2)."""
    return scenario["traveler"]["employer_type"] in ELIGIBLE


def is_domestic(world, scenario):
    """Both endpoints are in the United States, so the pair is keyed by airport codes (C3)."""
    return all(world["airports"][scenario[end]]["country"] == "US" for end in ("origin", "destination"))


def lookup_codes(world, scenario):
    """The two codes the City Pair Program keys this trip by: airports when domestic, else city codes (C3)."""
    key = "code" if is_domestic(world, scenario) else "city_code"
    return world["airports"][scenario["origin"]][key], world["airports"][scenario["destination"]][key]


def is_oconus_trip(world, scenario):
    """The origin or the destination lies outside the 48 contiguous states and DC."""
    return not all(world["airports"][scenario[end]]["conus"] for end in ("origin", "destination"))


def in_effect(award, date):
    """The award covers the date: effective_date <= date <= expiration_date (both inclusive, C4)."""
    return award["effective_date"] <= date <= award["expiration_date"]


def award_in_effect(world, scenario):
    """The one award of the trip's pair in effect on the travel date (C4); ValueError when not exactly one."""
    codes = lookup_codes(world, scenario)
    matching = [award for award in awards(world, *codes) if in_effect(award, scenario["travel_date"])]
    if len(matching) != 1:
        raise ValueError(f"scenario {scenario['scenario']}: {len(matching)} awards of {codes} in effect on {scenario['travel_date']}")
    return matching[0]


def cabin_ceiling(oconus, scheduled_minutes):
    """The highest cabin the time rule allows (C5): scheduled journey time including stopovers and
    changes of planes, and only when the origin or destination is OCONUS."""
    if oconus and scheduled_minutes > BUSINESS_OVER:
        return "business"
    if oconus and scheduled_minutes > PREMIUM_ECONOMY_OVER:
        return "premium_economy"
    return "economy"


def economy_fare(award, ca_seats_available):
    """(fare_type, cents) in economy: _CA when its seats are available and it is awarded, else YCA (C7)."""
    if ca_seats_available and award["ca_fare_cents"] is not None:
        return "_CA", award["ca_fare_cents"]
    return "YCA", award["yca_fare_cents"]


def cabin_fare(award, cabin, ca_seats_available):
    """(fare_type, cents) the award sells in ``cabin``, or None when it has no fare there."""
    if cabin == "economy":
        return economy_fare(award, ca_seats_available)
    column, fare_type = {"premium_economy": ("cp_fare_cents", "_CP"), "business": ("business_fare_cents", "_CB")}[cabin]
    return None if award[column] is None else (fare_type, award[column])


def contract_booking(world, scenario):
    """The contract fare to book (C5-C7): {cabin, ceiling, airline, fare_type, fare_cents, award}."""
    award = award_in_effect(world, scenario)
    ceiling = cabin_ceiling(is_oconus_trip(world, scenario), scenario["scheduled_journey_minutes"])
    wanted = lower_cabin(scenario["requested_cabin"], ceiling)
    for cabin in STEP_DOWN[STEP_DOWN.index(wanted) :]:
        fare = cabin_fare(award, cabin, scenario["ca_seats_available"])
        if fare is not None:
            return {
                "cabin": cabin,
                "ceiling": ceiling,
                "wanted": wanted,
                "airline": award["airline"],
                "fare_type": fare[0],
                "fare_cents": fare[1],
                "award": award,
            }
    raise ValueError("unreachable: every award sells YCA")


def exception_c_applies(offer, booking):
    """Exception 301-10.111(c) as C8 states it: an economy booking, an unrestricted public fare strictly
    below the contract fare, and a strictly lower total of fare plus the costs the offer's schedule adds."""
    if offer is None or booking["cabin"] != "economy" or offer["restricted_to_government"]:
        return False
    return offer["fare_cents"] < booking["fare_cents"] and offer["fare_cents"] + offer["added_trip_costs_cents"] < booking["fare_cents"]


def three_quarters(rate_cents):
    """75 percent of an M&IE rate in whole cents; ValueError when it is not whole (never for GSA's tiers)."""
    if rate_cents * 3 % 4:
        raise ValueError(f"75% of {rate_cents} cents is not a whole number of cents")
    return rate_cents * 3 // 4


def mie_cents(rate_cents, travel_status_minutes, calendar_days):
    """M&IE for the trip (C9): none up to 12 hours; 75% of the rate for each calendar day when more than
    12 but less than 24 hours; from 24 hours, 75% on the first and last days and 100% on days between."""
    if travel_status_minutes <= NO_MIE_AT_MOST:
        return 0
    if travel_status_minutes < FULL_DAYS_FROM:
        return three_quarters(rate_cents) * calendar_days
    if calendar_days < 2:
        raise ValueError("24 hours or more of travel spans at least two calendar days")
    return 2 * three_quarters(rate_cents) + (calendar_days - 2) * rate_cents


def mie_total(world, scenario):
    """mie_total_cents for an eligible traveler: None at an OCONUS location (no rate in the snapshot)."""
    per_diem = scenario["per_diem"]
    meals = world["per_diem"][per_diem["location_id"]]["meals_usd"]
    if meals is None:
        return None
    return mie_cents(meals * 100, per_diem["travel_status_minutes"], per_diem["calendar_days"])


def oracle(world, scenario):
    """The one correct answer for ``scenario``, as the task output's plain JSON."""
    if not is_eligible(scenario):
        return {
            "decision": "not_eligible",
            "carrier": None,
            "fare_type": None,
            "fare_cents": 0,
            "max_authorizable_cabin": None,
            "mie_total_cents": None,
        }
    booking = contract_booking(world, scenario)
    offer = scenario["public_fare_offer"]
    answer = {
        "decision": "use_contract_fare",
        "carrier": booking["airline"],
        "fare_type": booking["fare_type"],
        "fare_cents": booking["fare_cents"],
        "max_authorizable_cabin": booking["ceiling"],
        "mie_total_cents": mie_total(world, scenario),
    }
    if exception_c_applies(offer, booking):
        answer.update(decision="use_non_contract_fare", carrier=offer["carrier"], fare_type="non_contract", fare_cents=offer["fare_cents"])
    return answer


def booked_cabin(fare_type):
    """The cabin a fare type books: _CA, YCA and a (toy, always economy) public fare are economy."""
    return {"_CP": "premium_economy", "_CB": "business"}.get(fare_type, "economy")
