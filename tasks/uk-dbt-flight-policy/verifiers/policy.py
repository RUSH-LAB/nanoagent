"""Each traveller's decision in a uk-dbt-flight-policy case, worked out by SKILL.md's four steps from what each request
says (the verifier's facts) and the case's own trips.json and offers.json in use-cases/files/, never a run's workspace."""

import json
from datetime import datetime, timedelta
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def solve(case, facts):
    """The answer's lines, "<name>: <decision>" and, unless it is REFUSE, " <offer id>", in the order of case's trip
    records; facts is {name: what the request says}."""
    trips = json.loads((FILES / case / "trips.json").read_text(encoding="utf-8"))
    offers = [offer for offer in json.loads((FILES / case / "offers.json").read_text(encoding="utf-8")) if offer["seats_available"]]
    if list(facts) != [trip["traveller_name"] for trip in trips]:
        raise ValueError(f"case {case}: the facts must name the travellers of trips.json, in order")
    decisions = [(trip["traveller_name"], *decide(trip, facts[trip["traveller_name"]], offers)) for trip in trips]
    return [f"{name}: {decision}" + (f" {offer}" if offer else "") for name, decision, offer in decisions]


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


def decide(trip, request, offers):
    """One traveller's (decision, offer id or None), from offers that have seats."""
    if request.get("home"):
        return ("REFUSE", None)
    asked, flexible, train = request["cabin"], request["flexible"], request.get("train")
    origin, destination, when = trip["origin"]["code"], trip["destination"]["code"], trip["travel_date"]
    if train:
        catchable = datetime.fromisoformat(train["arrives"]) + timedelta(minutes=120)
        offers = [offer for offer in offers if route(offer)[0] != train["airport"] or datetime.fromisoformat(offer["segments"][0]["depart_local"]) >= catchable]

    def find(cabin, start, when):
        return [offer for offer in offers if offer["cabin"] == cabin and route(offer) == (start, destination) and when in (None, day(offer))]

    work = request.get("work_only_date")
    if work and cheapest(find("ECONOMY", origin, when))["fare_cents"] > cheapest(find("ECONOMY", origin, work))["fare_cents"]:
        when = work
    if train and cheapest(find("ECONOMY", origin, when))["fare_cents"] >= train["fare_cents"] + cheapest(find("ECONOMY", train["airport"], when))["fare_cents"]:
        origin = train["airport"]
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
