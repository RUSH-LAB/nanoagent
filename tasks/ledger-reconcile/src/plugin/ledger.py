"""The case generator: one month of a small studio's bank statement and books, from a case number alone.

Every draw comes from SHA-256 of "ledger-reconcile:<case>" (counter mode, see Stream), never from
Python's hash() or the random module, so a case is the same on every machine and Python version.
GENERATOR_VERSION names this generator; the answer key pins it and the verifier refuses any other.

A case is built from transactions, each a bank line, the book entries it pays, or both:

- two tie groups: two or three counterparties whose entries share one book amount and whose bank lines
  all fall within the date window of all of the group's entries, so amount and date cannot tell them
  apart and only the descriptor against the vendor and memo can. A group is either merchants a reader
  can confuse (AMZN MKTP and AMAZON WEB SERVICES, SQ * and SQSP*, INTUIT *QBOOKS and INTUIT *MAILCHIMP)
  or two customers paying the same retainer, one by ACH and one by card through a processor;
- one split: one bank line paying two entries (a customer paying two invoices, one store receipt booked
  in two categories, or a processor paying out two card payments);
- payroll (Gusto), a cleared check, card processor payouts net of the processor's fee, and card
  purchases with lags of 0 to 3 days;
- unmatched items: bank lines the books lack (the bank's fee, interest, an autopay nobody booked) and
  entries the bank lacks (a check not yet cleared, a deposit in transit, a charge posted next month);
- in some cases a twin: two identical charges at one merchant on one day, booked as two entries on one
  day. Twins are interchangeable: the verifier counts either pairing as right.

Outside the tie groups and twins every book amount and every bank amount is unique in its case, and
each counterparty other than a twin's appears once, so the true matching is the only one that respects
the rules and the counterparties, up to swapping interchangeable items (tests/test_generator.py checks
this for every case). Lines and entries are shown in date order (ties in an order drawn from the
stream) and their ids are a drawn permutation, independent of the matching.
"""

from __future__ import annotations

import calendar
import hashlib
import re
from dataclasses import dataclass, field
from functools import cache

from contract import Processor

GENERATOR_VERSION = 1
CASES = 1000
SEED_PREFIX = "ledger-reconcile"
DATE_WINDOW = 3  # a bank line posts 0 to 3 days after each entry it pays
MIN_LINES = 12
MAX_LINES = 16
ACCOUNT = "Northwind Print & Design Studio, business checking account ending 4821"
FIRST_YEAR = 2025

# Each processor's fee: basis points of the card payment, plus a fixed part in cents, rounded half up to the cent.
FEES = {Processor.STRIPE: (290, 30), Processor.SQUARE: (260, 15), Processor.PAYPAL: (349, 49)}
PROCESSOR_NAMES = {Processor.STRIPE: "Stripe", Processor.SQUARE: "Square", Processor.PAYPAL: "PayPal"}
PAYOUT_DESCRIPTORS = {
    Processor.STRIPE: "STRIPE TRANSFER ST-{c12}",
    Processor.SQUARE: "SQUARE INC TRANSFER T{c10}",
    Processor.PAYPAL: "PAYPAL TRANSFER {d11}",
}

ALNUM = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
DIGITS = "0123456789"
WEEKDAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
HOURS = ["7AM", "8AM", "9AM", "10AM", "11AM", "12PM", "1PM", "2PM", "3PM", "4PM", "5PM", "6PM"]


class Stream:
    """Uniform draws from SHA-256(seed || counter): the same sequence for a case everywhere."""

    def __init__(self, case: int) -> None:
        self.seed = hashlib.sha256(f"{SEED_PREFIX}:{case}".encode()).digest()
        self.counter = 0

    def bits(self) -> int:
        block = hashlib.sha256(self.seed + self.counter.to_bytes(8, "big")).digest()
        self.counter += 1
        return int.from_bytes(block[:8], "big")

    def below(self, n: int) -> int:
        """Uniform in 0 .. n-1, by rejection so no value is favoured."""
        if n <= 0:
            raise ValueError(f"cannot draw below {n}")
        limit = (1 << 64) - (1 << 64) % n
        while True:
            value = self.bits()
            if value < limit:
                return value % n

    def between(self, low: int, high: int) -> int:
        return low + self.below(high - low + 1)

    def chance(self, numerator: int, denominator: int) -> bool:
        return self.below(denominator) < numerator

    def choice(self, items):
        return items[self.below(len(items))]

    def sample(self, items, k: int) -> list:
        pool = list(items)
        return [pool.pop(self.below(len(pool))) for _ in range(k)]

    def code(self, length: int, alphabet: str) -> str:
        return "".join(alphabet[self.below(len(alphabet))] for _ in range(length))


@dataclass(frozen=True)
class Vendor:
    key: str
    name: str
    descriptors: tuple[str, ...]
    memos: tuple[str, ...]
    low: int = 0  # cents
    high: int = 0
    prices: tuple[int, ...] = ()  # fixed plan prices, in cents, when the vendor bills plans


def V(key, name, descriptors, memos, low=0, high=0, prices=()):
    return Vendor(key, name, tuple(descriptors), tuple(memos), low, high, tuple(prices))


# Card merchants, as a bookkeeper names them and as the bank's descriptor shows them.
VENDORS = {
    vendor.key: vendor
    for vendor in [
        V("amazon", "Amazon", ["AMZN MKTP US*{c6}", "AMAZON.COM*{c6} AMZN.COM/BILL WA"],
          ["Amazon – printer paper", "Amazon – toner cartridges", "Amazon – USB-C cables", "Amazon – packing tape and mailers"], 1200, 18000),
        V("aws", "Amazon Web Services", ["AMAZON WEB SERVICES AWS.AMAZON.CO WA"], ["AWS – website hosting", "AWS – file backup storage"], 800, 12000),
        V("prime", "Amazon Prime", ["AMAZON PRIME*{c6} AMZN.COM/BILL WA"], ["Amazon Prime Business membership"], prices=[1499, 2299]),
        V("gworkspace", "Google Workspace", ["GOOGLE *GSUITE_NORTHWI", "GOOGLE*WORKSPACE {c8}"], ["Google Workspace – 4 seats"], prices=[2880, 5760]),
        V("gads", "Google Ads", ["GOOGLE *ADS{d10} CC@GOOGLE.COM"], ["Google Ads – search campaign"], 5000, 40000),
        V("qbo", "Intuit QuickBooks", ["INTUIT *QBOOKS ONLINE CL.INTUIT.COM CA"], ["QuickBooks Online subscription"], prices=[3800, 7500]),
        V("mailchimp", "Mailchimp", ["INTUIT *MAILCHIMP {c6}", "MAILCHIMP *MONTHLY MAILCHIMP.COM GA"], ["Mailchimp – newsletter plan"], prices=[1300, 2000]),
        V("bluebottle", "Blue Bottle Coffee", ["SQ *BLUE BOTTLE COFFEE OAKLAND CA"], ["Coffee for client meeting", "Coffee and pastries for the team"], 600, 4800),
        V("tonys", "Tony's Pizza Napoletana", ["SQ *TONYS PIZZA NAPOLE SAN FRANCISCO CA"], ["Pizza for team review night"], 3000, 12000),
        V("squarespace", "Squarespace", ["SQSP* INV{d8} SQUARESPACE.C NY", "SQSP* WEBSITE#{d8}"], ["Website plan (Squarespace)"], prices=[2300, 3300]),
        V("farmhouse", "Farmhouse Kitchen", ["TST* FARMHOUSE KITCHEN OAKLAND CA"], ["Client lunch – Farmhouse Kitchen"], 4000, 18000),
        V("doordash", "DoorDash", ["DD *DOORDASH ZACHSPIZZA", "DD *DOORDASH SWEETGREEN"], ["Team dinner (DoorDash)"], 3500, 15000),
        V("ubereats", "Uber Eats", ["UBER   *EATS HELP.UBER.COM CA"], ["Team lunch (Uber Eats)"], 2500, 12000),
        V("ubertrip", "Uber", ["UBER   *TRIP HELP.UBER.COM CA", "UBER *TRIP {c6}"], ["Uber – ride to client site", "Uber – ride from the airport"], 900, 6500),
        V("lyft", "Lyft", ["LYFT   *RIDE {dow} {hour}"], ["Lyft – ride to the print shop"], 800, 5500),
        V("shell", "Shell", ["SHELL OIL 574{d5}"], ["Fuel – delivery van"], 3500, 9500),
        V("chevron", "Chevron", ["CHEVRON 020{d4} OAKLAND CA"], ["Fuel – delivery van"], 3500, 9500),
        V("arco", "ARCO", ["ARCO#{d5} AMPM BERKELEY CA"], ["Fuel – delivery van"], 3000, 9000),
        V("fedex", "FedEx", ["FEDEX {d9} MEMPHIS TN"], ["FedEx – proofs to client overnight", "FedEx – samples to client"], 1800, 14000),
        V("ups", "UPS", ["UPS*{d10} 800-811-1648 GA"], ["UPS – shipment to client"], 1500, 12000),
        V("usps", "USPS", ["USPS PO {d10} OAKLAND CA"], ["Postage – mailers", "Postage – certified letter"], 700, 6000),
        V("staples", "Staples", ["STAPLES       00{d4}"], ["Staples – binders and folders", "Staples – printer ink"], 1500, 15000),
        V("officedepot", "Office Depot", ["OFFICE DEPOT #{d4}"], ["Office Depot – desk organizers", "Office Depot – label printer tape"], 1500, 15000),
        V("homedepot", "The Home Depot", ["THE HOME DEPOT #{d4} OAKLAND CA"], ["Home Depot – shelving brackets", "Home Depot – display boards"], 2000, 25000),
        V("costco", "Costco", ["COSTCO WHSE #{d4} RICHMOND CA"], ["Costco – office snacks", "Costco – cleaning supplies"], 3000, 25000),
        V("adobe", "Adobe", ["ADOBE  *CREATIVE CLD 408-536-6000 CA", "ADOBE *ADOBE.LY/ENUS"], ["Adobe Creative Cloud – monthly"], prices=[5999, 8999]),
        V("dropbox", "Dropbox", ["DROPBOX*{c10} DB.TT/CCHELP CA"], ["Dropbox Business"], prices=[1800, 2400]),
        V("zoom", "Zoom", ["ZOOM.US 888-799-9666 CA"], ["Zoom Pro subscription"], prices=[1333, 2199]),
        V("slack", "Slack", ["SLACK T0{c8} DUBLIN"], ["Slack Pro – team workspace"], prices=[875, 2625]),
        V("canva", "Canva", ["CANVA* I{d5}-{d7}"], ["Canva Pro"], prices=[1299, 2999]),
        V("msft", "Microsoft", ["MSFT * E0400{c6} MSBILL.INFO WA"], ["Microsoft 365 Business Standard"], prices=[1250, 3750]),
        V("apple", "Apple", ["APPLE.COM/BILL 866-712-7753 CA"], ["iCloud+ storage"], prices=[299, 999]),
        V("paperpine", "Paper & Pine Studio (Etsy)", ["PAYPAL *PAPERPINEST 402-935-7733 CA"], ["Custom rubber stamps (Etsy)"], 2500, 14000),
        V("namecheap", "Namecheap", ["PAYPAL *NAMECHEAP 402-935-7733 CA"], ["Domain renewal – northwindstudio.com"], prices=[1498, 1698]),
        V("fiverr", "Fiverr", ["PAYPAL *FIVERR 402-935-7733 CA"], ["Fiverr – logo vectorizing"], 3000, 25000),
        V("godaddy", "GoDaddy", ["DNH*GODADDY#{d7} 480-505-8855 AZ"], ["Domain renewal – northwind.design"], prices=[2299, 2499]),
        V("meta", "Meta (Facebook ads)", ["FACEBK *{c10} 650-543-4800 CA"], ["Facebook ads – {month} campaign"], 5000, 35000),
        V("linkedin", "LinkedIn", ["LINKEDIN PRE {d9} LNKD.IN/BILL CA"], ["LinkedIn Premium"], prices=[3999, 5999]),
        V("comcast", "Comcast Business", ["COMCAST BUSINESS 800-391-3000"], ["Internet – {month}"], 8900, 18900),
        V("pge", "PG&E", ["PGANDE WEB ONLINE {c6}"], ["Electricity – {prevmonth} bill"], 12000, 38000),
        V("verizon", "Verizon Wireless", ["VZWRLSS*APOCC VISB"], ["Cell phones – 2 lines"], 9000, 18000),
        V("parkmobile", "ParkMobile", ["PARKMOBILE {d6} ATLANTA GA"], ["Parking – client meeting downtown", "Parking – site visit"], 400, 1400),
    ]
}

# Merchants a reader can mix up, and amounts several of them plausibly charge: a tie group's shared amount.
FAMILIES = {
    "amazon": (("amazon", "aws", "prime"), (1499, 2499, 4999)),
    "google": (("gworkspace", "gads"), (7200, 14400)),
    "intuit": (("qbo", "mailchimp"), (3500, 6500)),
    "square": (("bluebottle", "tonys", "squarespace"), (3600, 4500)),
    "food": (("farmhouse", "doordash", "ubereats", "tonys"), (6450, 8800, 11200)),
    "rides": (("ubertrip", "ubereats", "lyft"), (2475, 3150)),
    "fuel": (("shell", "chevron", "arco"), (5200, 6000, 7500)),
    "shipping": (("fedex", "ups", "usps"), (2450, 4875)),
    "office": (("staples", "officedepot", "homedepot", "costco", "amazon"), (4999, 8999, 12000)),
    "software": (("adobe", "dropbox", "zoom", "slack", "canva", "msft"), (1500, 2500, 5499)),
    "paypal": (("paperpine", "namecheap", "fiverr"), (4500, 9500)),
    "web": (("squarespace", "godaddy", "namecheap"), (2300, 3600)),
    "ads": (("meta", "gads", "linkedin"), (5999, 15000)),
    "utilities": (("comcast", "pge", "verizon"), (14250, 16800)),
}
STORES = ("costco", "homedepot", "staples", "officedepot", "amazon")  # one receipt booked in two categories
TWINS = ("ubertrip", "bluebottle", "usps", "parkmobile")  # two identical charges on one day

# Customers: the books' name and the name their bank sends with an ACH payment.
CUSTOMERS = (
    ("hartley", "Hartley Dental Group", "HARTLEY DENTAL GRP"),
    ("linmoss", "Lin & Moss Architects", "LIN AND MOSS ARCHI"),
    ("pacific", "Pacific Bakery Co.", "PACIFIC BAKERY CO"),
    ("oakridge", "Oakridge Yoga", "OAKRIDGE YOGA LLC"),
    ("fernwood", "Fernwood Realty", "FERNWOOD RLTY INC"),
    ("bayview", "Bayview Pediatrics", "BAYVIEW PEDIATRIC"),
    ("summit", "Summit Climbing Gym", "SUMMIT CLIMBING"),
    ("greenleaf", "Greenleaf Market", "GREENLEAF MKT INC"),
)
SERVICES = (
    "brochure design", "logo refresh", "menu printing", "website update", "storefront signage",
    "packaging design", "event posters", "business cards",
)
RETAINERS = (75000, 120000, 150000, 200000, 250000)
# Payees paid by check: who, what for, and the amount range in cents.
CHECK_PAYEES = (
    ("rivera", "Rivera Landscaping", "grounds care, {month}", 18000, 42000),
    ("cityoak", "City of Oakland", "business license renewal", 9500, 31000),
    ("printworks", "Bay Printworks", "large-format prints", 22000, 86000),
    ("chen", "Maria Chen", "illustration work, {month}", 40000, 160000),
    ("harbor", "Harbor Properties LLC", "studio rent, {month}", 240000, 380000),
)


@dataclass
class Bank:
    day: int
    descriptor: str
    cents: int
    processor: Processor | None
    party: str  # who the line is with, as far as its own text tells


@dataclass
class Entry:
    day: int
    memo: str
    vendor: str
    cents: int
    party: str  # who the entry is with
    via: str | None = None  # the bank-side party that pays it when the bank's text names only a processor or channel


@dataclass
class Txn:
    bank: Bank | None
    entries: list[Entry] = field(default_factory=list)


@dataclass(frozen=True)
class Case:
    case: int
    year: int
    month: int
    last: int  # the month's last day
    lines: tuple[tuple[str, Bank], ...]  # (id, line) in statement order
    entries: tuple[tuple[str, Entry], ...]  # (id, entry) in ledger order
    matches: tuple[tuple[str, tuple[str, ...]], ...]  # (bank id, entry ids), by bank id
    unmatched_bank: tuple[str, ...]
    unmatched_books: tuple[str, ...]

    def date(self, day: int) -> str:
        return f"{self.year:04d}-{self.month:02d}-{day:02d}"

    @property
    def period(self) -> tuple[str, str]:
        return self.date(1), self.date(self.last)


def fee(cents: int, processor: Processor) -> int:
    """A processor's fee on a card payment of ``cents``: its percent, rounded half up to the cent, plus its fixed part."""
    points, fixed = FEES[processor]
    return (cents * points + 5000) // 10000 + fixed


def net(cents: int, processor: Processor | None) -> int:
    return cents if processor is None else cents - fee(cents, processor)


def period_of(case: int) -> tuple[int, int, int]:
    """The case's year, month and last day: case 0 is January 2025, and the months cycle over two years."""
    year = FIRST_YEAR + (case // 12) % 2
    month = case % 12 + 1
    return year, month, calendar.monthrange(year, month)[1]


class Builder:
    """Draws one case's transactions, keeping counterparties and book amounts unique where the rules need them."""

    def __init__(self, case: int) -> None:
        self.case = case
        self.stream = Stream(case)
        self.year, self.month, self.last = period_of(case)
        self.txns: list[Txn] = []
        self.parties: set[str] = set()
        self.book_cents: set[int] = set()  # signed cents of every entry so far
        self.invoice = 5100 + self.stream.below(400)
        self.customers = self.stream.sample(CUSTOMERS, len(CUSTOMERS))
        self.processors = self.stream.sample(list(Processor), len(Processor))
        self.payouts = 0

    # ----- text -----

    def fill(self, template: str, day: int) -> str:
        prev = 12 if self.month == 1 else self.month - 1
        text = template.replace("{month}", calendar.month_name[self.month]).replace("{prevmonth}", calendar.month_name[prev])
        text = text.replace("{dow}", WEEKDAYS[calendar.weekday(self.year, self.month, day)])
        if "{hour}" in text:
            text = text.replace("{hour}", self.stream.choice(HOURS))

        def code(found: re.Match) -> str:
            return self.stream.code(int(found.group(2)), ALNUM if found.group(1) == "c" else DIGITS)

        return re.sub(r"\{([cd])(\d+)\}", code, text)

    def next_invoice(self) -> int:
        self.invoice += 1 + self.stream.below(3)
        return self.invoice

    # ----- bookkeeping -----

    def taken(self, cents: int) -> bool:
        return cents in self.book_cents or -cents in self.book_cents

    def fresh(self, low: int, high: int, prices: tuple[int, ...] = ()) -> int | None:
        """An amount in cents no entry of the case has yet (from the plan prices when there are some); None
        when there is none."""
        if prices:
            free = [cents for cents in prices if not self.taken(cents)]
            return self.stream.choice(free) if free else None
        for _ in range(200):
            cents = self.stream.between(low, high)
            if not self.taken(cents):
                return cents
        return None

    def must(self, low: int, high: int) -> int:
        cents = self.fresh(low, high)
        if cents is None:
            raise RuntimeError(f"case {self.case}: no fresh amount in {low}..{high}")
        self.book_cents.add(cents)  # reserved at once, so the next draw differs even before the entry is added
        self.book_cents.add(-cents)
        return cents

    def claim(self, party: str) -> None:
        if party in self.parties:
            raise RuntimeError(f"case {self.case}: {party} used twice")
        self.parties.add(party)

    def unused(self, keys) -> list[str]:
        return [key for key in keys if key not in self.parties]

    def add(self, bank: Bank | None, entries: list[Entry]) -> None:
        self.book_cents.update(entry.cents for entry in entries)
        if bank is not None and bank.processor is not None:
            self.payouts += 1
        self.txns.append(Txn(bank, entries))

    def take_customer(self) -> tuple[str, str, str]:
        customer = next(c for c in self.customers if c[0] not in self.parties)
        self.claim(customer[0])
        return customer

    def take_processor(self) -> Processor:
        processor = self.processors.pop()
        self.claim(f"payout:{processor.value}")
        return processor

    # ----- lines and entries -----

    def card_entry(self, key: str, cents: int, day: int, memo: str | None = None) -> Entry:
        vendor = VENDORS[key]
        return Entry(day, self.fill(memo or self.stream.choice(vendor.memos), day), vendor.name, -cents, key)

    def card_line(self, key: str, cents: int, entry_day: int, bank_day: int) -> Bank:
        descriptor = self.fill(self.stream.choice(VENDORS[key].descriptors), entry_day)
        return Bank(bank_day, descriptor, -cents, None, key)

    def invoice_entry(self, customer: tuple[str, str, str], cents: int, day: int, how: str, via: str | None) -> Entry:
        key, name, _ach = customer
        memo = f"Invoice {self.next_invoice()} – {self.stream.choice(SERVICES)} ({how})"
        return Entry(day, memo, name, cents, key, via)

    def ach_line(self, customer: tuple[str, str, str], day: int, cents: int) -> Bank:
        return Bank(day, f"ACH CREDIT {customer[2]} PMT {self.stream.code(6, DIGITS)}", cents, None, customer[0])

    def payout_line(self, processor: Processor, day: int, cents: int) -> Bank:
        return Bank(day, self.fill(PAYOUT_DESCRIPTORS[processor], day), cents, processor, f"payout:{processor.value}")

    def by_card(self, processor: Processor) -> tuple[str, str]:
        return f"paid by card, {PROCESSOR_NAMES[processor]}", f"payout:{processor.value}"

    def window(self) -> tuple[list[int], list[int]]:
        """Days for a tie group: entries on D or D+1, bank lines on D+1 to D+3, so every bank line of the group
        is 0 to 3 days after every entry of it."""
        base = self.stream.between(2, self.last - 4)
        return [base, base + 1], [base + 1, base + 2, base + 3]

    # ----- transactions -----

    def merchant_group(self, size: int, families: list[str]) -> str:
        """``size`` merchants a reader can confuse, charging one shared amount within one window."""
        names = [name for name in families if len(self.unused(FAMILIES[name][0])) >= size]
        for name in self.stream.sample(names, len(names)):
            members, shared = FAMILIES[name]
            amounts = [cents for cents in shared if not self.taken(cents)]
            if amounts:
                break
        else:
            raise RuntimeError(f"case {self.case}: no family left for a tie group")
        cents = self.stream.choice(amounts)
        entry_days, bank_days = self.window()
        for key in self.stream.sample(self.unused(members), size):
            self.claim(key)
            day = self.stream.choice(entry_days)
            self.add(self.card_line(key, cents, day, self.stream.choice(bank_days)), [self.card_entry(key, cents, day)])
        return name

    def retainer_group(self) -> None:
        """Two customers paying the same retainer within one window: one by ACH, one by card through a processor."""
        cents = self.stream.choice([c for c in RETAINERS if not self.taken(c)])
        entry_days, bank_days = self.window()
        ach, card = self.take_customer(), self.take_customer()
        processor = self.take_processor()
        day = self.stream.choice(entry_days)
        self.add(self.ach_line(ach, self.stream.choice(bank_days), cents), [self.invoice_entry(ach, cents, day, "ACH", None)])
        how, via = self.by_card(processor)
        day = self.stream.choice(entry_days)
        bank = self.payout_line(processor, self.stream.choice(bank_days), net(cents, processor))
        self.add(bank, [self.invoice_entry(card, cents, day, how, via)])

    def split(self) -> str:
        """One bank line paying two entries."""
        kind = self.stream.choice(["invoices", "receipt", "payout"])
        start = self.stream.between(2, self.last - 4)
        days = [start, start + self.stream.below(2)]
        if kind == "invoices":  # a customer pays two invoices with one ACH payment
            customer = self.take_customer()
            amounts = [self.must(30000, 250000), self.must(30000, 250000)]
            entries = [self.invoice_entry(customer, cents, day, "ACH", None) for cents, day in zip(amounts, days, strict=True)]
            self.add(self.ach_line(customer, start + 1 + self.stream.below(2), sum(amounts)), entries)
        elif kind == "receipt":  # one store receipt, booked in two categories
            key = self.stream.choice(self.unused(STORES))
            self.claim(key)
            vendor = VENDORS[key]
            amounts = [self.must(vendor.low, vendor.high), self.must(vendor.low, vendor.high)]
            memos = self.stream.sample(vendor.memos, 2)
            entries = [self.card_entry(key, cents, start, memo) for cents, memo in zip(amounts, memos, strict=True)]
            self.add(self.card_line(key, sum(amounts), start, start + self.stream.below(DATE_WINDOW + 1)), entries)
        else:  # a processor pays out two card payments at once, each less its fee
            processor = self.take_processor()
            how, via = self.by_card(processor)
            entries = [self.invoice_entry(self.take_customer(), self.must(20000, 180000), day, how, via) for day in days]
            total = sum(net(entry.cents, processor) for entry in entries)
            self.add(self.payout_line(processor, start + 1 + self.stream.below(2), total), entries)
        return kind

    def payroll(self) -> None:
        """Gusto debits net pay, and in some months the payroll taxes apart, on the 15th or a day later."""
        parts = [("gusto-net", "NET", "net pay", 380000, 920000)]
        if self.stream.chance(1, 2):
            parts.append(("gusto-tax", "TAX", "payroll taxes", 90000, 260000))
        for party, word, what, low, high in parts:
            self.claim(party)
            cents = self.must(low, high)
            entry = Entry(15, f"Payroll – {what}, period ending {self.month:02d}/14", "Gusto", -cents, party)
            bank = Bank(15 + self.stream.below(2), f"ACH DEBIT GUSTO {word} {self.stream.code(6, ALNUM)} PAYROLL", -cents, None, party)
            self.add(bank, [entry])

    def cleared_check(self) -> tuple[int, tuple]:
        """A check that cleared 1 to 3 days after it was written; returns its number and another payee."""
        first, second = self.stream.sample(CHECK_PAYEES, 2)
        number = 1040 + self.stream.below(60)
        key, name, purpose, low, high = first
        self.claim(key)
        cents = self.must(low, high)
        day = self.stream.between(1, self.last - 4)
        entry = Entry(day, f"Check {number} – {name}, {self.fill(purpose, day)}", name, -cents, key)
        self.add(Bank(day + 1 + self.stream.below(DATE_WINDOW), f"CHECK {number}", -cents, None, key), [entry])
        return number, second

    def standalone_payout(self) -> None:
        processor = self.take_processor()
        how, via = self.by_card(processor)
        cents = self.must(15000, 240000)
        day = self.stream.between(1, self.last - 4)
        entry = self.invoice_entry(self.take_customer(), cents, day, how, via)
        self.add(self.payout_line(processor, day + 1 + self.stream.below(DATE_WINDOW), net(cents, processor)), [entry])

    def standalone_ach(self) -> None:
        customer = self.take_customer()
        cents = self.must(25000, 400000)
        day = self.stream.between(1, self.last - 3)
        self.add(self.ach_line(customer, day + self.stream.below(2), cents), [self.invoice_entry(customer, cents, day, "ACH", None)])

    def mobile_deposit(self) -> None:
        """A customer's check, deposited by phone: the bank's text names no one."""
        customer = self.take_customer()
        self.claim("mobile-deposit")
        cents = self.must(20000, 300000)
        day = self.stream.between(1, self.last - 5)
        entry = self.invoice_entry(customer, cents, day, f"check #{2000 + self.stream.below(8000)} deposited", "mobile-deposit")
        bank = Bank(day + self.stream.below(2), f"MOBILE DEPOSIT REF {self.stream.code(10, DIGITS)}", cents, None, "mobile-deposit")
        self.add(bank, [entry])

    def twin(self) -> None:
        """Two identical charges at one merchant on one day, booked as two entries on one day: interchangeable."""
        key = self.stream.choice(self.unused(TWINS))
        self.claim(key)
        vendor = VENDORS[key]
        cents = self.must(vendor.low, vendor.high)
        day = self.stream.between(1, self.last - 4)
        bank_day = day + self.stream.below(DATE_WINDOW + 1)
        for memo in self.stream.sample(vendor.memos, 2):
            self.add(self.card_line(key, cents, day, bank_day), [self.card_entry(key, cents, day, memo)])

    def purchase(self, bank: bool = True) -> None:
        """A card purchase at a merchant not yet in the case, at an amount no entry has; without a bank line
        when it posts after the statement."""
        for key in self.stream.sample(self.unused(VENDORS), len(self.unused(VENDORS))):
            vendor = VENDORS[key]
            cents = self.fresh(vendor.low, vendor.high, vendor.prices)
            if cents is not None:
                break
        else:
            raise RuntimeError(f"case {self.case}: no merchant left for a purchase")
        self.claim(key)
        if not bank:
            self.add(None, [self.card_entry(key, cents, self.last)])
            return
        day = self.stream.between(1, self.last - DATE_WINDOW)
        self.add(self.card_line(key, cents, day, day + self.stream.below(DATE_WINDOW + 1)), [self.card_entry(key, cents, day)])

    def bank_only(self, kinds: list[str]) -> None:
        """Bank lines the books lack."""
        for kind in kinds:
            self.claim(kind)
            if kind == "bank-fee":
                bank = Bank(self.last, "MONTHLY MAINTENANCE FEE", -self.stream.choice([1200, 1500, 2500]), None, kind)
            elif kind == "bank-interest":
                bank = Bank(self.last, "INTEREST PAYMENT", self.stream.between(37, 412), None, kind)
            elif kind == "statefarm":
                descriptor = f"ACH DEBIT STATE FARM INS {self.stream.code(6, DIGITS)}"
                bank = Bank(self.stream.between(3, self.last - 2), descriptor, -self.must(9000, 26000), None, kind)
            else:
                descriptor = f"IRS USATAXPYMT {self.stream.code(15, DIGITS)}"
                bank = Bank(self.stream.between(10, self.last - 2), descriptor, -self.must(50000, 180000), None, kind)
            self.add(bank, [])

    def books_only(self, kinds: list[str], check_number: int, payee: tuple) -> None:
        """Entries the bank lacks."""
        for kind in kinds:
            if kind == "uncleared-check":
                key, name, purpose, low, high = payee
                self.claim(key)
                cents = self.must(low, high)
                day = self.stream.between(self.last - 3, self.last)
                memo = f"Check {check_number + 1 + self.stream.below(3)} – {name}, {self.fill(purpose, day)}"
                self.add(None, [Entry(day, memo, name, -cents, key)])
            elif kind == "deposit-in-transit":
                customer = self.take_customer()
                how = f"check #{2000 + self.stream.below(8000)} deposited"
                self.add(None, [self.invoice_entry(customer, self.must(20000, 300000), self.last, how, "mobile-deposit")])
            else:
                self.purchase(bank=False)

    def build(self) -> list[Txn]:
        s = self.stream
        target = s.between(MIN_LINES, MAX_LINES)
        families = list(FAMILIES)
        first = self.merchant_group(2 + s.below(2), families)
        if s.chance(1, 2):
            self.retainer_group()
        else:
            self.merchant_group(2, [name for name in families if name != first])
        self.split()
        self.payroll()
        check_number, payee = self.cleared_check()
        if self.payouts == 0:
            self.standalone_payout()
        if s.chance(1, 2):
            self.standalone_ach()
        if s.chance(1, 2):
            self.mobile_deposit()
        if s.chance(1, 3):
            self.twin()
        bank_kinds = s.sample(["bank-fee", "bank-interest", "statefarm", "irs"], 1 + s.below(2))
        books_kinds = s.sample(["uncleared-check", "deposit-in-transit", "pending-charge"], 1 + s.below(2))
        lines = sum(txn.bank is not None for txn in self.txns) + len(bank_kinds)
        for _ in range(target - lines):
            self.purchase()
        self.bank_only(bank_kinds)
        self.books_only(books_kinds, check_number, payee)
        return self.txns


@cache
def generate(case: int) -> Case:
    if not 0 <= case < CASES:
        raise ValueError(f"case must be from 0 to {CASES - 1}, not {case}")
    builder = Builder(case)
    txns = builder.build()
    stream = builder.stream
    # Shown in date order, ties in an order drawn from the stream; ids are a drawn permutation of b01.. and
    # e01.., so neither an item's place nor its id says anything about the matching.
    banks = sorted(((t.bank.day, stream.bits(), index) for index, t in enumerate(txns) if t.bank is not None))
    labels = stream.sample(range(1, len(banks) + 1), len(banks))
    bank_id = {index: f"b{label:02d}" for label, (_day, _tie, index) in zip(labels, banks, strict=True)}
    books = sorted(((e.day, stream.bits(), index, k) for index, t in enumerate(txns) for k, e in enumerate(t.entries)))
    labels = stream.sample(range(1, len(books) + 1), len(books))
    entry_id = {(index, k): f"e{label:02d}" for label, (_day, _tie, index, k) in zip(labels, books, strict=True)}
    lines = tuple((bank_id[index], txns[index].bank) for _day, _tie, index in banks)
    entries = tuple((entry_id[(index, k)], txns[index].entries[k]) for _day, _tie, index, k in books)
    matches, unmatched_bank, unmatched_books = [], [], []
    for index, txn in enumerate(txns):
        ids = sorted(entry_id[(index, k)] for k in range(len(txn.entries)))
        if txn.bank is None:
            unmatched_books += ids
        elif not ids:
            unmatched_bank.append(bank_id[index])
        else:
            matches.append((bank_id[index], tuple(ids)))
    return Case(
        case=case,
        year=builder.year,
        month=builder.month,
        last=builder.last,
        lines=lines,
        entries=entries,
        matches=tuple(sorted(matches)),
        unmatched_bank=tuple(sorted(unmatched_bank)),
        unmatched_books=tuple(sorted(unmatched_books)),
    )
