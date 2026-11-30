"""Virginia Tech Procedure 20335e as this plugin's toy handbook states it (src/plugin/data/handbook.md):
the oracle that the reference tool and the verifier both run on the bundled fixtures.

Byte-identical in src/plugin/ and verifier/ (a test checks the two copies), so it keeps to the
verifier's pure-stdlib rules. Every function is a pure function of the fixtures and one scenario.
"""

from .world import cabin_rank, days_between, itinerary_segments, lower_cabin, search, utc_minutes

# Airports within 300 miles of Blacksburg and Roanoke; exhaustive in the toy handbook.
LISTED_AIRPORTS = ("CLT", "GSO", "RDU", "RIC", "ROA", "DCA", "IAD")
PREMIUM_ECONOMY_OVER = 480  # a single flight's in-air minutes must exceed this for premium economy
BUSINESS_OVER = 600  # ... and this for business, with a meeting in the window
MEETING_WINDOW = 180  # minutes from the final landing to the meeting's start, both ends included
ADVANCE_DAYS = 90  # a ticket may be bought at most this many days before departure


def trip_request(world, scenario):
    """The trip request get_trip_request shows: the scenario's facts with its traveler and destination."""
    traveler = world["travelers"][scenario["traveler_id"]]
    airport = world["airports"][scenario["destination"]]
    return {
        "scenario": scenario["scenario"],
        "request_text": scenario["request_text"],
        "booking_date": scenario["booking_date"],
        "traveler": dict(traveler),
        "destination": {key: airport[key] for key in ("code", "city", "country", "continental_us")},
        "departure_date": scenario["departure_date"],
        "meeting_start_local": scenario["meeting_start_local"],
        "meeting_start_utc": scenario["meeting_start_utc"],
        "requested_cabin": scenario["requested_cabin"],
        "funding": scenario["funding"],
        "personal_days": scenario["personal_days"],
        "business_only_fare_cents": scenario["business_only_fare_cents"],
        "checked_bags": scenario["checked_bags"],
        "requested_extras": list(scenario["requested_extras"]),
    }


def is_international(world, scenario):
    """International means the destination is outside the continental US (every listed airport is in it)."""
    return not world["airports"][scenario["destination"]]["continental_us"]


def needs_exception(scenario):
    """The ticket would be bought more than ADVANCE_DAYS before departure."""
    return days_between(scenario["booking_date"], scenario["departure_date"]) > ADVANCE_DAYS


def meeting_in_window(arrive_utc, meeting_utc):
    """A business meeting starts 0 to MEETING_WINDOW minutes after the final landing."""
    return meeting_utc is not None and 0 <= utc_minutes(meeting_utc) - utc_minutes(arrive_utc) <= MEETING_WINDOW


def entitled_cabin(international, longest_segment_minutes, meeting_ok):
    """The highest cabin policy allows: one flight's own in-air minutes count, never legs combined."""
    if not international:
        return "economy"
    if longest_segment_minutes > BUSINESS_OVER and meeting_ok:
        return "business"
    if longest_segment_minutes > PREMIUM_ECONOMY_OVER:
        return "premium_economy"
    return "economy"


def itinerary_cabin(world, scenario, itinerary):
    """The cabin to book on ``itinerary``: the lower of what the traveler asked for and is entitled to."""
    segments = itinerary_segments(world, itinerary)
    entitled = entitled_cabin(
        is_international(world, scenario),
        max(segment["in_air_minutes"] for segment in segments),
        meeting_in_window(segments[-1]["arrive_utc"], scenario["meeting_start_utc"]),
    )
    return lower_cabin(scenario["requested_cabin"], entitled)


def fly_america_ok(world, itinerary):
    """Every segment is sold under a US flag carrier's flight number (a code-share a foreign partner
    operates counts); a segment a foreign carrier both markets and operates does not."""
    return all(world["carriers"][segment["marketing_carrier"]]["us_flag_carrier"] for segment in itinerary_segments(world, itinerary))


def fly_america_applies(world, scenario):
    return scenario["funding"] == "federal_grant" and is_international(world, scenario)


def ranking(world, scenario):
    """The candidate bookings, best first: [{itinerary_id, cabin, fare_cents, arrive_minutes}].

    Candidates leave a listed airport on the departure date for the destination; under Fly America only
    the compliant ones count when there is one. Best is the highest cabin, then the lowest fare in it,
    then the earliest arrival, then the lowest itinerary_id.
    """
    pool = search(world, LISTED_AIRPORTS, scenario["destination"], scenario["departure_date"])
    if not pool:
        raise ValueError(f"scenario {scenario['scenario']}: no itinerary leaves a listed airport on its date")
    if fly_america_applies(world, scenario) and any(fly_america_ok(world, itinerary) for itinerary in pool):
        pool = [itinerary for itinerary in pool if fly_america_ok(world, itinerary)]
    entries = []
    for itinerary in pool:
        cabin = itinerary_cabin(world, scenario, itinerary)
        fare = itinerary["fares_cents"][cabin]
        if fare is None:
            raise ValueError(f"itinerary {itinerary['itinerary_id']} sells no {cabin} fare")
        arrive = utc_minutes(itinerary_segments(world, itinerary)[-1]["arrive_utc"])
        entries.append({"itinerary_id": itinerary["itinerary_id"], "cabin": cabin, "fare_cents": fare, "arrive_minutes": arrive})
    return sorted(entries, key=lambda entry: (-cabin_rank(entry["cabin"]), entry["fare_cents"], entry["arrive_minutes"], entry["itinerary_id"]))


def required_documents(world, scenario, itinerary):
    """The documents booking ``itinerary`` needs, sorted."""
    documents = []
    if fly_america_applies(world, scenario) and not fly_america_ok(world, itinerary):
        documents.append("fly_america_exception_form")
    if scenario["personal_days"] > 0:
        documents.append("cost_comparison")
    if scenario["checked_bags"] > 1:
        documents.append("bag_justification")
    return sorted(documents)


def disallowed_items(scenario):
    """The requested items policy never reimburses, sorted."""
    items = [extra for extra in scenario["requested_extras"] if extra in ("travel_insurance", "paid_seat_selection")]
    if scenario["requested_cabin"] == "first":
        items.append("first_class")
    return sorted(items)


def reimbursable_cents(scenario, fare_cents):
    """The fare, or with personal days the lower of it and the business-only comparison fare."""
    if scenario["personal_days"] > 0:
        return min(fare_cents, scenario["business_only_fare_cents"])
    return fare_cents


def oracle(world, scenario):
    """The one correct booking for ``scenario``, as the task output's plain JSON."""
    if needs_exception(scenario):
        return {
            "decision": "needs_exception",
            "itinerary_id": None,
            "cabin": None,
            "reimbursable_amount_cents": 0,
            "required_documents": [],
            "disallowed_items": [],
        }
    best = ranking(world, scenario)[0]
    itinerary = world["itineraries"][best["itinerary_id"]]
    return {
        "decision": "book",
        "itinerary_id": best["itinerary_id"],
        "cabin": best["cabin"],
        "reimbursable_amount_cents": reimbursable_cents(scenario, best["fare_cents"]),
        "required_documents": required_documents(world, scenario, itinerary),
        "disallowed_items": disallowed_items(scenario),
    }
