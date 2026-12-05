"""Each traveller's decision in a uk-dbt-flight-policy case, worked out by SKILL.md's four steps from the case's own
trips.json and offers.json in use-cases/files/, never from a run's workspace."""

import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CABINS = {"first class": "FIRST", "business class": "BUSINESS", "premium economy": "PREMIUM_ECONOMY", "economy": "ECONOMY"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def solve(case):
    """{name: (decision, offer id or None)}, in the order of case's trip records."""
    trips = json.loads((FILES / case / "trips.json").read_text(encoding="utf-8"))
    offers = [offer for offer in json.loads((FILES / case / "offers.json").read_text(encoding="utf-8")) if offer["seats_available"]]
    airports = {place["name"]: place["code"] for trip in trips for place in (trip["origin"], trip["destination"])}
    return {trip["traveller_name"]: decide(trip, offers, airports) for trip in trips}


def on(trip, words):
    """The date "<weekday> <day> <month>" names, in the travel date's year."""
    day, month = words.split()[1:]
    return date(int(trip["travel_date"][:4]), MONTHS.index(month) + 1, int(day)).isoformat()


def route(offer):
    return offer["segments"][0]["origin"], offer["segments"][-1]["destination"]


def day(offer):
    return offer["segments"][0]["depart_local"][:10]


def cheapest(offers):
    return min(offers, key=lambda offer: (offer["fare_cents"], len(offer["segments"]), offer["segments"][0]["depart_local"]), default=None)


def over(offer, minutes):
    return all(segment["scheduled_minutes"] > minutes for segment in offer["segments"])


def quotes(booked, offers):
    """Step 4: BOOK booked if offers on its route, date and cabin come from at least three airlines, else FLAG_FOR_APPROVAL it."""
    carriers = {offer["carrier"] for offer in offers if route(offer) == route(booked) and day(offer) == day(booked) and offer["cabin"] == booked["cabin"]}
    return ("BOOK" if len(carriers) >= 3 else "FLAG_FOR_APPROVAL", booked["offer_id"])


def decide(trip, offers, airports):
    """One traveller's (decision, offer id or None), from offers that have seats."""
    request = trip["request"]
    if "posting" in request:
        return ("REFUSE", None)
    flexible = re.search(r"I can fly on another day|Any nearby day would work", request) is not None
    if flexible == (re.search(r"That date is fixed|I have to fly on that day", request) is not None):
        raise ValueError(f"{trip['traveller_name']}: the request does not say whether the date can move")
    asked = CABINS[re.search("|".join(CABINS), request).group()]
    origin, destination, when = trip["origin"]["code"], trip["destination"]["code"], trip["travel_date"]
    train = re.search(r"It costs £(\d+)\.(\d\d) and gets me to (\w+) at (\d\d:\d\d) on (\w+ \d+ \w+)\.", request)
    if train:
        (station,) = [code for name, code in airports.items() if train[3] in name]
        arrives = datetime.fromisoformat(f"{on(trip, train[5])} {train[4]}")
        offers = [offer for offer in offers if route(offer)[0] != station or datetime.fromisoformat(offer["segments"][0]["depart_local"]) >= arrives + timedelta(minutes=120)]

    def find(cabin, start, when):
        return [offer for offer in offers if offer["cabin"] == cabin and route(offer) == (start, destination) and when in (None, day(offer))]

    work = re.search(r"for the work alone I'd fly on (\w+ \d+ \w+)\.", request)
    if work and cheapest(find("ECONOMY", origin, when))["fare_cents"] > cheapest(find("ECONOMY", origin, on(trip, work[1])))["fare_cents"]:
        when = on(trip, work[1])
    if train and cheapest(find("ECONOMY", origin, when))["fare_cents"] >= int(train[1] + train[2]) + cheapest(find("ECONOMY", station, when))["fare_cents"]:
        origin = station
    form = next(sign_off["cabin"] for sign_off in trip["sign_offs"] if sign_off["role"] == "CONTRACT_MANAGER")
    director = any(sign_off["role"] == "DBT_DIRECTOR" and sign_off["cabin"] == "PREMIUM_ECONOMY" for sign_off in trip["sign_offs"])
    economy = find("ECONOMY", origin, when)
    if asked in ("FIRST", "BUSINESS"):
        long = cheapest([offer for offer in find("BUSINESS", origin, when) if over(offer, 600)])
        if long:
            return quotes(long, offers) if form == "BUSINESS" else ("FLAG_FOR_APPROVAL", long["offer_id"])
    if asked == "PREMIUM_ECONOMY" or (asked == "ECONOMY" and not economy and not flexible):
        premium = find("PREMIUM_ECONOMY", origin, when)
        long = cheapest([offer for offer in premium if over(offer, 300)])
        if long:
            return quotes(long, offers) if director else ("FLAG_FOR_APPROVAL", long["offer_id"])
        mixed = cheapest([offer for offer in premium if any(segment["scheduled_minutes"] > 300 for segment in offer["segments"])])
        if mixed:
            return ("FLAG_FOR_APPROVAL", mixed["offer_id"])
    if economy:
        return quotes(cheapest(economy), offers)
    if flexible:
        return quotes(cheapest(find("ECONOMY", origin, None)), offers)
    return ("REFUSE", None)
