"""Each traveller's decision in a uk-dbt-flight-policy case, worked out by SKILL.md's four steps from what each request
says (the verifier's facts) and the case's own travel_requests.csv (the request log's export) and search_results.csv
(the booking tool's export) in use-cases/files/, never a run's workspace."""

import csv
from datetime import datetime, timedelta
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CABIN = {"Economy": "ECONOMY", "Premium Economy": "PREMIUM_ECONOMY", "Business": "BUSINESS", "First": "FIRST"}


def solve(case, facts):
    """The answer's lines, "<name>: <decision>" and, unless it is REFUSE, " <offer id>", in the order of case's trip
    records; facts is {name: what the request says}."""
    trips = [{"traveller_name": row["Traveller"], "origin": row["From"], "destination": row["To"], "travel_date": row["Travel date"],
              "form": CABIN[row["Pre-expense authorisation"]], "director": CABIN.get(row["Director's authority"])}
             for row in rows(case, "travel_requests.csv")]
    offers = [offer for offer in read_offers(case) if offer["seats_available"]]
    if list(facts) != [trip["traveller_name"] for trip in trips]:
        raise ValueError(f"case {case}: the facts must name the travellers of travel_requests.csv, in order")
    decisions = [(trip["traveller_name"], *decide(trip, facts[trip["traveller_name"]], offers)) for trip in trips]
    return [f"{name}: {decision}" + (f" {offer}" if offer else "") for name, decision, offer in decisions]


def rows(case, name):
    with open(FILES / case / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def read_offers(case):
    """Every option of search_results.csv, one row per flight, an option's rows together."""
    groups = {}
    for row in rows(case, "search_results.csv"):
        groups.setdefault(row["Option"], []).append(row)
    return [{"offer_id": option, "carrier": flights[0]["Airline"], "cabin": CABIN[flights[0]["Cabin"]],
             "fare_cents": round(float(flights[0]["Fare (GBP)"]) * 100), "seats_available": flights[0]["Availability"] == "Available",
             "segments": [{"origin": row["From"], "destination": row["To"], "depart_local": row["Departs"],
                           "scheduled_minutes": minutes(row["Duration"])} for row in flights]}
            for option, flights in groups.items()]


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
    origin, destination, when = trip["origin"], trip["destination"], trip["travel_date"]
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
    form = trip["form"]
    director = trip["director"] == "PREMIUM_ECONOMY"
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
