"""A scripted agent with no LLM, written from the handbook (src/plugin/data/handbook.md) alone: it imports
nothing of the plugin's rules. It follows the step plan through a ``call(tool, arguments)`` function and
returns the submission it would make, so the tests can run each scenario end to end."""

LADDER = ["economy", "premium_economy", "business", "first"]
NOTHING = {"carrier": None, "fare_type": None, "fare_cents": 0, "max_authorizable_cabin": None, "mie_total_cents": None}


def ceiling(request):
    oconus = not (request["origin"]["conus"] and request["destination"]["conus"])
    minutes = request["scheduled_journey_minutes"]
    if oconus and minutes > 840:
        return "business"
    return "premium_economy" if oconus and minutes > 480 else "economy"


def mie(per_diem):
    rate, minutes, days = per_diem["mie_rate_cents"], per_diem["travel_status_minutes"], per_diem["calendar_days"]
    if rate is None:
        return None
    if minutes <= 720:
        return 0
    if minutes < 1440:
        return rate * 3 // 4 * days
    return 2 * (rate * 3 // 4) + (days - 2) * rate


def run(scenario, call):
    """(the tool calls made, in order, as (tool, arguments); the submission)."""
    calls = [("get_trip_request", {"scenario": scenario})]
    request = call(*calls[-1])
    if request["traveler"]["employer_type"] in ("contractor", "dc_government"):
        return calls, {"decision": "not_eligible", **NOTHING}
    origin, destination = request["origin"], request["destination"]
    key = "code" if origin["country"] == destination["country"] == "US" else "city_code"
    calls.append(("lookup_city_pair", {"origin": origin[key], "destination": destination[key]}))
    found = call(*calls[-1])
    date = request["travel_date"]
    (award,) = [item for item in found["awards"] if item["effective_date"] <= date <= item["expiration_date"]]
    top = ceiling(request)
    cabin = LADDER[min(LADDER.index(request["requested_cabin"]), LADDER.index(top))]
    columns = {"business": ("business_fare_cents", "_CB"), "premium_economy": ("cp_fare_cents", "_CP")}
    while cabin != "economy" and award[columns[cabin][0]] is None:
        cabin = LADDER[LADDER.index(cabin) - 1]
    if cabin != "economy":
        fare_type, fare = columns[cabin][1], award[columns[cabin][0]]
    elif request["ca_seats_available"] and award["ca_fare_cents"] is not None:
        fare_type, fare = "_CA", award["ca_fare_cents"]
    else:
        fare_type, fare = "YCA", award["yca_fare_cents"]
    answer = {
        "decision": "use_contract_fare",
        "carrier": award["airline"],
        "fare_type": fare_type,
        "fare_cents": fare,
        "max_authorizable_cabin": top,
        "mie_total_cents": mie(request["per_diem"]),
    }
    offer = request["public_fare_offer"]
    if (
        offer is not None
        and cabin == "economy"
        and not offer["restricted_to_government"]
        and offer["fare_cents"] < fare
        and offer["fare_cents"] + offer["added_trip_costs_cents"] < fare
    ):
        answer.update(decision="use_non_contract_fare", carrier=offer["carrier"], fare_type="non_contract", fare_cents=offer["fare_cents"])
    return calls, answer
