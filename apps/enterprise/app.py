"""Enterprise Rent-A-Car: rental locations, cars and their prices, and the user's bookings, in the United States and in US dollars.

The tools (connector.json) are 11 of the 15 of dt_arena/mcp_server/enterprise/main.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform (DTap) at 09416d38 (Apache-2.0, see LICENSE), with its names and arguments;
Enterprise has no connector of its own. The descriptions are DTap's, made to fit what is here. Left out: register and login, as the user
is signed in, and list_recent_searches and save_recent_search, which no errand needs. As at DTap no tool changes a booking: one cancels
it and books again.

What Enterprise does was read on 2026-12-25 in its own answers, under www.enterprise.com/en/car-rental-faqs/:

  * us-renter-requirements/car-rental-under-25: a driver is 21 or older, 18 in Michigan and New York. One under 25 pays a young renter
    fee for each day, which the location sets, and gets only some classes, neither premium nor luxury cars nor large SUVs; and
    us-renter-requirements/renting-passenger-vans: a van for 12 or 15 needs a driver of 25;
  * us-reservations/change-cancel-reservation: cancelling is free, unless the rental was prepaid: then $50 are kept, or $100 less than 24
    hours before pickup. After pickup only the location can help. What another website booked is cancelled there;
  * us-reservations/late-returns-policy: 29 minutes over a day are free, less than 2 1/2 hours cost hourly charges, more is a further day;
  * us-reservations/location-closed: an airport takes cars back after hours, another location only when it is open or has a drop box. The
    car is checked in on the next business day, and the renter is responsible for it until then;
  * us-general/one-way-car-rental-policy: only some locations take a car of another back, maybe for a drop charge, paid once;
  * us-general/unlimited-mileage: most classes have it; a large one has a limit, and each mile over it costs $0.10 to $0.25;
  * us-general/car-rental-discounts-and-promotions: one discount at a time. A company's needs its account number at booking.

Where these pages settle nothing, or this app is simpler, the choice made here is this:

  * now is midnight at the start of the run's date in the user's time zone. Every time is local to its location;
  * the days of a rental are counted on the clock of the pickup location, and what is over a day as for a late return. Hourly charges are
    never more than a day's; a rental is at least one day and at most 365;
  * the rate of the day of pickup is that of the whole rental. A discount is taken from the charge for the time, not from fees; tax is on
    all that is left. A promo code holds on the day of booking (as at DTap), and may ask for a number of days or a class;
  * paying now has a rate of its own, where a location has one. It is paid when booked, by the card in the user's profile, of which no tool
    tells more;
  * exactly 24 hours before pickup is not less than 24. No more is kept than was paid;
  * search_cars has no driver's age, so its prices are for the user as the driver, with their young renter fee. Whoever books for another
    driver gives that one's age, which DTap takes to be 25;
  * a location has one young renter fee for each age, where Enterprise has a higher one for trucks in Michigan and New York;
  * list_locations finds what has all the words of a search. When nothing has, partial_matches are those with the most of them;
  * a car is picked up only when the location is open. Drivers of 18 to 20 get the classes that those under 25 get;
  * the cars left are those of the location less the bookings here at the same time, so cancelling gives one back.

The data file, whose fields DATA has:

  * ``user``: maybe with plus_member_number, tier and points_balance of Enterprise Plus; ``timezone`` is the one of now;
  * ``locations``: ``hours`` has for each day of the week when it is open, [] when it is not: {"mon": [["07:30", "18:00"]], "sun": [], ...};
    a day ends at 24:00. closed_dates are holidays, after_hours_return a drop box. young_renter_fee_usd is for a day, by age;
    tax_percent is all taxes and surcharges in one;
  * ``vehicle_classes``: from_25_only for those a driver under 25 does not get;
  * ``rates``: for a location, a class and a mileage plan, by the day of pickup from from_date to to_date, both included. ``units`` are the
    cars there, the bookings not taken off; daily_cap has daily_miles and extra_mile_usd; without pay_now_daily_rate_usd nobody prepays;
  * ``drop_charges``: which location takes back the cars of which, and for how much, maybe 0;
  * ``promos`` and ``corporate_accounts``, whose number the case tells the agent, as no tool does;
  * ``bookings``, oldest first, as list_bookings shows them. ``status`` is confirmed before the pickup, active until the return, then
    completed, or cancelled, with cancelled_at in the user's time and, when prepaid, cancellation_fee_usd and refund_usd. booked_through
    names another website. The amounts may be of older rates, but each booking must be one that could be made, but
    for the opening hours, which are not checked; without_account true is one that somebody else made, which only lookup_booking finds.
"""

import re
import unicodedata
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

from apps import App, ToolError, hits, problem, terms

STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
    "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island",
    "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
FROM_18 = ("MI", "NY")
TEXT, COUNT = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "integer", "minimum": 0, "maximum": 10**6}
DAY, TIME = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$"}
MONEY, PERCENT, YES = {"type": "number", "minimum": 0, "maximum": 10**6}, {"type": "number", "minimum": 0, "maximum": 100}, {"type": "boolean"}
CODE, CLOCK = {"type": "string", "pattern": "^[A-Z0-9_-]+$"}, {"type": "string", "pattern": r"^([01]\d|2[0-3]):[0-5]\d$|^24:00$"}
EMAIL = {"type": "string", "pattern": r"^[^@\s,;<>.]+(\.[^@\s,;<>.]+)*@[^@\s,;<>.]+(\.[^@\s,;<>.]+)+$"}
PHONE = {"type": "string", "pattern": r"^(\+|\(|\+\()?\d[\d ().-]+\d$"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, **maybe: dict) -> dict:
    return {"type": "array", "items": record(needed, **maybe)}


DATA = record({
    "user": record(
        {"first_name": TEXT, "last_name": TEXT, "email": EMAIL, "phone": PHONE, "date_of_birth": DAY, "timezone": TEXT},
        plus_member_number=TEXT, tier=one("Plus", "Silver", "Gold", "Platinum"), points_balance=COUNT,
    ),
    "locations": rows(
        {
            "code": CODE, "name": TEXT, "type": one("airport", "neighborhood", "downtown"), "address": TEXT, "city": TEXT, "state": one(*STATES),
            "phone": PHONE, "timezone": TEXT, "hours": record({day: {"type": "array", "items": {"type": "array", "items": CLOCK, "minItems": 2, "maxItems": 2}} for day in DAYS}),
            "young_renter_fee_usd": record({"21-24": MONEY}, **{"18-20": MONEY}), "tax_percent": PERCENT,
        },
        closed_dates={"type": "array", "items": DAY}, after_hours_return=YES,
    ),
    "vehicle_classes": rows(
        {"code": CODE, "name": TEXT, "example_model": TEXT, "category": one("cars", "suvs", "trucks", "vans", "luxury"), "transmission": TEXT, "seats": COUNT, "bags": COUNT, "doors": COUNT},
        mpg=TEXT, from_25_only=YES,
    ),
    "rates": rows(
        {
            "location_code": CODE, "vehicle_class_code": CODE, "mileage_plan": one("unlimited", "daily_cap"), "from_date": DAY, "to_date": DAY,
            "daily_rate_usd": MONEY, "hourly_rate_usd": MONEY, "units": COUNT,
        },
        pay_now_daily_rate_usd=MONEY, daily_miles=COUNT, extra_mile_usd=MONEY,
    ),
    "drop_charges": rows({"pickup_location_code": CODE, "return_location_code": CODE, "usd": MONEY}),
    "promos": rows(
        {"code": CODE, "description": TEXT, "discount_type": one("percent", "flat"), "discount_value": MONEY, "valid_from": DAY, "valid_to": DAY},
        minimum_days=COUNT, vehicle_class_codes={"type": "array", "items": CODE},
    ),
    "corporate_accounts": rows({"number": CODE, "company": TEXT, "discount_percent": PERCENT}),
    "bookings": rows(
        {
            "booking_id": TEXT, "confirmation_code": CODE, "status": one("confirmed", "active", "completed", "cancelled"), "booked_on": DAY,
            "driver_first_name": TEXT, "driver_last_name": TEXT, "driver_age": COUNT, "contact_email": EMAIL, "contact_phone": PHONE,
            "pickup_location_code": CODE, "return_location_code": CODE, "pickup_at": TIME, "return_at": TIME, "vehicle_class_code": CODE,
            "mileage_plan": one("unlimited", "daily_cap"), "payment_method": one("pay_later", "pay_now"), "rental_days": COUNT, "daily_rate_usd": MONEY,
            "extra_hours": COUNT, "extra_hours_usd": MONEY, "discount_usd": MONEY, "young_renter_fee_usd": MONEY, "drop_charge_usd": MONEY, "taxes_usd": MONEY, "total_usd": MONEY,
        },
        daily_miles=COUNT, extra_mile_usd=MONEY, promo_code=CODE, corporate_account=CODE, booked_through=TEXT, without_account=YES,
        cancelled_at=TIME, cancellation_fee_usd=MONEY, refund_usd=MONEY,
    ),
})


def cents(amount: object) -> Decimal:
    return Decimal(str(amount)).quantize(Decimal("0.01"), ROUND_HALF_UP)


def same(text: str) -> str:
    """What two names are compared by: neither case, accents nor spaces."""
    return " ".join("".join(sign for sign in unicodedata.normalize("NFKD", text) if not unicodedata.combining(sign)).casefold().split())


def part_cents(value: object, name: str = "") -> bool:
    """Whether an amount of dollars in the data has a part of a cent."""
    if isinstance(value, dict):
        return any(part_cents(inner, name if name.endswith("usd") else field) for field, inner in value.items())
    if isinstance(value, list):
        return any(part_cents(inner) for inner in value)
    return name.endswith("usd") and cents(value) != Decimal(str(value))


def total(charges: dict) -> Decimal:
    """What a rental costs, from its parts."""
    time = cents(charges["daily_rate_usd"]) * charges["rental_days"] + cents(charges["extra_hours_usd"])
    return time - cents(charges["discount_usd"]) + sum(cents(charges[part]) for part in ("young_renter_fee_usd", "drop_charge_usd", "taxes_usd"))


class Enterprise(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)

        def need(right: object, wrong: str) -> None:
            if not right:
                raise ValueError(f"the data: {wrong}")

        def keyed(rows: str, field: str) -> dict[str, dict]:
            found = {row[field].casefold(): row for row in self.state[rows]}
            need(len(found) == len(self.state[rows]), f"two of {rows} have the same {field}")
            return found

        need(not part_cents(self.state), "an amount in dollars has a part of a cent")
        user = self.state["user"]
        self.locations, self.classes = keyed("locations", "code"), keyed("vehicle_classes", "code")
        self.promos, self.accounts = keyed("promos", "code"), keyed("corporate_accounts", "number")
        self.bookings, by_id = keyed("bookings", "confirmation_code"), keyed("bookings", "booking_id")
        need(not set(self.bookings) & set(by_id), "a booking_id is a confirmation_code too")
        for named in (user, *self.state["locations"]):
            try:
                ZoneInfo(named["timezone"])
            except (KeyError, ValueError, OSError):
                raise ValueError(f"the data: {named['timezone']} is no time zone") from None
        self.now = self.instant(datetime(self.today.year, self.today.month, self.today.day), user["timezone"])
        need(date.fromisoformat(user["date_of_birth"]) <= self.today, "the user's date_of_birth is after the run's date")
        for place in self.state["locations"]:
            spans = [span for day in DAYS for span in place["hours"][day]]
            need(all(opens < closes for opens, closes in spans), f"{place['code']}: its hours end before they begin; what is open past midnight goes on under the next day")
            need(all(date.fromisoformat(day) for day in place.get("closed_dates", [])), "")
            need(place["state"] not in FROM_18 or "18-20" in place["young_renter_fee_usd"], f"{place['code']}: drivers of 18 to 20 need a young_renter_fee_usd in {place['state']}")
        for at, rate in enumerate(self.state["rates"]):
            name = f"rates[{at}]"
            need(rate["location_code"].casefold() in self.locations and rate["vehicle_class_code"].casefold() in self.classes, f"{name}: there is no such location or class")
            need(date.fromisoformat(rate["from_date"]) <= date.fromisoformat(rate["to_date"]), f"{name}: it ends before it begins")
            need({"daily_miles", "extra_mile_usd"} & set(rate) == ({"daily_miles", "extra_mile_usd"} if rate["mileage_plan"] == "daily_cap" else set()), f"{name}: daily_miles and extra_mile_usd are for daily_cap, both")
            for other in self.state["rates"][:at]:
                alike = all(rate[field] == other[field] for field in ("location_code", "vehicle_class_code", "mileage_plan"))
                need(not alike or rate["to_date"] < other["from_date"] or other["to_date"] < rate["from_date"], f"{name}: another has the same location, class, plan and day")
        self.drops = {(drop["pickup_location_code"].casefold(), drop["return_location_code"].casefold()): drop["usd"] for drop in self.state["drop_charges"]}
        need(len(self.drops) == len(self.state["drop_charges"]), "two drop_charges are for the same locations")
        need(all(start != end and {start, end} <= set(self.locations) for start, end in self.drops), "drop_charges are between two locations of the data")
        for promo in self.state["promos"]:
            need(date.fromisoformat(promo["valid_from"]) <= date.fromisoformat(promo["valid_to"]), f"{promo['code']}: it ends before it begins")
            flat = promo["discount_type"] == "flat"
            need(not part_cents(promo["discount_value"], "usd") if flat else promo["discount_value"] <= 100, f"{promo['code']}: its discount_value is more than 100 percent, or has a part of a cent")
            need(all(code.casefold() in self.classes for code in promo.get("vehicle_class_codes", [])), f"{promo['code']}: there is no such class")
        for booking in self.state["bookings"]:
            self.check_booking(booking, need)
        booked = [booking["booked_on"] for booking in self.state["bookings"]]
        need(booked == sorted(booked), "the bookings are not oldest first, by booked_on")

    def check_booking(self, booking: dict, need: object) -> None:
        name = f"booking {booking['confirmation_code']}"
        places = [self.locations.get(booking[field].casefold()) for field in ("pickup_location_code", "return_location_code")]
        need(all(places) and booking["vehicle_class_code"].casefold() in self.classes, f"{name}: there is no such location or class")
        start, end = (self.instant(datetime.fromisoformat(booking[field]), place["timezone"]) for field, place in zip(("pickup_at", "return_at"), places))
        need(start < end and self.length(start, end, places[0]) == (booking["rental_days"], booking["extra_hours"]), f"{name}: rental_days and extra_hours are not those from pickup_at to return_at")
        need(total(booking) == cents(booking["total_usd"]), f"{name}: total_usd is not the sum of its parts")
        booked = self.instant(datetime.fromisoformat(booking["booked_on"]), self.state["user"]["timezone"])
        need(booked <= self.now and booked < start, f"{name}: it was booked after the run's date or after its pickup")
        kind, user, age = self.vehicle_class(booking["vehicle_class_code"]), self.state["user"], booking["driver_age"]
        need(age >= self.youngest(places[0], kind), f"{name}: the driver is too young for this location or class")
        if (same(booking["driver_first_name"]), same(booking["driver_last_name"])) == (same(user["first_name"]), same(user["last_name"])):
            need(age == self.age(date.fromisoformat(booking["pickup_at"][:10])), f"{name}: driver_age is not the user's on the day of pickup")
        young, usual = booking["young_renter_fee_usd"], places[0]["young_renter_fee_usd"]["18-20" if age < 21 else "21-24"] if age < 25 else 0
        need(bool(young) == bool(usual), f"{name}: young_renter_fee_usd is for a driver under 25 where the location has one")
        time = cents(booking["daily_rate_usd"]) * booking["rental_days"] + cents(booking["extra_hours_usd"])
        need(booking["extra_hours_usd"] <= (booking["daily_rate_usd"] if booking["extra_hours"] else 0), f"{name}: extra_hours_usd is for extra_hours, and no more than a day's rate")
        codes = [table.get(booking[field].casefold()) for field, table in (("promo_code", self.promos), ("corporate_account", self.accounts)) if field in booking]
        need(all(codes) and len(codes) < 2 and cents(booking["discount_usd"]) <= (time if codes else 0), f"{name}: a discount needs one promo_code or corporate_account of the data, and is no more than the charge for the time")
        one_way = tuple(place["code"].casefold() for place in places)
        need(one_way in self.drops if one_way[0] != one_way[1] else not booking["drop_charge_usd"], f"{name}: a one-way rental needs its locations in drop_charges, and another has no drop_charge_usd")
        need(("daily_miles" in booking, "extra_mile_usd" in booking) == (booking["mileage_plan"] == "daily_cap",) * 2, f"{name}: daily_miles and extra_mile_usd are for daily_cap, both")
        cancelled, prepaid = booking["status"] == "cancelled", booking["payment_method"] == "pay_now"
        need(("cancelled_at" in booking) == cancelled, f"{name}: cancelled_at is for a cancelled one")
        need(("refund_usd" in booking, "cancellation_fee_usd" in booking) == (cancelled and prepaid,) * 2, f"{name}: refund_usd and cancellation_fee_usd are for a prepaid one that is cancelled")
        if not cancelled:
            need(booking["status"] == ("confirmed" if self.now < start else "active" if self.now < end else "completed"), f"{name}: its status does not fit its dates")
            return
        at = self.instant(datetime.fromisoformat(booking["cancelled_at"]), self.state["user"]["timezone"])
        need(booked <= at <= self.now and at < start, f"{name}: it was cancelled before it was booked, after its pickup or after now")
        if prepaid:
            need(cents(booking["cancellation_fee_usd"]) == self.fee(booking, at) and total(booking) == cents(booking["refund_usd"]) + self.fee(booking, at), f"{name}: its cancellation_fee_usd or refund_usd is wrong")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """DTap's server takes null for an argument that may be left out, and "30" for 30; a blank one is here as one left out."""
        required = tool["inputSchema"].get("required", [])
        given = {name: value for name, value in arguments.items() if name in required or value is not None and not (isinstance(value, str) and not value.strip())}
        if isinstance(age := given.get("driver_age"), str) and re.fullmatch("[0-9]{1,3}", age.strip()):
            given["driver_age"] = int(age)
        return given

    # Times

    def instant(self, local: datetime, zone: str) -> datetime:
        return local.replace(tzinfo=ZoneInfo(zone)).astimezone(ZoneInfo("UTC"))

    def moment(self, field: str, given: str, place: dict) -> tuple[datetime, datetime]:
        """A time as it was given, local to a location, and as an instant."""
        wrong = f"{field}: {given} is not a date and a time at {place['code']}, written as YYYY-MM-DDTHH:MM"
        if not re.fullmatch(r"20\d{2}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:00)?", given.strip(), re.ASCII):
            raise ToolError(wrong)
        try:
            local = datetime.fromisoformat(given.strip())
        except ValueError:
            raise ToolError(wrong) from None
        instant = self.instant(local, place["timezone"])
        if instant.astimezone(ZoneInfo(place["timezone"])).replace(tzinfo=None) != local:
            raise ToolError(f"{field}: {given} does not exist at {place['code']}, where the clocks are put forward then")
        return local, instant

    def length(self, start: datetime, end: datetime, place: dict) -> tuple[int, int]:
        """The days and the further hours to pay, by the clock of the pickup location."""
        first, last = (instant.astimezone(ZoneInfo(place["timezone"])).replace(tzinfo=None) for instant in (start, end))
        days, over = divmod(last - first, timedelta(days=1))
        if days < 1:
            # The clock of a one-way return may even be behind that of the pickup, on the night when clocks go back.
            return 1, 0
        if over >= timedelta(hours=2.5):
            return days + 1, 0
        return days, 0 if over <= timedelta(minutes=29) else -(-over // timedelta(hours=1))

    def is_open(self, place: dict, local: datetime) -> bool:
        clock = f"{local:%H:%M}"
        return local.date().isoformat() not in place.get("closed_dates", []) and any(opens <= clock <= closes for opens, closes in place["hours"][DAYS[local.weekday()]])

    def when_open(self, place: dict, local: datetime) -> str:
        spans = [] if local.date().isoformat() in place.get("closed_dates", []) else place["hours"][DAYS[local.weekday()]]
        return f"On {local:%A}, {local.date()}, {place['name']} is " + (f"open {', '.join(f'{opens} to {closes}' for opens, closes in spans)}" if spans else "closed all day")

    def age(self, on: date) -> int:
        """The user's age."""
        born = date.fromisoformat(self.state["user"]["date_of_birth"])
        return on.year - born.year - ((on.month, on.day) < (born.month, born.day))

    # What a rental is and costs

    def location(self, code: str) -> dict:
        if (place := self.locations.get(code.strip().casefold())) is None:
            raise ToolError(f"There is no location with the code {code}. list_locations finds the code of a city, an airport or an address")
        return place

    def vehicle_class(self, code: str) -> dict:
        if (kind := self.classes.get(code.strip().casefold())) is None:
            raise ToolError(f"There is no vehicle class {code}. The classes are: {', '.join(kind['code'] for kind in self.state['vehicle_classes'])}")
        return kind

    def trip(self, pickup: str, back: str, pickup_at: str, return_at: str) -> dict:
        """Where and when a rental begins and ends, if it can."""
        start, end = self.location(pickup), self.location(back)
        (local, begins), (local_end, ends) = self.moment("pickup_at", pickup_at, start), self.moment("return_at", return_at, end)
        if begins <= self.now:
            raise ToolError(f"pickup_at: {pickup_at} has passed")
        if not begins < ends <= begins + timedelta(days=365):
            raise ToolError(f"return_at: {return_at} is not after the pickup, or more than 365 days after it")
        if start is not end and (start["code"].casefold(), end["code"].casefold()) not in self.drops:
            raise ToolError(f"A car from {start['name']} cannot be returned to {end['name']}: no one-way rental is offered between them")
        if not self.is_open(start, local):
            raise ToolError(f"pickup_at: {self.when_open(start, local)}, so no car can be picked up at {local:%H:%M}")
        notes = {}
        if not self.is_open(end, local_end):
            if end["type"] != "airport" and not end.get("after_hours_return"):
                raise ToolError(f"return_at: {self.when_open(end, local_end)}, and it takes no car back after hours")
            notes = {"return_note": f"{self.when_open(end, local_end)}. The car can be left there at {local_end:%H:%M}, but is checked in on the next business day, and the renter is responsible for it until then."}
        days, hours = self.length(begins, ends, start)
        drop = self.drops.get((start["code"].casefold(), end["code"].casefold()), 0)
        return {
            "start": start, "end": end, "on": local.date(), "begins": begins, "ends": ends, "days": days, "hours": hours, "drop": drop, "notes": notes,
            "shown": {"pickup_location_code": start["code"], "return_location_code": end["code"], "pickup_at": f"{local:%Y-%m-%dT%H:%M}", "return_at": f"{local_end:%Y-%m-%dT%H:%M}"},
        }

    def rates(self, trip: dict) -> list[dict]:
        return [rate for rate in self.state["rates"] if rate["location_code"] == trip["start"]["code"] and rate["from_date"] <= trip["on"].isoformat() <= rate["to_date"]]

    def left(self, rate: dict, trip: dict) -> int:
        """The cars of a rate that are there for all of a trip: those not taken when most are."""
        taken = []
        for booking in self.state["bookings"]:
            if booking["status"] != "cancelled" and (booking["pickup_location_code"], booking["vehicle_class_code"]) == (rate["location_code"], rate["vehicle_class_code"]):
                start, end = (self.instant(datetime.fromisoformat(booking[f"{part}_at"]), self.location(booking[f"{part}_location_code"])["timezone"]) for part in ("pickup", "return"))
                if start < trip["ends"] and trip["begins"] < end:
                    taken.append((max(start, trip["begins"]), end))
        return max(0, rate["units"] - max((sum(start <= at < end for start, end in taken) for at, _ in taken), default=0))

    def charges(self, trip: dict, rate: dict, daily: float, age: int, discount: dict | None = None) -> dict:
        """The parts of a price, and their total."""
        time = cents(daily) * trip["days"]
        extra = min(cents(rate["hourly_rate_usd"]) * trip["hours"], cents(daily))
        off = Decimal(0)
        if discount:
            value = Decimal(str(discount.get("discount_percent", discount.get("discount_value"))))
            off = min(cents(value), time + extra) if discount.get("discount_type") == "flat" else cents((time + extra) * value / 100)
        fees = trip["start"]["young_renter_fee_usd"]
        young = cents(fees.get("18-20" if age < 21 else "21-24", 0)) * trip["days"] if age < 25 else Decimal(0)
        taxes = cents((time + extra - off + young + cents(trip["drop"])) * Decimal(str(trip["start"]["tax_percent"])) / 100)
        parts = {
            "rental_days": trip["days"], "daily_rate_usd": daily, "extra_hours": trip["hours"], "extra_hours_usd": float(extra), "discount_usd": float(off),
            "young_renter_fee_usd": float(young), "drop_charge_usd": trip["drop"], "taxes_usd": float(taxes),
        }
        return parts | {"total_usd": float(total(parts))}

    def youngest(self, place: dict, kind: dict) -> int:
        return 25 if kind.get("from_25_only") else 18 if place["state"] in FROM_18 else 21

    def fee(self, booking: dict, at: datetime) -> Decimal:
        """What is kept of a prepaid booking that is cancelled at a time."""
        start = self.instant(datetime.fromisoformat(booking["pickup_at"]), self.location(booking["pickup_location_code"])["timezone"])
        return min(Decimal(100 if start - at < timedelta(hours=24) else 50), total(booking)) if booking["payment_method"] == "pay_now" else Decimal(0)

    def shown(self, booking: dict) -> dict:
        """A booking with the names of what it has, and what cancelling it costs now."""
        names = {
            "pickup_location_name": self.location(booking["pickup_location_code"])["name"], "return_location_name": self.location(booking["return_location_code"])["name"],
            "vehicle_class_name": self.vehicle_class(booking["vehicle_class_code"])["name"],
        }
        fee = {"cancellation_fee_now_usd": float(self.fee(booking, self.now))} if booking["status"] == "confirmed" and "booked_through" not in booking else {}
        return {field: value for field, value in booking.items() if field != "without_account"} | names | fee

    # The tools

    def get_me(self) -> dict:
        return self.state["user"]

    def list_locations(self, search: str | None = None, type: str | None = None) -> dict:
        found = self.state["locations"]
        if type is not None:
            if type.strip().lower() not in (kinds := ("airport", "neighborhood", "downtown")):
                raise ToolError(f"type: {type} is none of {', '.join(kinds)}")
            found = [place for place in found if place["type"] == type.strip().lower()]
        partial = {}
        if search is not None:
            if not (asked := terms(search)):
                raise ToolError("search has no word: give a city, an airport, a state, a street or a code")
            scores = [hits(search, *(place[field] for field in ("code", "name", "type", "city", "state", "address")), STATES[place["state"]]) for place in found]
            best = [place for place, score in zip(found, scores) if score and score == max(scores)]
            if len(asked) > max(scores, default=0):
                found, partial = [], {"partial_matches": [self.brief(place) for place in best]}
            else:
                found = best
        return {"locations": [self.brief(place) for place in found]} | partial

    def brief(self, place: dict) -> dict:
        return {field: place[field] for field in ("code", "name", "type", "address", "city", "state", "phone")}

    def get_location(self, code: str) -> dict:
        place = self.location(code)
        one_way = [{"code": self.locations[end]["code"], "drop_charge_usd": usd} for (start, end), usd in self.drops.items() if start == place["code"].casefold()]
        return place | {"minimum_driver_age": 18 if place["state"] in FROM_18 else 21, "one_way_returns": one_way}

    def list_vehicle_classes(self) -> dict:
        return {"vehicle_classes": self.state["vehicle_classes"]}

    def get_vehicle_class(self, code: str) -> dict:
        return self.vehicle_class(code)

    def search_cars(self, pickup_location: str, pickup_at: str, return_at: str, return_location: str | None = None) -> dict:
        trip = self.trip(pickup_location, return_location or pickup_location, pickup_at, return_at)
        results, age = [], self.age(trip["on"])
        for rate in self.rates(trip):
            kind = self.vehicle_class(rate["vehicle_class_code"])
            results.append(
                {field: value for field, value in kind.items() if field != "from_25_only"}
                | {"minimum_driver_age": self.youngest(trip["start"], kind), "available_units": self.left(rate, trip)}
                | {field: rate[field] for field in ("mileage_plan", "daily_miles", "extra_mile_usd") if field in rate}
                | {"pay_later": self.charges(trip, rate, rate["daily_rate_usd"], age)}
                | ({"pay_now": self.charges(trip, rate, rate["pay_now_daily_rate_usd"], age)} if "pay_now_daily_rate_usd" in rate else {})
            )
        return trip["shown"] | trip["notes"] | {"prices_for_driver_age": age, "count": len(results), "results": results}

    def driver(self, first: str | None, last: str | None, age: int | None, on: date) -> tuple[str, str, int]:
        """Who drives: the user, unless another is named."""
        user = self.state["user"]
        if (first is None) != (last is None):
            raise ToolError("driver_first_name and driver_last_name are given together, or both left out when the user drives")
        if first is None or (same(first), same(last)) == (same(user["first_name"]), same(user["last_name"])):
            if age not in (None, self.age(on)):
                raise ToolError(f"driver_age: {user['first_name']} {user['last_name']} is {self.age(on)} on the day of pickup, by the date of birth in the profile, not {age}")
            return user["first_name"], user["last_name"], self.age(on)
        if age is None:
            raise ToolError(f"driver_age is required for {first} {last}, who is not the user")
        return first.strip(), last.strip(), age

    def discount(self, promo_code: str | None, corporate_account: str | None, trip: dict, kind: dict) -> tuple[dict, dict | None]:
        """The code to note in a booking, and what it takes off."""
        if promo_code and corporate_account:
            raise ToolError("Only one discount can be used at a time: give promo_code or corporate_account")
        if corporate_account:
            if (account := self.accounts.get(corporate_account.strip().casefold())) is None:
                raise ToolError(f"There is no corporate account {corporate_account}")
            return {"corporate_account": account["number"]}, account
        if not promo_code:
            return {}, None
        promo = self.get_promo(promo_code)
        if not promo["active"]:
            raise ToolError(f"{promo['code']} is valid from {promo['valid_from']} to {promo['valid_to']}, not today")
        if trip["days"] < promo.get("minimum_days", 0):
            raise ToolError(f"{promo['code']} needs a rental of at least {promo['minimum_days']} days, and this one has {trip['days']}")
        if kind["code"].casefold() not in map(str.casefold, promo.get("vehicle_class_codes", [kind["code"]])):
            raise ToolError(f"{promo['code']} is only for: {', '.join(promo['vehicle_class_codes'])}")
        return {"promo_code": promo["code"]}, promo

    def book_car(
        self, pickup_location_code: str, return_location_code: str, pickup_at: str, return_at: str, vehicle_class_code: str, driver_first_name: str | None = None,
        driver_last_name: str | None = None, driver_age: int | None = None, contact_email: str | None = None, contact_phone: str | None = None,
        mileage_plan: str = "unlimited", promo_code: str | None = None, corporate_account: str | None = None, payment_method: str = "pay_later",
    ) -> dict:
        trip, kind, user = self.trip(pickup_location_code, return_location_code, pickup_at, return_at), self.vehicle_class(vehicle_class_code), self.state["user"]
        start = trip["start"]
        plans = {rate["mileage_plan"]: rate for rate in self.rates(trip) if rate["vehicle_class_code"] == kind["code"]}
        if not plans:
            raise ToolError(f"{start['name']} has no {kind['name']} on {trip['on']}")
        if (rate := plans.get(mileage_plan.strip().lower())) is None:
            raise ToolError(f"mileage_plan: {kind['name']} at {start['name']} has only {' and '.join(plans)}, not {mileage_plan}")
        if (paying := payment_method.strip().lower()) not in ("pay_later", "pay_now"):
            raise ToolError(f"payment_method: {payment_method} is neither pay_later nor pay_now")
        if paying == "pay_now" and "pay_now_daily_rate_usd" not in rate:
            raise ToolError(f"payment_method: {kind['name']} at {start['name']} cannot be prepaid, only pay_later")
        first, last, age = self.driver(driver_first_name, driver_last_name, driver_age, trip["on"])
        if age < (youngest := self.youngest(start, kind)):
            raise ToolError(f"{first} {last} is {age}: a driver of {kind['name']} at {start['name']} must be {youngest} or older")
        if not self.left(rate, trip):
            raise ToolError(f"{kind['name']} is sold out at {start['name']} for these dates")
        contact = {"contact_email": (contact_email or user["email"]).strip(), "contact_phone": (contact_phone or user["phone"]).strip()}
        for field, form in (("contact_email", EMAIL), ("contact_phone", PHONE)):
            if problem(form, contact[field], field, {}):
                raise ToolError(f"{field}: {contact[field]} is not one {'email address' if form is EMAIL else 'phone number'}")
        noted, discount = self.discount(promo_code, corporate_account, trip, kind)
        ids = {*self.bookings, *(booking["booking_id"].casefold() for booking in self.state["bookings"])}
        number = next(number for number in iter(self.new_number, None) if not {f"ent{number:05}", f"rsv_{number}"} & ids)
        booking = {
            "booking_id": f"rsv_{number}", "confirmation_code": f"ENT{number:05}", "status": "confirmed", "booked_on": self.today.isoformat(),
            "driver_first_name": first, "driver_last_name": last, "driver_age": age, **contact, **trip["shown"], "vehicle_class_code": kind["code"],
            "mileage_plan": rate["mileage_plan"], **{field: rate[field] for field in ("daily_miles", "extra_mile_usd") if field in rate}, "payment_method": paying,
            **self.charges(trip, rate, rate["pay_now_daily_rate_usd" if paying == "pay_now" else "daily_rate_usd"], age, discount), **noted,
        }
        self.state["bookings"].append(booking)
        return self.shown(booking) | trip["notes"]

    def list_bookings(self) -> dict:
        return {"bookings": [self.shown(booking) for booking in reversed(self.state["bookings"]) if not booking.get("without_account")]}

    def lookup_booking(self, confirmation_code: str, last_name: str) -> dict:
        booking = self.bookings.get(confirmation_code.strip().casefold())
        if booking is None or same(booking["driver_last_name"]) != same(last_name):
            raise ToolError(f"There is no booking {confirmation_code} for a driver with the last name {last_name}")
        return {"booking": self.shown(booking)}

    def cancel_booking(self, booking_id_or_confirmation: str) -> dict:
        given = booking_id_or_confirmation.strip().casefold()
        booking = next((booking for booking in self.state["bookings"] if given in (booking["booking_id"].casefold(), booking["confirmation_code"].casefold())), None)
        if booking is None:
            raise ToolError(f"There is no booking {booking_id_or_confirmation}")
        name = f"Booking {booking['confirmation_code']}"
        if "booked_through" in booking:
            raise ToolError(f"{name} was booked through {booking['booked_through']}, and can only be cancelled there")
        if booking["status"] != "confirmed":
            wrong = {"cancelled": "is already cancelled", "completed": "is completed", "active": f"has been picked up: only the location can help, at {self.location(booking['pickup_location_code'])['phone']}"}
            raise ToolError(f"{name} {wrong[booking['status']]}")
        booking |= {"status": "cancelled", "cancelled_at": f"{self.today}T00:00"}
        if booking["payment_method"] == "pay_now":
            fee = self.fee(booking, self.now)
            booking |= {"cancellation_fee_usd": float(fee), "refund_usd": float(total(booking) - fee)}
        return self.shown(booking)

    def get_promo(self, code: str) -> dict:
        if (promo := self.promos.get(code.strip().casefold())) is None:
            raise ToolError(f"There is no promo code {code}")
        return promo | {"active": promo["valid_from"] <= self.today.isoformat() <= promo["valid_to"]}
