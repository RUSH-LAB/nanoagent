"""A scripted agent with no LLM, written from the handbook (src/plugin/data/handbook.md) alone: it imports
nothing of the plugin's rules. It follows the step plan through a ``call(tool, arguments)`` function and
returns the submission it would make, so the tests can run each scenario end to end."""

from datetime import UTC, datetime

LISTED = ["CLT", "GSO", "RDU", "RIC", "ROA", "DCA", "IAD"]
LADDER = ["economy", "premium_economy", "business", "first"]


def minutes(utc_stamp):
    return int(datetime.strptime(utc_stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC).timestamp() // 60)


def days(start, end):
    return (datetime.strptime(end, "%Y-%m-%d") - datetime.strptime(start, "%Y-%m-%d")).days


def entitled(request, itinerary):
    if request["destination"]["continental_us"]:
        return "economy"
    longest = max(segment["in_air_minutes"] for segment in itinerary["segments"])
    meeting = request["meeting_start_utc"]
    in_window = meeting is not None and 0 <= minutes(meeting) - minutes(itinerary["arrive_utc"]) <= 180
    if longest > 600 and in_window:
        return "business"
    return "premium_economy" if longest > 480 else "economy"


def run(scenario, call):
    """(the tool calls made, in order, as (tool, arguments); the submission)."""
    calls = [("get_trip_request", {"scenario": scenario})]
    request = call(*calls[-1])
    if days(request["booking_date"], request["departure_date"]) > 90:
        nothing = {"itinerary_id": None, "cabin": None, "reimbursable_amount_cents": 0, "required_documents": [], "disallowed_items": []}
        return calls, {"decision": "needs_exception", **nothing}
    calls.append(("search_from_airports", {"origins": LISTED, "destination": request["destination"]["code"], "date": request["departure_date"]}))
    found = call(*calls[-1])
    us_flag = {carrier["code"]: carrier["us_flag_carrier"] for carrier in found["carriers"]}
    pool = [item for item in found["itineraries"] if item["segments"][0]["origin"] in LISTED]
    fly_america = request["funding"] == "federal_grant" and not request["destination"]["continental_us"]
    complies = [item for item in pool if all(us_flag[segment["marketing_carrier"]] for segment in item["segments"])]
    exception_form = fly_america and not complies
    if fly_america and complies:
        pool = complies
    requested = LADDER.index(request["requested_cabin"])
    options = [(min(requested, LADDER.index(entitled(request, item))), item) for item in pool]
    top = max(rank for rank, _ in options)
    cabin = LADDER[top]
    best = min((item for rank, item in options if rank == top), key=lambda item: (item["fares_cents"][cabin], minutes(item["arrive_utc"]), item["itinerary_id"]))
    fare = best["fares_cents"][cabin]
    documents = (["fly_america_exception_form"] if exception_form else []) + (["cost_comparison"] if request["personal_days"] > 0 else [])
    documents += ["bag_justification"] if request["checked_bags"] > 1 else []
    disallowed = [extra for extra in request["requested_extras"] if extra in ("travel_insurance", "paid_seat_selection")]
    disallowed += ["first_class"] if request["requested_cabin"] == "first" else []
    amount = min(fare, request["business_only_fare_cents"]) if request["personal_days"] > 0 else fare
    return calls, {
        "decision": "book",
        "itinerary_id": best["itinerary_id"],
        "cabin": cabin,
        "reimbursable_amount_cents": amount,
        "required_documents": documents,
        "disallowed_items": disallowed,
    }
