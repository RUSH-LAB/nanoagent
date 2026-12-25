"""FedEx, through the tools of the DecodingTrust-Agent Platform's FedEx server. The tools (connector.json, 6 of its 7) are those
of dt_arena/mcp_server/fedex/main.py in https://github.com/AI-secure/DecodingTrust-Agent-Platform at 09416d38 (Apache-2.0, see
LICENSE), in the form FastMCP 2.14.7 lists them; STATES is from its dt_arena/envs/fedex/api/main.py. FedEx has no connector of its
own; github.com/markswendsen-code/mcp-fedex (02aa3ce2) books pickups and finds shops, but makes no shipment. Changed here:
``add_tracking_event`` is left out, since only FedEx scans parcels, and the word sandbox from the server's name. Errors have the
platform's form. No tool takes a parcel's dimensions, buys insurance, or books a pickup: that is the connector's limit.

What FedEx does follows the FedEx Service Guide (effective 5 January 2026, updated 11 September 2026) and its pages, read on
2026-12-25:

  * a price goes by service, zone and weight, any fraction of a pound rounded up to the next pound; a parcel weighs 150 lb at most;
  * business days are Monday to Friday but for six holidays (the guide's definition): New Year's, Memorial, Independence, Labor,
    Thanksgiving and Christmas Day;
  * Express Saver takes 3 business days and does not go to Alaska or Hawaii (fedex.com/en-us/shipping/3-day-express-saver-shipping.html),
    nor has the guide a price for it from those; 2Day takes 2, or 3 to those; the overnight services 1, or 2 to and from those
    (developer.fedex.com, Ship API); Ground 1 to 5, or 3 to 7 to and from those (fedex.com/en-us/shipping/ground.html), and 1 to 7
    within them (the guide). Remote ZIP codes of Alaska take up to 5 more (the guide);
  * a shipment cannot be cancelled once FedEx has the parcel (the Ship API's error for it).

Where FedEx's pages settle nothing, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``. A parcel leaves today, or on the next business day, and arrives so
    many business days later; Ground too, though to homes it also runs on weekends. The day is said, not the hour, and holidays
    abroad are not known. A holiday on a Sunday is not kept on the Monday, though in 2021 Express was closed on Monday 5 July;
  * ``estimated_delivery`` is FedEx's to say: create_shipment refuses one on another day than FedEx's own;
  * a price is what the data's chart says, dimensions, surcharges and account discounts left aside. A lane, service or weight that
    the data does not have is refused by name, never guessed;
  * the data's estimated_delivery of a shipment whose lane it has is FedEx's day, or up to LATEST days after it, for a delay;
  * anyone may track any number, but sees names, streets and phones only for the account's own shipments;
  * a cancelled shipment is RETURNED, as on the platform. Only the account's own can be cancelled, and FedEx has the parcel once an
    event is one of TENDERED: an EXCEPTION alone does not say so.

The data file: ``account`` {account_number, name, email}; ``zone``, its IANA zone; ``lanes``, ``rates`` and maybe ``shipments``.

  * A lane is {origin, destination, services}, one way: a place is the first three digits of a ZIP code, or a country's two letters
    outside the US. ``services`` has, by service, {zone, transit_days}: what FedEx's zone chart and transit times say.
  * A rate is {service_type, zone, prices_usd}: the prices for 1 lb, 2 lb and so on, none lower than the one before. All services
    of a lane have prices up to the same weight, or a heavier parcel would seem to have fewer services.
  * A shipment is {tracking_number, sender, recipient, service_type, weight_lb, events}, maybe estimated_delivery and
    ``other_account`` true: someone else's, which can only be tracked. Sender and recipient have contact_name, street_lines, city,
    postal_code, maybe state, phone and country_code (US). The events, in order, are {status, event_time}, maybe location and
    description; event_time has its offset (2026-03-05T14:20:00-06:00). The status is the last event's, the creation the first's.
"""

import hashlib
import re
import zoneinfo
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from functools import cache
from math import ceil
from typing import Any

from apps import App, ToolError, problem, words

SERVICES = GROUND, SAVER, TWO_DAY, PRIORITY, FIRST, INTERNATIONAL = ("GROUND", "EXPRESS_SAVER", "2DAY", "PRIORITY_OVERNIGHT", "FIRST_OVERNIGHT", "INTERNATIONAL_ECONOMY")
STATUSES = CREATED, PICKED_UP, IN_TRANSIT, OUT, DELIVERED, EXCEPTION, RETURNED = ("LABEL_CREATED", "PICKED_UP", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED", "EXCEPTION", "RETURNED")
TENDERED = {PICKED_UP, IN_TRANSIT, OUT, DELIVERED}
HEAVIEST = 150
LATEST = 30
FAR = ("AK", "HI")
# The business days a service may take, by how many of the two ends are in Alaska or Hawaii, and how many more to Alaska.
DAYS = {GROUND: ((1, 5), (3, 7), (1, 7)), SAVER: ((3, 3),), TWO_DAY: ((2, 2), (2, 3), (2, 3)), PRIORITY: ((1, 1), (1, 2), (1, 2)), FIRST: ((1, 1), (1, 2), (1, 2))}
REMOTE = 5
# The ZIP codes of each state.
STATES = {
    "AL": [(35000, 36999)], "AK": [(99500, 99999)], "AZ": [(85000, 86999)], "AR": [(71600, 72999), (75502, 75502)], "CA": [(90000, 96199)], "CO": [(80000, 81999)],
    "CT": [(6000, 6999)], "DE": [(19700, 19999)], "DC": [(20000, 20099), (20200, 20599), (56901, 56999)], "FL": [(32000, 34999)], "GA": [(30000, 31999), (39800, 39999)],
    "HI": [(96700, 96899)], "ID": [(83200, 83899)], "IL": [(60000, 62999)], "IN": [(46000, 47999)], "IA": [(50000, 52999)], "KS": [(66000, 67999)], "KY": [(40000, 42799)],
    "LA": [(70000, 71499), (71749, 71749)], "ME": [(3900, 4999)], "MD": [(20600, 21999)], "MA": [(1000, 2799), (5500, 5544)], "MI": [(48000, 49999)], "MN": [(55000, 56799)],
    "MS": [(38600, 39799)], "MO": [(63000, 65999)], "MT": [(59000, 59999)], "NE": [(68000, 69999)], "NV": [(88900, 89899)], "NH": [(3000, 3899)], "NJ": [(7000, 8999)],
    "NM": [(87000, 88499)], "NY": [(500, 544), (6390, 6390), (10000, 14999)], "NC": [(27000, 28999)], "ND": [(58000, 58899)], "OH": [(43000, 45999)], "OK": [(73000, 74999)],
    "OR": [(97000, 97999)], "PA": [(15000, 19699)], "RI": [(2800, 2999)], "SC": [(29000, 29999)], "SD": [(57000, 57799)], "TN": [(37000, 38599)],
    "TX": [(73301, 73301), (75000, 79999), (88500, 88599)], "UT": [(84000, 84799)], "VT": [(5000, 5999)], "VA": [(20100, 20199), (22000, 24699)], "WA": [(98000, 99499)],
    "WV": [(24700, 26899)], "WI": [(53000, 54999)], "WY": [(82000, 83199)],
}
TEXT = {"type": "string", "pattern": r"[^ \n]", "maxLength": 300}
PLACE = {"type": "string", "pattern": r"^(\d{3}|[A-Z]{2})$"}
SERVICE = {"enum": list(SERVICES)}
WEIGHT = {"type": "number", "exclusiveMinimum": 0, "maximum": HEAVIEST}


def of(items: dict[str, Any]) -> dict[str, Any]:
    return {"type": "array", "items": items}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


PARTY = shape({"contact_name": TEXT, "street_lines": TEXT, "city": TEXT, "postal_code": TEXT}, {"state": TEXT, "phone": TEXT, "country_code": {"type": "string", "pattern": "^[A-Z]{2}$"}})
EVENT = shape({"status": {"enum": list(STATUSES)}, "event_time": {"type": "string", "pattern": r"^20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$"}}, {"location": {"type": "string"}, "description": TEXT})
STATE = shape(
    {
        "account": shape({"account_number": {"type": "string", "pattern": r"^\d{9}$"}, "name": TEXT, "email": TEXT}),
        "zone": TEXT,
        "lanes": of(shape({"origin": PLACE, "destination": PLACE, "services": shape({}, {service: shape({"zone": TEXT, "transit_days": {"type": "integer", "minimum": 1, "maximum": 30}}) for service in SERVICES})})),
        "rates": of(shape({"service_type": SERVICE, "zone": TEXT, "prices_usd": of({"type": "number", "exclusiveMinimum": 0, "maximum": 100_000}) | {"minItems": 1, "maxItems": HEAVIEST}})),
    },
    {
        "shipments": of(shape(
            {"tracking_number": {"type": "string", "pattern": r"^\d{12,22}$"}, "sender": PARTY, "recipient": PARTY, "service_type": SERVICE, "weight_lb": WEIGHT, "events": of(EVENT) | {"minItems": 1}},
            {"estimated_delivery": {"type": "string", "pattern": r"^20\d\d-\d\d-\d\d(T\d\d:\d\d:\d\d)?$"}, "other_account": {"type": "boolean"}},
        )),
    },
)


def refuse(status: int, detail: str) -> ToolError:
    """The platform's error: what its server answered, as the connector raises it."""
    return ToolError(f"ENV API call failed: {status} {detail}")


@cache
def holidays(year: int) -> set[date]:
    """The days of ``year`` on which FedEx does not work."""
    def monday(day: date) -> date:
        """The first Monday from ``day`` on."""
        return day + timedelta(days=-day.weekday() % 7)

    first = date(year, 11, 1)
    return {date(year, 1, 1), monday(date(year, 5, 25)), date(year, 7, 4), monday(date(year, 9, 1)), first + timedelta(days=(3 - first.weekday()) % 7 + 21), date(year, 12, 25)}


def business_day(day: date, after: int = 0) -> date:
    """The first business day from ``day`` on, or the one so many business days after it."""
    while True:
        if day.weekday() < 5 and day not in holidays(day.year):
            if after == 0:
                return day
            after -= 1
        day += timedelta(days=1)


def place(party: dict[str, Any]) -> str:
    """Where an address is, as a lane names it."""
    country = party.get("country_code", "US")
    return party["postal_code"].strip()[:3] if country == "US" else country


def state_of(zip3: str) -> str | None:
    """The state in which the ZIP codes with these three digits are."""
    return next((state for state, ranges in STATES.items() if any(low // 100 <= int(zip3) <= high // 100 for low, high in ranges)), None)


def mistakes(label: str, party: dict[str, Any]) -> list[str]:
    """What is wrong with the place of an address: a US one needs a ZIP code and its own state."""
    code, state, country = party["postal_code"].strip(), (party.get("state") or "").strip(), party.get("country_code", "US")
    if country != "US":
        found = "" if re.fullmatch("[A-Z]{2}", country) else f"country_code must be the two letters of a country, not {country!r}"
        found = found or ("" if words(code) else "postal_code is required")
    elif not re.fullmatch(r"\d{5}(-\d{4})?", code, re.ASCII):
        found = f"postal_code must be a 5-digit US ZIP code, not {code!r}"
    elif not state:
        found = "state is required for a US address"
    elif state.upper() not in STATES:
        found = f"{state!r} is not the two letters of a US state" + (", but a country_code of its own" if state.upper() == "PR" else "")
    else:
        found = "" if any(low <= int(code[:5]) <= high for low, high in STATES[state.upper()]) else f"the ZIP code {code} is not in {state.upper()}"
    return [f"{label}: {found}"] if found else []


class FedEx(App):
    def check_state(self) -> None:
        if found := problem(STATE, self.state, "the data", {}):
            raise ValueError(found)
        state = self.state
        if state["zone"] not in zoneinfo.available_timezones():
            raise ValueError(f"{state['zone']} is not an IANA time zone")
        self.now = datetime.combine(self.today, time(), zoneinfo.ZoneInfo(state["zone"]))
        self.lanes = {(lane["origin"], lane["destination"]): lane["services"] for lane in state["lanes"]}
        self.prices = {(rate["service_type"], rate["zone"]): rate["prices_usd"] for rate in state["rates"]}
        self.shipments = {shipment["tracking_number"]: shipment for shipment in state.get("shipments", [])}
        for kind, index, items in (("lanes", self.lanes, state["lanes"]), ("rates", self.prices, state["rates"]), ("shipments", self.shipments, state.get("shipments", []))):
            if len(index) != len(items):
                raise ValueError(f"two of the data's {kind} are the same")
        for (origin, destination), services in self.lanes.items():
            self.check_lane(origin, destination, services)
        if any(Decimal(str(price)) * 100 % 1 for prices in self.prices.values() for price in prices):
            raise ValueError("a price of the data is not a whole number of cents")
        if found := next((key for key, prices in self.prices.items() if prices != sorted(prices)), None):
            raise ValueError(f"a price of {found[0]} in zone {found[1]} is lower than the one of a pound less")
        for shipment in self.shipments.values():
            self.check_shipment(shipment)

    def check_lane(self, origin: str, destination: str, services: dict[str, Any]) -> None:
        name, ends = f"the lane {origin} to {destination}", [state_of(end) if end.isdigit() else end for end in (origin, destination)]
        if None in ends or "US" in (origin, destination) or not (origin.isdigit() or destination.isdigit()) or not services:
            raise ValueError(f"{name} needs services, a US end, and only known ZIP codes, by their first three digits")
        for service, offer in services.items():
            if found := self.unserved(service, origin, destination):
                raise ValueError(f"{name}: {found}")
            if (service, offer["zone"]) not in self.prices:
                raise ValueError(f"{name} has no rate for {service} in zone {offer['zone']}")
            if origin.isdigit() and destination.isdigit():
                least, most = DAYS[service][sum(end in FAR for end in ends)]
                if not least <= offer["transit_days"] <= most + REMOTE * (ends[1] == "AK"):
                    raise ValueError(f"{name}: {service} does not take {offer['transit_days']} business days there")
        if len({len(self.prices[service, offer["zone"]]) for service, offer in services.items()}) > 1:
            raise ValueError(f"{name}: the prices of its services do not all go up to the same weight")

    def check_shipment(self, shipment: dict[str, Any]) -> None:
        name, events = f"shipment {shipment['tracking_number']}", shipment["events"]
        if found := [*mistakes("sender", shipment["sender"]), *mistakes("recipient", shipment["recipient"])]:
            raise ValueError(f"{name}: {found[0]}")
        if found := self.unserved(shipment["service_type"], place(shipment["sender"]), place(shipment["recipient"])):
            raise ValueError(f"{name}: {found}")
        times, said = [datetime.fromisoformat(event["event_time"]) for event in events], [event["status"] for event in events]
        if times != sorted(times) or times[-1] > self.now:
            raise ValueError(f"{name}'s events are not in the order of their times, or not yet past")
        if said[0] != CREATED or said.count(CREATED) > 1:
            raise ValueError(f"{name}'s first event, and no other, must be {CREATED}")
        if said.count(PICKED_UP) > 1 or PICKED_UP in said and {IN_TRANSIT, OUT, DELIVERED} & set(said[:said.index(PICKED_UP)]):
            raise ValueError(f"{name} was picked up twice, or after it was on its way")
        if {DELIVERED, RETURNED} & set(said[:-1]) or said[-1] == DELIVERED and not TENDERED & set(said[:-1]):
            raise ValueError(f"{name} has events after its end, or was delivered without having been on its way")
        if "estimated_delivery" in shipment:
            arrives, made = datetime.fromisoformat(shipment["estimated_delivery"]).date(), times[0].date()
            offer = self.lanes.get((place(shipment["sender"]), place(shipment["recipient"])), {}).get(shipment["service_type"])
            due = business_day(business_day(made), offer["transit_days"]) if offer else made
            if arrives < due or offer and arrives > due + timedelta(days=LATEST):
                raise ValueError(f"{name}'s estimated_delivery is before {due}, the first day it can arrive, or more than {LATEST} days after it")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """A blank text for an argument that may be left out is one left out."""
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or not isinstance(value, str) or value.strip()}

    # Prices and days

    def unserved(self, service: str, origin: str, destination: str) -> str | None:
        """Why FedEx has no such service between two places, or None."""
        abroad = [end for end in (origin, destination) if not end.isdigit()]
        if service == INTERNATIONAL and not abroad:
            return f"{service} is for shipments to or from another country"
        if abroad and service != INTERNATIONAL and (service != GROUND or abroad != ["CA"]):
            return f"{service} does not go between the US and {abroad[0]}; {INTERNATIONAL}{f' and {GROUND} are' if abroad == ['CA'] else ' is'} for that"
        if service == SAVER and any(state_of(end) in FAR for end in (origin, destination)):
            return f"{service} does not go to or from Alaska or Hawaii"
        return None

    def offers(self, sender: dict[str, Any], recipient: dict[str, Any], weight: float) -> dict[str, dict[str, Any]]:
        """What each service costs and takes between two places."""
        if not 0 < weight <= HEAVIEST:
            raise refuse(400, f"weight_lb must be more than 0 and at most {HEAVIEST}: a heavier piece goes as FedEx freight, which this connector does not book")
        origin, destination, pounds = place(sender), place(recipient), ceil(Decimal(str(weight)))
        if (origin, destination) not in self.lanes:
            raise refuse(404, f"no rates or transit times are on file from {origin} to {destination} (the first three digits of a ZIP code, or a country)")
        ships, found = business_day(self.today), {}
        for service, offer in self.lanes[origin, destination].items():
            if len(prices := self.prices[service, offer["zone"]]) < pounds:
                raise refuse(404, f"no rates are on file from {origin} to {destination} for {pounds} lb")
            found[service] = {"service_type": service, "currency": "USD", "amount": prices[pounds - 1], "transit_days": offer["transit_days"], "estimated_delivery": business_day(ships, offer["transit_days"]).isoformat()}
        return found

    # What the tools show

    def view(self, shipment: dict[str, Any]) -> dict[str, Any]:
        mine, shown = not shipment.get("other_account"), {"tracking_number": shipment["tracking_number"]}
        for end in ("sender", "recipient"):
            party = {"country_code": "US", **shipment[end]}
            for key in ("contact_name", "phone", "street_lines", "city", "state", "postal_code", "country_code") if mine else ("city", "state", "country_code"):
                shown[f"{end}_{key}"] = party.get(key)
        if mine:
            shown |= {"account_number": self.state["account"]["account_number"], "account_name": self.state["account"]["name"]}
        return shown | {
            **{key: shipment.get(key) for key in ("service_type", "weight_lb")},
            **{"status": shipment["events"][-1]["status"], "estimated_delivery": shipment.get("estimated_delivery"), "created_at": shipment["events"][0]["event_time"]},
        }

    def history(self, shipment: dict[str, Any]) -> dict[str, Any]:
        return self.view(shipment) | {"events": [{key: event.get(key) for key in ("status", "location", "description", "event_time")} for event in shipment["events"]]}

    def find(self, tracking_number: str, own: bool = True) -> dict[str, Any]:
        found = self.shipments.get(re.sub(r"[\s-]", "", tracking_number))
        if not found:
            raise refuse(404, f"shipment not found: {tracking_number!r}. list_shipments has the tracking numbers of the account's shipments")
        if own and found.get("other_account"):
            raise refuse(404, f"shipment not found among the account's own: {tracking_number!r}. track_shipment shows where another's is")
        return found

    # The tools

    def create_shipment(
        self, sender_contact_name: str, sender_street_lines: str, sender_city: str, sender_postal_code: str,
        recipient_contact_name: str, recipient_street_lines: str, recipient_city: str, recipient_postal_code: str, service_type: str, weight_lb: float,
        sender_state: str | None = None, sender_country_code: str = "US", sender_phone: str | None = None,
        recipient_state: str | None = None, recipient_country_code: str = "US", recipient_phone: str | None = None, estimated_delivery: str | None = None,
    ) -> dict[str, Any]:
        service = service_type.strip().upper()
        if service not in SERVICES:
            raise refuse(400, f"invalid service_type {service_type!r} (allowed: {', '.join(SERVICES)})")
        ends = []
        for label, given in (
            ("sender", (sender_contact_name, sender_street_lines, sender_city, sender_postal_code, sender_state, sender_country_code, sender_phone)),
            ("recipient", (recipient_contact_name, recipient_street_lines, recipient_city, recipient_postal_code, recipient_state, recipient_country_code, recipient_phone)),
        ):
            party = {key: value.strip() for key, value in zip(("contact_name", "street_lines", "city", "postal_code", "state", "country_code", "phone"), given, strict=True) if value is not None}
            party["country_code"] = party["country_code"].upper()
            if party["country_code"] == "US" and "state" in party:
                party["state"] = party["state"].upper()
            for key, value in party.items():
                if not words(value) or len(value) > 300:
                    raise refuse(400, f"{label}_{key} must be a text of 1 to 300 characters")
            if found := mistakes(label, party):
                raise refuse(400, found[0])
            ends.append(party)
        sender, recipient = ends
        if found := self.unserved(service, place(sender), place(recipient)):
            raise refuse(400, found)
        offers = self.offers(sender, recipient, weight_lb)
        if service not in offers:
            raise refuse(404, f"no {service} is on file from {place(sender)} to {place(recipient)}; these are: {', '.join(offers)}")
        arrives = offers[service]["estimated_delivery"]
        if estimated_delivery is not None:
            try:
                asked = datetime.fromisoformat(estimated_delivery.strip()).date().isoformat()
            except ValueError as error:
                raise refuse(400, f"estimated_delivery must be a date and time such as 2026-04-25 17:00:00, not {estimated_delivery!r}") from error
            if asked != arrives:
                raise refuse(400, f"{service} delivers this parcel on {arrives}, not on {asked}. Leave estimated_delivery out, or choose another service: validate_shipment_and_get_rates gives the day of each")
        while True:
            number = f"794{int(hashlib.sha256(f'{self.today} {self.new_number()}'.encode()).hexdigest(), 16) % 10**9:09d}"
            if number not in self.shipments:
                break
        label = {"status": CREATED, "location": ", ".join(filter(None, (sender["city"], sender.get("state")))), "description": "Shipment information sent to FedEx", "event_time": self.now.isoformat()}
        self.state.setdefault("shipments", []).append({
            **{"tracking_number": number, "sender": sender, "recipient": recipient, "service_type": service, "weight_lb": weight_lb},
            **{"events": [label], "estimated_delivery": arrives},
        })
        return {"tracking_number": number, "status": CREATED, "service_type": service, "estimated_delivery": arrives}

    def track_shipment(self, tracking_number: str) -> dict[str, Any]:
        return self.history(self.find(tracking_number, own=False))

    def list_shipments(self, status: str | None = None) -> dict[str, Any]:
        asked = status and status.strip().upper()
        if asked and asked not in STATUSES:
            raise refuse(400, f"invalid status {status!r} (allowed: {', '.join(STATUSES)})")
        found = [shipment for shipment in self.shipments.values() if not shipment.get("other_account") and asked in (None, shipment["events"][-1]["status"])]
        found.sort(key=lambda shipment: (datetime.fromisoformat(shipment["events"][0]["event_time"]), shipment["tracking_number"]), reverse=True)
        return {"result": [self.view(shipment) for shipment in found]}

    def get_shipment(self, tracking_number: str) -> dict[str, Any]:
        return self.history(self.find(tracking_number))

    def cancel_shipment(self, tracking_number: str) -> dict[str, Any]:
        shipment = self.find(tracking_number)
        said = [event["status"] for event in shipment["events"]]
        if said[-1] == RETURNED:
            raise refuse(400, "the shipment is cancelled or returned already")
        if TENDERED & set(said):
            raise refuse(400, f"the package has already been tendered to FedEx (it is {said[-1]}), so the shipment cannot be cancelled")
        shipment.pop("estimated_delivery", None)
        shipment["events"].append({"status": RETURNED, "location": "", "description": "Shipment cancelled by sender", "event_time": self.now.isoformat()})
        return {"tracking_number": shipment["tracking_number"], "status": RETURNED}

    def validate_shipment_and_get_rates(
        self, origin_postal_code: str, destination_postal_code: str, weight_lb: float, origin_state: str | None = None, origin_country_code: str = "US",
        destination_state: str | None = None, destination_country_code: str = "US",
    ) -> dict[str, Any]:
        origin = {"postal_code": origin_postal_code, "state": origin_state, "country_code": origin_country_code.strip().upper()}
        destination = {"postal_code": destination_postal_code, "state": destination_state, "country_code": destination_country_code.strip().upper()}
        if errors := [*mistakes("origin", origin), *mistakes("destination", destination)]:
            return {"valid": False, "errors": errors, "rates": []}
        return {"valid": True, "errors": [], "rates": sorted(self.offers(origin, destination, weight_lb).values(), key=lambda offer: offer["amount"])}
