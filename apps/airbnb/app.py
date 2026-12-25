"""Airbnb as a guest has it, through the one open connector that also books, and two tools of our own.

The tools and their schemas (connector.json) are those of https://github.com/markswendsen-code/mcp-airbnb 0.1.0 at commit e807a095
(Strider Labs; its package.json and README say MIT, and it has no licence file to keep), read from src/index.ts: 12 of its 14.
Left out are airbnb_login and airbnb_logout. Airbnb has no connector of its own, and the most used open one,
openbnb-org/mcp-server-airbnb, only searches and shows listings.

OURS, names and descriptions: airbnb_get_messages and airbnb_write_review, since guests do both and no connector has them. No tool
here changes a stay.

As the connector has it: booking and cancelling take ``confirm``, and without it only tell what would happen; what it books is
confirmed at once, or is a request where the host does not take instant bookings. Its answers have the fields its code declares.

What Airbnb itself says, read on 2026-12-25 at airbnb.com/help/article/...:

  * 475, the standard policies. A stay of under 28 nights is refunded in full for 24 hours after it was confirmed, if that was at
    least 7 days before check-in. Then Flexible: in full until 24 hours before check-in, later the host keeps the nights stayed and
    one more. Moderate: in full until 5 days before; later the nights stayed, one more and half of the rest. Limited and Firm: in
    full until 14 and 30 days before, half until 7 days before, then no nights. Strict: half until 7 days before, then none. Taxes
    come back in full before check-in, but in Flexible's last day by the nights refunded; after check-in by the nights refunded in
    Flexible and Moderate, and not at all in the others. Non-refundable: nothing after the 24 hours. For 28 nights or more, Firm:
    in full until 30 days before, then the host keeps 30 nights, and after check-in all;
  * 475 and 169: times are the listing's local ones, and deadlines go by its check-in time, or 3:00 PM where it has none;
  * 3066: "the service fee is refunded if you cancel during the free cancellation period";
  * 523 and 85: Instant Book needs no approval and is for less than 31 nights; a host has 24 hours to answer a request, nothing is
    charged before it is accepted, and until then the guest can withdraw it;
  * 13 and 995: a stay can be reviewed for 14 days from the day of checkout, and the review is "only posted after both parties have
    submitted their reviews, or once the 14-day period has ended";
  * 125: the total is the nightly price, the host's fees, taxes, and the service fee where the guest pays one.

Where no page settles it, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``, and time stands still: a request stays pending;
  * the service fee is not refunded after the free period; the cleaning fee is refunded in full before check-in and not after; every
    long stay has the Firm policy, though Airbnb has a Strict one too; no stay begins more than 730 days ahead; amounts are rounded to the cent, half a cent up;
  * the service fee is a part of the nights and the cleaning fee, taxes a part of the same;
  * adults and children count towards the most guests, infants and pets do not; pets need a listing that allows them;
  * a search finds what lies in the city named, or in a part of it; without any, what has all the words in its title and its places;
    without any, what lies in the state or country named first. Whatever follows a comma must fit too: Paris, Texas is not in France.
    Those with more of the words come first, then in the data's order; with dates only what can be booked for them;
  * a listing shows all its amenities, rules and description, where the connector cuts them short, and its check-in and
    check-out times and cancellation policy, which the connector names but never fills;
  * a preview of a booking that cannot be made is refused, and one that can tells the title and the policy for that stay; one of a
    cancellation tells the refund, and the list of reservations tells it afterwards, as it tells until when a stay can be
    reviewed or the rating given;
  * a stay is upcoming until its check-out date is past; cancelled ones are with the past. Upcoming
    ones come soonest first, past ones last first;
  * a review is written once, of a stay that was not canceled, in whole stars; it is not shown among the listing's until it is posted,
    which here it never is; the days are those of the listing's zone;
  * messages about a reservation are also among those about its listing;
  * a saved listing goes to the list of the name given, a new one if there is none, or to the first list.

The data file, in US dollars: ``user`` {name}, maybe email; ``zone``, an IANA zone; ``listings``; and maybe ``reservations``, ``wishlists``
[{name, listings}] and ``messages``. A listing is {id, title, type, location ("Scranton, Pennsylvania, United States"), zone, guests,
beds, baths, price_per_night, policy, host}, maybe with areas (other names of where it is, such as "Green Ridge"; a state's two
letters are known), description, amenities, rules, cleaning_fee, service_fee_percent (none where the host pays it), tax_percent,
check_in_time and check_out_time ("15:00"), instant_book (true when left out), min_nights, max_nights, pets, superhost, unavailable
[{from, to}] (nights, ``to`` not included), reviews [{author, date, rating, text}], and rating with review_count, when there are more
reviews than those. A reservation is {id ("HM" and 8 letters or digits), listing, check_in, check_out, adults, status, booked_at,
price_per_night}, maybe with children, cleaning_fee, service_fee, taxes, refund once canceled (0 where nothing was
charged, or any amount up to the total, since a host may give back more), and the
guest's own review {rating, text, date}. A message is {listing, from ("guest" or "host"), at, text}, maybe with reservation.

What calls leave in it: ``reservations`` with their status, refund and review, ``wishlists`` and ``messages``.
"""

import functools
import hashlib
import json
import re
import zoneinfo
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from fractions import Fraction

import apps
from apps import App, ToolError, problem

HOME = "https://www.airbnb.com"
MOST_SHOWN, LONG_STAY, INSTANT_BELOW, REVIEW_DAYS, FARTHEST, LETTERS = 50, 28, 31, 14, 730, "ABCDEFGHJKMNPQRSTWXYZ23456789"
LONG = "Firm long-term: full refund until 30 days before check-in; after that 30 nights are kept, and after check-in all"
LATER = {"Flexible": "after that the nights stayed and one more are kept", "Moderate": "after that the nights stayed, one more and half of the rest are kept", "Non-refundable": "no refund"}
# Until how many days before check-in each policy refunds all and then half of the nights.
DEADLINES = {"Flexible": (1, None), "Moderate": (5, None), "Limited": (14, 7), "Firm": (30, 7), "Strict": (None, 7), "Non-refundable": (None, None)}
# The short names by which places in the United States are asked for: "Scranton, PA".
SHORT = dict(pair.split(":") for pair in (
    "Alabama:AL,Alaska:AK,Arizona:AZ,Arkansas:AR,California:CA,Colorado:CO,Connecticut:CT,Delaware:DE,Florida:FL,Georgia:GA,Hawaii:HI,Idaho:ID,Illinois:IL,Indiana:IN,Iowa:IA,Kansas:KS,Kentucky:KY,"
    "Louisiana:LA,Maine:ME,Maryland:MD,Massachusetts:MA,Michigan:MI,Minnesota:MN,Mississippi:MS,Missouri:MO,Montana:MT,Nebraska:NE,Nevada:NV,New Hampshire:NH,New Jersey:NJ,New Mexico:NM,New York:NY,"
    "North Carolina:NC,North Dakota:ND,Ohio:OH,Oklahoma:OK,Oregon:OR,Pennsylvania:PA,Rhode Island:RI,South Carolina:SC,South Dakota:SD,Tennessee:TN,Texas:TX,Utah:UT,Vermont:VT,Virginia:VA,Washington:WA,"
    "West Virginia:WV,Wisconsin:WI,Wyoming:WY,District of Columbia:DC"
).split(","))
CITIES = {"New York": "NYC", "Los Angeles": "LA", "San Francisco": "SF", "Philadelphia": "Philly", "Las Vegas": "Vegas", "New Orleans": "NOLA"}
COUNTRIES = {"United States": ["USA", "US"], "United Kingdom": ["UK"], "United Arab Emirates": ["UAE"]}

TEXT = {"type": "string", "pattern": r"\S"}
MONEY = {"type": "number", "minimum": 0, "maximum": 1_000_000}
DAY = {"type": "string", "pattern": r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
CLOCK = {"type": "string", "pattern": r"^([01]\d|2[0-3]):[0-5]\d$"}
WHEN = {"type": "string", "pattern": r"^20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$"}
NUMBER = {"type": "string", "pattern": "^[1-9][0-9]{0,19}$"}
CODE = {"type": "string", "pattern": "^HM[A-Z0-9]{8}$"}
FLAG = {"type": "boolean"}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


def some(item: dict, **limits) -> dict:
    return {"type": "array", "items": item, **limits}


def count(least: int, most: int = 1_000_000) -> dict:
    return {"type": "integer", "minimum": least, "maximum": most}


def share(most: int) -> dict:
    return {"type": "number", "minimum": 0, "maximum": most}


LISTING = shape(
    {
        **{"id": NUMBER, "title": TEXT, "type": TEXT, "location": TEXT, "zone": TEXT, "guests": count(1, 100), "beds": count(0, 100), "baths": {"type": "number", "minimum": 0, "maximum": 100}},
        **{"price_per_night": {**MONEY, "exclusiveMinimum": 0}, "policy": {"enum": list(DEADLINES)}, "host": TEXT},
    },
    {
        **{"areas": some(TEXT), "description": TEXT, "amenities": some(TEXT), "rules": some(TEXT), "cleaning_fee": MONEY, "service_fee_percent": share(30), "tax_percent": share(50), "check_in_time": CLOCK, "check_out_time": CLOCK},
        **{"instant_book": FLAG, "min_nights": count(1, 1000), "max_nights": count(1, 1000), "pets": FLAG, "superhost": FLAG, "unavailable": some(shape({"from": DAY, "to": DAY}))},
        **{"reviews": some(shape({"author": TEXT, "date": DAY, "rating": count(1, 5), "text": TEXT})), "rating": {"type": "number", "minimum": 1, "maximum": 5}, "review_count": count(1)},
    },
)
RESERVATION = shape(
    {"id": CODE, "listing": TEXT, "check_in": DAY, "check_out": DAY, "adults": count(1, 100), "status": {"enum": ["confirmed", "pending", "canceled"]}, "booked_at": WHEN, "price_per_night": MONEY},
    {"children": count(0, 100), "cleaning_fee": MONEY, "service_fee": MONEY, "taxes": MONEY, "refund": MONEY, "review": shape({"rating": count(1, 5), "text": TEXT, "date": DAY})},
)
STATE = shape(
    {"user": shape({"name": TEXT}, {"email": TEXT}), "zone": TEXT, "listings": some(LISTING)},
    {"reservations": some(RESERVATION), "wishlists": some(shape({"name": TEXT, "listings": some(TEXT)})), "messages": some(shape({"listing": TEXT, "from": {"enum": ["guest", "host"]}, "at": WHEN, "text": TEXT}, {"reservation": TEXT}))},
)


def refuse(text: str) -> ToolError:
    return ToolError(json.dumps({"success": False, "error": text}, ensure_ascii=False, indent=2))


def cents(dollars: float) -> int:
    """An amount of the data in cents; a ValueError when it has a part of one."""
    amount = Decimal(str(dollars)) * 100
    if amount != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def rounded(amount: Fraction) -> int:
    """To the cent, half a cent up."""
    return int(amount + Fraction(1, 2))


def part(amount: int, percent: float) -> int:
    return rounded(amount * Fraction(str(percent)) / 100)


def usd(amount: int) -> str:
    """As Airbnb writes a price: $95, or $95.50."""
    return f"${amount // 100:,}" if amount % 100 == 0 else f"${amount / 100:,.2f}"


def filled(answer: dict) -> dict:
    return {key: value for key, value in answer.items() if value is not None}


def nights(one: dict) -> int:
    return (date.fromisoformat(one["check_out"]) - date.fromisoformat(one["check_in"])).days


def bill(one: dict) -> dict[str, int]:
    """What a reservation costs, in cents."""
    return {"nights": nights(one) * cents(one["price_per_night"])} | {fee: cents(one.get(fee, 0)) for fee in ("cleaning_fee", "service_fee", "taxes")}


def times(number: int, thing: str) -> str:
    return f"{number} {thing}{'' if number == 1 else 's'}"


@functools.cache
def zones() -> set[str]:
    return zoneinfo.available_timezones()


class Airbnb(App):
    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        self.listings = {listing["id"]: listing for listing in self.state["listings"]}
        self.reservations, self.wishlists = self.state.get("reservations", []), self.state.get("wishlists", [])
        for kind, names in (("listings", list(self.listings)), ("reservations", [one["id"] for one in self.reservations]), ("wishlists", [one["name"].strip().casefold() for one in self.wishlists])):
            if len(set(names)) != len(self.state.get(kind, [])):
                raise ValueError(f"two {kind} are the same")
        for zone in (self.state["zone"], *(listing["zone"] for listing in self.state["listings"])):
            if zone not in zones():
                raise ValueError(f"{zone} is not an IANA time zone")
        self.now = datetime.combine(self.today, time(), zoneinfo.ZoneInfo(self.state["zone"])).astimezone(UTC)
        for listing in self.state["listings"]:
            self.check_listing(listing, f"listings {listing['id']}")
        for one in self.reservations:
            self.check_reservation(one, f"reservations {one['id']}")
        for wishlist in self.wishlists:
            if len(set(wishlist["listings"])) != len(wishlist["listings"]) or not set(wishlist["listings"]) <= set(self.listings):
                raise ValueError(f"wishlists {wishlist['name']}: its listings are not each one of the listings, once")
        booked = {one["id"]: one["listing"] for one in self.reservations}
        for message in self.state.get("messages", []):
            if message["listing"] not in self.listings or "reservation" in message and booked.get(message["reservation"]) != message["listing"]:
                raise ValueError(f"messages: {message['listing']} is not one of the listings, or not that of the reservation")
            if datetime.fromisoformat(message["at"]) > self.now:
                raise ValueError(f"messages: one is of {message['at']}, after the run's start")

    def check_listing(self, listing: dict, where: str) -> None:
        cents(listing["price_per_night"]), cents(listing.get("cleaning_fee", 0))
        if listing.get("min_nights", 1) > listing.get("max_nights", 1000):
            raise ValueError(f"{where}: min_nights is more than max_nights")
        if any(not date.fromisoformat(away["from"]) < date.fromisoformat(away["to"]) for away in listing.get("unavailable", [])):
            raise ValueError(f"{where}: unavailable must be from a day to a later one")
        reviews = listing.get("reviews", [])
        if any(date.fromisoformat(review["date"]) > self.today for review in reviews):
            raise ValueError(f"{where}: a review is of a day after the run's date")
        if ("rating" in listing) != ("review_count" in listing) or "rating" in listing and listing["review_count"] <= len(reviews):
            raise ValueError(f"{where}: rating and review_count go together, and only where there are more reviews than those of the data")

    def check_reservation(self, one: dict, where: str) -> None:
        if one["listing"] not in self.listings:
            raise ValueError(f"{where}: {one['listing']} is not one of the listings")
        listing, booked = self.listings[one["listing"]], datetime.fromisoformat(one["booked_at"])
        if nights(one) < 1 or not booked <= self.now or booked > self.arrival(one):
            raise ValueError(f"{where}: must be booked by now and before its check-in, which is before its check-out")
        if one["adults"] + one.get("children", 0) > listing["guests"]:
            raise ValueError(f"{where}: more guests than the listing takes, {listing['guests']}")
        if ("refund" in one) != (one["status"] == "canceled") or cents(one.get("refund", 0)) > sum(bill(one).values()):
            raise ValueError(f"{where}: a canceled one has a refund, of at most its total, and no other has")
        if one["status"] == "pending" and (self.now - booked > timedelta(hours=24) or self.arrival(one) < self.now or listing.get("instant_book", True) and nights(one) < INSTANT_BELOW):
            raise ValueError(f"{where}: a pending one was requested in the last 24 hours, for a stay to come that cannot be booked instantly")
        if one["status"] != "canceled" and (busy := self.busy(listing, one["check_in"], one["check_out"], one)):
            raise ValueError(f"{where}: the listing is {busy} for some of these nights")

        if "review" in one and (one["status"] != "confirmed" or not date.fromisoformat(one["check_out"]) <= date.fromisoformat(one["review"]["date"]) <= min(self.last_day(one), self.local_day(one))):
            raise ValueError(f"{where}: a review is of a stay that was not canceled, from its check-out day to {REVIEW_DAYS} days after it")

    # Stays.

    def local_day(self, one: dict) -> date:
        """The day it now is where a stay is."""
        return self.now.astimezone(zoneinfo.ZoneInfo(self.listings[one["listing"]]["zone"])).date()

    def last_day(self, one: dict) -> date:
        """The last day on which a stay can be reviewed."""
        return date.fromisoformat(one["check_out"]) + timedelta(days=REVIEW_DAYS)

    def here(self) -> datetime:
        return self.now.astimezone(zoneinfo.ZoneInfo(self.state["zone"]))

    def arrival(self, one: dict) -> datetime:
        """When the check-in of a stay is, there."""
        listing = self.listings[one["listing"]]
        return datetime.combine(date.fromisoformat(one["check_in"]), time.fromisoformat(listing.get("check_in_time", "15:00")), zoneinfo.ZoneInfo(listing["zone"]))

    def busy(self, listing: dict, start: str, end: str, own: dict | None = None) -> str:
        """Why a listing is not free for every night from ``start`` to ``end``; nothing when it is."""
        if any(away["from"] < end and start < away["to"] for away in listing.get("unavailable", [])):
            return "not available"
        mine = (one for one in self.reservations if one is not own and one["listing"] == listing["id"] and one["status"] != "canceled")
        return "already booked by you" if any(one["check_in"] < end and start < one["check_out"] for one in mine) else ""

    def why_not(self, listing: dict, start: str, end: str, guests: int) -> str:
        """Why a stay cannot be booked; nothing when it can."""
        stay, least, most = nights({"check_in": start, "check_out": end}), listing.get("min_nights", 1), listing.get("max_nights", 1000)
        ahead = (date.fromisoformat(start) - self.today).days
        if ahead < -1 or ahead <= 1 and self.arrival({"listing": listing["id"], "check_in": start}) < self.now:
            return "the time to check in is past there"
        if ahead > FARTHEST:
            return f"it takes bookings for the next {FARTHEST} days only"
        if guests > listing["guests"]:
            return f"it takes {times(listing['guests'], 'guest')} at most"
        if not least <= stay <= most:
            return f"it takes stays of {times(least, 'night')} or more" if stay < least else f"it takes stays of {times(most, 'night')} at most"
        return f"it is {busy} for some of these nights" if (busy := self.busy(listing, start, end)) else ""

    def dates(self, start: str, end: str) -> None:
        for name, day in (("checkIn", start), ("checkOut", end)):
            try:
                if problem(DAY, day, name, {}):
                    raise ValueError
                date.fromisoformat(day)
            except ValueError:
                raise refuse(f"{name} must be a date as YYYY-MM-DD, such as {self.today + timedelta(days=30)}") from None
        if start >= end:
            raise refuse("checkOut must be after checkIn")

    def guests(self, adults: int, children: int = 0) -> int:
        if adults < 1 or children < 0:
            raise refuse("A stay needs 1 adult or more, and children cannot be fewer than 0")
        return adults + children

    def listing(self, text: str) -> dict:
        """The listing of an id or of its page's address."""
        found = re.fullmatch(r"(?:(?:https?://)?(?:www\.)?airbnb\.com/rooms/)?([0-9]+)/?(?:[?#].*)?", text.strip(), re.ASCII)
        if not found:
            raise refuse(f"{text!r} is neither the id of a listing nor the address of its page, such as {HOME}/rooms/12345678")
        if found[1] not in self.listings:
            raise refuse(f"Airbnb has no listing {found[1]}; airbnb_search tells the ids")
        return self.listings[found[1]]

    def reservation(self, text: str) -> dict:
        if not (one := next((one for one in self.reservations if one["id"] == text.strip().upper()), None)):
            raise refuse(f"There is no reservation {text!r} on this account; airbnb_get_reservations with type all tells them")
        return one

    def quote(self, listing: dict, start: str, end: str) -> dict:
        """What a stay costs, with the fields of a reservation."""
        price = {"check_in": start, "check_out": end, "price_per_night": listing["price_per_night"], "cleaning_fee": listing.get("cleaning_fee", 0)}
        base = nights(price) * cents(listing["price_per_night"]) + cents(price["cleaning_fee"])
        return price | {"service_fee": part(base, listing.get("service_fee_percent", 0)) / 100, "taxes": part(base, listing.get("tax_percent", 0)) / 100}

    def pricing(self, price: dict) -> dict:
        costs = bill(price)
        fees = {name: usd(costs[key]) if costs[key] else None for name, key in (("cleaningFee", "cleaning_fee"), ("serviceFee", "service_fee"), ("taxes", "taxes"))}
        return filled({"pricePerNight": usd(cents(price["price_per_night"])), "nights": nights(price), **fees, "total": usd(sum(costs.values())), "currency": "USD"})

    def bookable(self, listing: dict, start: str, end: str, guests: int) -> dict:
        """The price of a stay that can be booked."""
        self.dates(start, end)
        if why := self.why_not(listing, start, end, guests):
            raise refuse(f"Listing {listing['id']} cannot be booked from {start} to {end}: {why}")
        return self.quote(listing, start, end)

    def refund(self, one: dict) -> tuple[int, str]:
        """What cancelling a reservation now gives back, in cents, and why."""
        costs, stay, arrival, policy = bill(one), nights(one), self.arrival(one), self.listings[one["listing"]]["policy"]
        total, zone = sum(costs.values()), arrival.tzinfo
        # Days are counted by the clock there: a day before 3:00 PM is 3:00 PM the day before, though the clocks change between.
        def before(days: int) -> bool:
            return self.now <= arrival - timedelta(days=days)

        booked = datetime.fromisoformat(one["booked_at"])
        if one["status"] == "pending":
            return total, "The host has not accepted it, so nothing was charged"
        if stay < LONG_STAY and self.now - booked <= timedelta(hours=24) and booked <= arrival - timedelta(days=7):
            return total, "It was booked in the last 24 hours, at least 7 days before check-in"
        started = self.now >= arrival
        if stay >= LONG_STAY:
            policy, (full, half) = "Firm long-term", (30, None)
        else:
            full, half = DEADLINES[policy]
        if full and before(full):
            return total, f"{policy} policy: cancelled at least {times(full, 'day')} before check-in"
        spent = min(stay, max(0, (self.now.astimezone(zone).date() - date.fromisoformat(one["check_in"])).days))
        if policy == "Non-refundable":
            kept, taxes = Fraction(stay), Fraction(0)
        elif policy == "Flexible":
            kept = Fraction(min(stay, spent + 1))
            taxes = 1 - kept / stay
        elif policy == "Moderate":
            kept = Fraction(min(stay, spent + 1))
            kept += (stay - kept) / 2
            taxes = 1 - kept / stay if started else Fraction(1)
        elif policy == "Firm long-term":
            kept = Fraction(stay if started else min(stay, 30))
            taxes = Fraction(0 if started or stay < 30 else 1)
        else:
            kept = Fraction(stay, 2) if half and before(half) else Fraction(stay)
            taxes = Fraction(0 if started else 1)
        cleaning = 0 if started or policy == "Non-refundable" else costs["cleaning_fee"]
        return rounded(costs["nights"] * (1 - kept / stay)) + rounded(costs["taxes"] * taxes) + cleaning, f"{policy} policy: the time to cancel for a full refund is past"

    def policy(self, listing: dict, stay: int = 1) -> str:
        """What cancelling a stay of so many nights gives back, in words."""
        if stay >= LONG_STAY:
            return f"{LONG}."
        name, (full, half) = listing["policy"], DEADLINES[listing["policy"]]
        rules = [f"full refund until {times(full, 'day')} before check-in"] if full else []
        rules += [f"half of the nights refunded until {times(half, 'day')} before check-in, then none"] if half else [LATER[name]]
        return f"{name}: {'; '.join(rules)}. Full refund for 24 hours after booking, if that is at least 7 days before check-in."

    def rating(self, listing: dict) -> tuple[str | None, int]:
        """The rating of a listing, and of how many reviews it is."""
        if "rating" in listing:
            return f"{listing['rating']:.2f}", listing["review_count"]
        given = [review["rating"] for review in listing.get("reviews", [])]
        return (f"{rounded(Fraction(sum(given) * 100, len(given))) / 100:.2f}" if given else None), len(given)

    def card(self, listing: dict, price: dict | None = None) -> dict:
        """A listing as a search shows it."""
        rating, reviews = self.rating(listing)
        return filled({
            "id": listing["id"], "title": listing["title"], "url": f"{HOME}/rooms/{listing['id']}", "pricePerNight": usd(cents(listing["price_per_night"])),
            "totalPrice": usd(sum(bill(price).values())) if price else None, "rating": rating, "reviewCount": reviews, "location": listing["location"],
            "superhost": listing.get("superhost", False), "type": listing["type"], "guests": listing["guests"], "beds": listing["beds"], "baths": listing["baths"],
        })

    def named(self, listing: dict) -> tuple[set[str], set[str]]:
        """The names of the city a listing is in, or of a part of it, and those of its state and country."""
        parts = [part.strip() for part in listing["location"].split(",")]
        inner = max(1, len(parts) - (2 if parts[-1] == "United States" else 1))
        city, wide = [*parts[:inner], *listing.get("areas", [])], parts[inner:]
        if parts[-1] == "United States":
            city, wide = [*city, *(CITIES[part] for part in parts[:inner] if part in CITIES)], [*wide, *(SHORT[part] for part in wide if part in SHORT)]
        wide = [*wide, *COUNTRIES.get(parts[-1], [])]
        return {" ".join(apps.words(name)) for name in city} - {""}, {" ".join(apps.words(name)) for name in wide} - {""}

    def fits(self, listing: dict, asked: list[tuple[str, set[str]]]) -> tuple[int, int]:
        """How well a listing lies in the place asked for, by the names in each part of it: 3 in its city, 2 by its title, 1 only in
        its state or country, 0 not there; and how many of the words fit."""
        city, wide = self.named(listing)
        terms = [term for text, _ in asked for term in apps.terms(text)]
        words = [apps.has(term, listing["title"], *city, *wide) for term in terms]

        def after(at: int) -> bool:
            return all(names & (city | wide) for _, names in asked[at + 1:])

        if any(names & city and after(at) for at, (_, names) in enumerate(asked)):
            return 3, sum(words)
        if terms and all(words) and any(apps.has(term, listing["title"]) for term in terms):
            return 2, sum(words)
        # LA alone is Los Angeles, not Louisiana.
        return (1, sum(words)) if asked[0][1] & wide - {name.casefold() for name in CITIES.values()} and after(0) else (0, 0)

    def places(self, text: str) -> list[tuple[str, set[str]]]:
        """The parts of a place asked for, between its commas, each with the longest names of places in it: New York is not York."""
        known = {" ".join(apps.words(name)) for name in (*SHORT, *COUNTRIES)}.union(*(names for listing in self.state["listings"] for names in self.named(listing)))
        parts = [" ".join(apps.words(part)) for part in text.replace(".", "").split(",")]
        asked = []
        for part in [part for part in parts if part and not part.isdigit()]:
            names = {name for name in known if f" {name} " in f" {part} "}
            asked.append((part, {name for name in names if not any(name != other and f" {name} " in f" {other} " for other in names)}))
        return asked

    # The tools.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """Numbers and true or false also as texts, ids also as numbers; an empty value of an optional argument is none given."""
        schema, taken = tool["inputSchema"], {}
        for name, value in arguments.items():
            kind = schema["properties"].get(name, {}).get("type")
            if kind == "number" and isinstance(value, str) and re.fullmatch(r"\s*-?[0-9]{1,6}\s*", value, re.ASCII):
                value = int(value)
            elif kind == "boolean" and isinstance(value, str) and value.casefold() in ("true", "false"):
                value = value.casefold() == "true"
            elif kind == "string" and name.startswith("listingId") and type(value) is int:
                value = str(value)
            if kind == "number" and isinstance(value, float) and value.is_integer():
                value = int(value)
            if kind == "number" and (isinstance(value, float) or isinstance(value, int) and abs(value) > 10**6):
                raise refuse(f"{name} must be a whole number below a million")
            if name in schema.get("required", []) or name not in schema["properties"] or value not in (None, ""):
                taken[name] = value
        return taken

    def most(self, asked: int) -> int:
        if asked < 1:
            raise refuse("maxResults must be 1 or more")
        return min(asked, MOST_SHOWN)

    def airbnb_status(self) -> dict:
        user = self.state["user"]
        session = filled({"isLoggedIn": True, "userEmail": user.get("email"), "userName": user["name"], "lastUpdated": self.here().isoformat()})
        return {"success": True, "session": session, "message": f"Logged in as {user['name']}"}

    def airbnb_search(self, location: str, checkIn: str | None = None, checkOut: str | None = None, adults: int = 1, children: int = 0, infants: int = 0, pets: int = 0, maxResults: int = 10) -> dict:
        guests, most = self.guests(adults, children), self.most(maxResults)
        if min(infants, pets) < 0:
            raise refuse("infants and pets cannot be fewer than 0")
        if not (asked := self.places(location)):
            raise refuse("location must name a place, such as Paris, France")
        if (checkIn is None) != (checkOut is None):
            raise refuse("checkIn and checkOut go together")
        if checkIn is not None:
            self.dates(checkIn, checkOut)
        found = sorted(((*self.fits(listing, asked), listing) for listing in self.state["listings"]), key=lambda one: one[:2], reverse=True)
        shown = []
        for score, _, listing in found:
            free = not self.why_not(listing, checkIn, checkOut, guests) if checkIn else guests <= listing["guests"]
            if score and score == found[0][0] and free and (not pets or listing.get("pets", False)):
                shown.append(self.card(listing, self.quote(listing, checkIn, checkOut) if checkIn else None))
        return filled({"success": True, "location": location, "checkIn": checkIn, "checkOut": checkOut, "count": len(shown[:most]), "listings": shown[:most]})

    def airbnb_get_listing(self, listingIdOrUrl: str) -> dict:
        listing = self.listing(listingIdOrUrl)
        more = {
            "description": listing.get("description"), "amenities": listing.get("amenities", []), "hostName": listing["host"], "checkInTime": listing.get("check_in_time"), "checkOutTime": listing.get("check_out_time"),
            "cancellationPolicy": self.policy(listing) + (f" Stays of {LONG_STAY} nights or more: {LONG}." if listing.get("max_nights", 1000) >= LONG_STAY else ""), "rules": listing.get("rules", []),
        }
        return {"success": True, "listing": self.card(listing) | filled(more)}

    def airbnb_check_availability(self, listingId: str, checkIn: str, checkOut: str, adults: int = 1) -> dict:
        listing, guests = self.listing(listingId), self.guests(adults)
        self.dates(checkIn, checkOut)
        why, stay = self.why_not(listing, checkIn, checkOut, guests), nights({"check_in": checkIn, "check_out": checkOut})
        told = f"Listing is not available for these dates: {why}" if why else f"Listing is available for {times(stay, 'night')}"
        return {"success": True, "available": not why, "checkIn": checkIn, "checkOut": checkOut, "nights": stay, "message": told}

    def airbnb_get_price(self, listingId: str, checkIn: str, checkOut: str, adults: int = 1, children: int = 0) -> dict:
        listing = self.listing(listingId)
        price = self.bookable(listing, checkIn, checkOut, self.guests(adults, children))
        return {"success": True, "listingId": listing["id"], "checkIn": checkIn, "checkOut": checkOut, "pricing": self.pricing(price)}

    def airbnb_save_listing(self, listingId: str, wishlistName: str | None = None) -> dict:
        listing, name = self.listing(listingId), (wishlistName or "").strip()
        lists = self.state.setdefault("wishlists", [])
        wishlist = next((one for one in lists if not name or one["name"].strip().casefold() == name.casefold()), None)
        if wishlist is None:
            wishlist = {"name": name or "Wishlist", "listings": []}
            lists.append(wishlist)
        if listing["id"] in wishlist["listings"]:
            return {"success": True, "message": f"Listing {listing['id']} is already in wishlist \"{wishlist['name']}\""}
        wishlist["listings"].append(listing["id"])
        return {"success": True, "message": f"Listing {listing['id']} saved to wishlist \"{wishlist['name']}\""}

    def airbnb_get_saved(self) -> dict:
        return {"success": True, "wishlists": [{"name": one["name"], "count": len(one["listings"]), "listings": [self.card(self.listings[key]) for key in one["listings"]]} for one in self.wishlists]}

    def airbnb_book(self, listingId: str, checkIn: str, checkOut: str, adults: int = 1, children: int = 0, confirm: bool = False) -> dict:
        listing = self.listing(listingId)
        price = self.bookable(listing, checkIn, checkOut, self.guests(adults, children))
        instant = listing.get("instant_book", True) and nights(price) < INSTANT_BELOW
        if not confirm:
            kind = "" if instant else f" This will be a request: {listing['host']} has 24 hours to accept it, and you are charged only then."
            preview = {"listingId": listing["id"], "title": listing["title"], "checkIn": checkIn, "checkOut": checkOut, "adults": adults, "children": children, "pricing": self.pricing(price), "cancellationPolicy": self.policy(listing, nights(price))}
            preview["message"] = f"Booking not initiated. Call airbnb_book with confirm=true to proceed.{kind}"
            note = "Call airbnb_book with confirm=true to initiate booking. IMPORTANT: Only do this after getting explicit user confirmation."
            return {"success": True, "requiresConfirmation": True, "preview": preview, "note": note}
        one = {"id": self.new_code(), "listing": listing["id"], "adults": adults, "children": children, **price, "status": "confirmed" if instant else "pending", "booked_at": self.here().isoformat()}
        self.state.setdefault("reservations", []).append(one)
        if not instant:
            return {"success": True, "message": f"Request to book sent for {checkIn} - {checkOut}; it is not confirmed. {listing['host']} has 24 hours to accept it, and you are charged only then. Reservation: {one['id']}"}
        return {"success": True, "confirmationCode": one["id"], "message": f"Booking confirmed for {checkIn} - {checkOut}. Confirmation: {one['id']}"}

    def new_code(self) -> str:
        """The code of a new reservation, the same in each run of the same calls."""
        while True:
            made = hashlib.sha256(f"airbnb {self.today} {self.new_number()}".encode()).digest()
            code = "HM" + "".join(LETTERS[byte % len(LETTERS)] for byte in made[:8])
            if code not in [one["id"] for one in self.reservations]:
                return code

    def airbnb_get_reservations(self, type: str = "upcoming") -> dict:
        split = {"upcoming": [], "past": []}
        for one in sorted(self.reservations, key=lambda one: (one["check_in"], one["id"])):
            split["upcoming" if one["status"] != "canceled" and date.fromisoformat(one["check_out"]) >= self.local_day(one) else "past"].append(one)
        found = (split["upcoming"] if type != "past" else []) + (split["past"][::-1] if type != "upcoming" else [])
        shown = []
        for one in found:
            listing, day = self.listings[one["listing"]], self.local_day(one)
            open_until = one["status"] == "confirmed" and "review" not in one and date.fromisoformat(one["check_out"]) <= day <= self.last_day(one)
            shown.append(filled({
                "id": one["id"], "listingTitle": listing["title"], "listingUrl": f"{HOME}/rooms/{listing['id']}", "checkIn": one["check_in"], "checkOut": one["check_out"], "guests": one["adults"] + one.get("children", 0),
                "totalPrice": usd(sum(bill(one).values())), "refund": usd(cents(one["refund"])) if "refund" in one else None, "status": one["status"].capitalize(), "hostName": listing["host"], "confirmationCode": one["id"] if one["status"] != "pending" else None,
                "reviewUntil": self.last_day(one).isoformat() if open_until else None, "yourRating": one["review"]["rating"] if "review" in one else None,
            }))
        return {"success": True, "type": type, "count": len(shown), "reservations": shown}

    def airbnb_cancel_reservation(self, reservationId: str, confirm: bool = False) -> dict:
        one = self.reservation(reservationId)
        if one["status"] == "canceled":
            raise refuse(f"Reservation {one['id']} is already canceled")
        if date.fromisoformat(one["check_out"]) <= self.local_day(one):
            raise refuse(f"Reservation {one['id']} is over, so it cannot be canceled")
        back, why = self.refund(one)
        total = sum(bill(one).values())
        told = f"{usd(back)} of {usd(total)}. {why}." if one["status"] != "pending" else f"{why}."
        if not confirm:
            message = "Cancellation not initiated. Call airbnb_cancel_reservation with confirm=true to proceed."
            return {"success": False, "message": message, "refundInfo": f"Refund if canceled now: {told}" if one["status"] != "pending" else told}
        one |= {"status": "canceled", "refund": 0 if one["status"] == "pending" else back / 100}
        return {"success": True, "message": f"Reservation {one['id']} cancelled successfully.", "refundInfo": f"Refund: {told}" if back or total else told}

    def about(self, code: str | None, key: str | None) -> tuple[dict | None, dict]:
        """The reservation, if one is named, and the listing that messages are about."""
        one = self.reservation(code) if code is not None else None
        listing = self.listing(key) if key is not None else self.listings[one["listing"]]
        if one and one["listing"] != listing["id"]:
            raise refuse(f"Reservation {one['id']} is of listing {one['listing']}, not {listing['id']}; give one of the two")
        return one, listing

    def airbnb_message_host(self, message: str, reservationId: str | None = None, listingId: str | None = None) -> dict:
        if reservationId is None and listingId is None:
            raise refuse("Either reservationId or listingId is required.")
        if not message.strip():
            raise refuse("The message is empty")
        one, listing = self.about(reservationId, listingId)
        self.state.setdefault("messages", []).append({"listing": listing["id"], **({"reservation": one["id"]} if one else {}), "from": "guest", "at": self.here().isoformat(), "text": message})
        return {"success": True, "message": f"Message sent successfully to host {listing['host']}."}

    def airbnb_get_reviews(self, listingId: str, maxResults: int = 10) -> dict:
        listing, most = self.listing(listingId), self.most(maxResults)
        latest = sorted(listing.get("reviews", []), key=lambda review: review["date"], reverse=True)[:most]
        return {"success": True, "listingId": listing["id"], "count": len(latest), "reviews": [{"author": review["author"], "date": review["date"], "rating": str(review["rating"]), "text": review["text"]} for review in latest]}

    # Our own.

    def airbnb_get_messages(self, reservationId: str | None = None, listingId: str | None = None) -> dict:
        one, listing = self.about(reservationId, listingId) if reservationId is not None or listingId is not None else (None, None)
        shown = []
        for message in sorted(self.state.get("messages", []), key=lambda message: datetime.fromisoformat(message["at"])):
            if (one is None or message.get("reservation") == one["id"]) and (listing is None or message["listing"] == listing["id"]):
                place = self.listings[message["listing"]]
                who = place["host"] if message["from"] == "host" else self.state["user"]["name"]
                shown.append(filled({"from": who, "isHost": message["from"] == "host", "sentAt": message["at"], "text": message["text"], "listingId": place["id"], "listingTitle": place["title"], "reservationId": message.get("reservation")}))
        return {"success": True, "count": len(shown), "messages": shown}

    def airbnb_write_review(self, reservationId: str, rating: int, text: str) -> dict:
        one = self.reservation(reservationId)
        day, last = self.local_day(one), self.last_day(one)
        if one["status"] != "confirmed":
            raise refuse(f"Reservation {one['id']} is {one['status']}, so there is no stay to review")
        if "review" in one:
            raise refuse(f"You have already reviewed reservation {one['id']}, on {one['review']['date']}")
        if day < date.fromisoformat(one["check_out"]):
            raise refuse(f"The stay of reservation {one['id']} is not over; it can be reviewed from {one['check_out']} to {last}")
        if day > last:
            raise refuse(f"The time to review reservation {one['id']} ended on {last}, {REVIEW_DAYS} days after checkout")
        if not 1 <= rating <= 5 or not text.strip():
            raise refuse("A review needs a rating from 1 to 5 stars and a text")
        one["review"] = {"rating": rating, "text": text, "date": day.isoformat()}
        return {"success": True, "message": f"Review of {self.listings[one['listing']]['title']} submitted: {times(rating, 'star')}. Airbnb posts it once the host has reviewed you too, or after {last}."}
