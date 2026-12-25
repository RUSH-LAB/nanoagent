"""Robinhood, through Robinhood's own trading connector.

The tools and their schemas (connector.json, 30 of its 104 tools) are those of Robinhood's MCP server,
https://agent.robinhood.com/mcp/trading, as it answered tools/list on 2026-12-15, published in
https://github.com/likefudan/rh-mcp at 78cadd4f (src/rh_mcp/manifests/read-manifest.json; Apache-2.0, see LICENSE and
NOTICE). That licence is the capture's; for the tools' texts, which are Robinhood's, no licence was found. The server's
code is not public: none of it is here. Left out are its options, paired orders, approvals, market research, scanners,
alerts, banking and charts; the lists of option and paired orders are there, and always empty.

What Robinhood does follows the tools' own descriptions and its help pages, https://robinhood.com/us/en/support/articles/:

  * trading-with-your-agent: the agent reads every account and trades in the one that is ``agentic_allowed``;
  * tax-lots, wash-sales, average-cost: a sale takes the oldest shares first unless it names lots; a lot's cost is its tax
    cost, which a wash sale raises: a loss on shares whose replacement was bought within 30 days before or after the sale
    goes to the replacement. The average cost leaves wash sales out; a retirement account's is an average of the buys, a
    transfer's price aside, and its lots cannot be chosen;
  * extendedhours-trading, market-order-update, stop-order, why-was-my-order-rejected: when an order runs, the buying power
    it holds, the stop that is refused, a sale in dollars of at most 95% of a position;
  * nyse.com/markets/hours-calendars: the days the exchange is closed, or closes at 13:00;
  * settlement-and-buying-power: a cash account's sales can be spent one trading day later;
  * trading-fees-on-robinhood: the SEC's and FINRA's fees on a sale.

"Now" is midnight, New York time: the stock market is closed, so an order the agent places waits (``queued``), holding
buying power or shares, and never fills. With ``"fills": true`` in the data the market is open: a market order, and a limit
the quote meets, fill at once, at the ask or the bid. Crypto trades at any hour, so its orders always do.

Answers of the real server that github.com/rinebob/rel-str records (e143a15d; no licence, so nothing of it is copied) were
read as evidence of how it behaves: the form ``API error 404: {...}``; the time buckets of the profits, listed even when
empty, though the schema says none are; and the rate of return as a fraction, -0.1 for a loss of 10%, though the schema
says 10 is 10%.

Where Robinhood documents nothing, the choice made here is this:

  * wash sales: the earliest-bought unsold shares in the window take the loss, each once, in the same account, crypto and
    retirement accounts aside; they may be of the same purchase as the shares sold; a lot adjusted in part shows as one
    lot for each cost; ``open_date`` stays the purchase's;
  * each fill opens its own lot, and is its own line in the profit tools; fees are in neither costs nor gains;
  * no margin: the buying power is the cash not held by orders; a limit for the extended or 24-hour session waits too;
  * a search finds the exact symbol, then symbols, then words of names that begin so; bars are daily or longer;
  * a crypto stop holds buying power as a stock's does, and lasts from the minute it is made;
  * all the errors' words, and the names of a review's alerts, in the form its schema tells; pages of 100 where the tool
    names no size.

The data file: ``accounts``, ``instruments`` and maybe ``currency_pairs``, ``watchlists`` and ``fills``. Orders are the only
record of trades: positions, lots, costs and profits are worked out from them. Money and quantities are texts; times are New
York's, as 2026-02-02T10:14:09.

  * An account has ``account_number``, ``rhs_account_number``, ``type`` (cash, margin, limited_margin),
    ``brokerage_account_type`` (individual, or one of RETIREMENT), ``is_default``, ``agentic_allowed``, ``cash`` as it is
    now, ``orders``, and maybe ``nickname``, ``crypto_account_number`` and ``opening_lots``: shares of older years or a
    transfer, there from ``open_date``.
  * An order has ``id``, ``symbol`` (a crypto pair's: BTC-USD), ``side``, ``type`` (market, limit, stop_market, for crypto
    stop_loss, stop_limit), ``state``, ``quantity`` or ``dollar_amount``, ``created_at``, ``fills`` [{at, quantity, price,
    fees}], and when they apply ``limit_price``, ``stop_price``, ``time_in_force`` (else as lasts() says),
    ``market_hours`` (regular_hours), ``placed_agent`` (user), ``ref_id``, ``updated_at``, ``reject_reason`` and ``lots``,
    the shares a sale names.
  * An instrument has ``symbol``, ``name``, ``last`` (the last session's close), ``bid`` and ``ask``, both within
    10% of it, ``previous_close`` (of the session before), and maybe ``simple_name``, ``bars``, one a trading day, and false
    for ``tradeable``, ``fractional`` or ``all_day``. A currency pair has what DATA names, as the connector shows it.
  * A watchlist has ``id``, ``name``, ``symbols``, maybe ``icon_emoji``, ``description`` and ``owner`` (robinhood: one of
    Robinhood's lists, which the person follows).
"""

import functools
import json
import re
import uuid
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_DOWN, ROUND_HALF_UP, ROUND_UP, Decimal
from zoneinfo import ZoneInfo

from apps import App, ToolError, problem

NEW_YORK = ZoneInfo("America/New_York")
DAY = timedelta(days=1)
CENT, SHARE = Decimal("0.01"), Decimal("0.000001")
WASH_DAYS = 30
OPEN = ("new", "queued", "unconfirmed", "confirmed", "partially_filled", "pending_cancelled")
PARTLY = ("partially_filled", "partially_filled_rest_cancelled")
# Crypto's states: one spelling of its own, and no state for an order cancelled after some of it filled.
CRYPTO_STATES = ("new", "queued", "unconfirmed", "confirmed", "partially_filled", "filled", "canceled", "rejected", "failed", "voided")
STOCK_STATES = (*OPEN, "filled", "cancelled", "rejected", "failed", "voided", "partially_filled_rest_cancelled")
# The states a filter may name beside those an order here can have.
OTHER_STATES = ("locate_completed", "inactive", "locating", "locate_failed")
# How many days a crypto order lasts.
CRYPTO_DAYS = {"gfd": 1, "gfw": 7, "gfm": 30, "gtc": 90}
RETIREMENT = ("ira_traditional", "ira_roth", "ira_traditional_inherited", "ira_roth_inherited")
STOCK_TYPES, CRYPTO_TYPES = ("market", "limit", "stop_market", "stop_limit"), ("market", "limit", "stop_loss", "stop_limit")
SPANS = ("day", "week", "month", "3month", "ytd", "year", "all")
INTERVALS = (
    "15second", "30second", "minute", "5minute", "10minute", "15minute", "30minute", "hour", "4hour",
    "day", "week", "month", "3month", "6month", "year", "5year", "10year", "20year", "50year",
)
LISTED = ["instrument", "currency_pair", "index", "futures"]
SIGN_UP = "https://robinhood.com/us/en/support/articles/cryptocurrency-investing/"

TEXT, FLAG = {"type": "string"}, {"type": "boolean"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(item: dict) -> dict:
    return {"type": "array", "items": item}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


ORDER = shape(
    {**dict.fromkeys(("id", "symbol", "created_at"), TEXT), "side": one("buy", "sell"), "type": one(*dict.fromkeys(STOCK_TYPES + CRYPTO_TYPES)), "state": one(*dict.fromkeys(STOCK_STATES + CRYPTO_STATES)),
     "fills": rows(shape(dict.fromkeys(("at", "quantity", "price", "fees"), TEXT), {}))},
    {**dict.fromkeys(("quantity", "dollar_amount", "limit_price", "stop_price", "placed_agent", "ref_id", "updated_at", "reject_reason"), TEXT),
     "time_in_force": one("gfd", "gtc", "gfw", "gfm"), "market_hours": one("regular_hours", "extended_hours", "all_day_hours"),
     "lots": rows(shape(dict.fromkeys(("lot", "start", "quantity"), TEXT), {}))},
)
DATA = shape(
    {
        "accounts": rows(shape(
            {**dict.fromkeys(("account_number", "rhs_account_number", "cash"), TEXT), "type": one("cash", "margin", "limited_margin"), "brokerage_account_type": one("individual", *RETIREMENT),
             "is_default": FLAG, "agentic_allowed": FLAG, "orders": rows(ORDER)},
            {"nickname": TEXT, "crypto_account_number": TEXT, "opening_lots": rows(shape(dict.fromkeys(("id", "symbol", "quantity", "cost_per_share", "open_date"), TEXT), {}))},
        )),
        "instruments": rows(shape(
            dict.fromkeys(("symbol", "name", "last", "bid", "ask", "previous_close"), TEXT),
            {"simple_name": TEXT, **dict.fromkeys(("tradeable", "fractional", "all_day"), FLAG),
             "bars": rows(shape({**dict.fromkeys(("date", "open", "high", "low", "close"), TEXT), "volume": {"type": "integer"}}, {}))},
        )),
    },
    {
        "currency_pairs": rows(shape(dict.fromkeys(("symbol", "name", "bid", "ask", "open_price", "min_order_size", "max_order_size", "min_order_quantity_increment", "min_order_price_increment"), TEXT), {})),
        "watchlists": rows(shape({"id": TEXT, "name": TEXT, "symbols": rows(TEXT)}, {"icon_emoji": TEXT, "description": TEXT, "owner": one("custom", "robinhood")})),
        "fills": FLAG,
    },
)


# ----------------------------------------------------------------------------------------------------
# Numbers, ids and days.


def number(text: str, name: str, zero: bool = False) -> Decimal:
    """A decimal text, above zero unless ``zero`` may be."""
    if not re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,12})?", text) or not zero and not Decimal(text):
        raise ValueError(f"{name} must be a {'' if zero else 'positive '}decimal number, not {text!r}")
    return Decimal(text)


def asked(text: str, name: str) -> Decimal:
    """A decimal number the agent gave."""
    try:
        return number(text.strip(), name)
    except ValueError as error:
        raise ToolError(str(error)) from error


def six(value: Decimal) -> str:
    return f"{value.quantize(SHARE, ROUND_HALF_UP):f}"


def plain(value: Decimal) -> str:
    """Without the zeros at its end."""
    return f"{value.normalize():f}" if value else "0"


def cents(value: Decimal) -> str:
    return f"{value.quantize(CENT, ROUND_HALF_UP) + 0:f}"


def uid(kind: str, key: str) -> str:
    """The UUID the tools show for a thing the data names ``key``."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"robinhood/{kind}/{key}"))


def clock(text: str) -> datetime:
    """A time of the data, New York's."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}", text):
        raise ValueError(f"{text!r} is not a time as 2026-02-02T10:14:09")
    return datetime.fromisoformat(text).replace(tzinfo=NEW_YORK)


def calendar_day(text: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError(f"{text!r} is not a date as 2026-02-02")
    return date.fromisoformat(text)


def zulu(at: datetime) -> str:
    return f"{at.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}"


def midnight(day: date, zone: ZoneInfo = NEW_YORK) -> datetime:
    return datetime(day.year, day.month, day.day, tzinfo=zone)


def since(text: str, name: str) -> datetime | None:
    """A lower bound the agent gave: a date, or a time, UTC when it names no offset."""
    if not text:
        return None
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,9})?)?(Z|[+-][0-9]{2}:[0-9]{2})?)?", text):
            raise ValueError
        at = datetime.fromisoformat(text)
        return (at if at.tzinfo else at.replace(tzinfo=UTC)).astimezone(UTC)
    except (ValueError, OverflowError) as error:
        raise ToolError(f"{name} must be ISO 8601 (e.g. '2026-01-01T00:00:00Z'), not {text!r}") from error


def zone_of(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name or "America/New_York")
    except (KeyError, ValueError, OSError) as error:
        raise ToolError(f"invalid timezone {name!r}") from error


def months_before(day: date, months: int) -> date:
    """The same day ``months`` months earlier, or that month's last day."""
    count = day.year * 12 + day.month - 1 - months
    first = date(count // 12, count % 12 + 1, 1)
    return min(first + DAY * (day.day - 1), (first + DAY * 31).replace(day=1) - DAY)


@functools.lru_cache
def holidays(year: int) -> set[date]:
    """The weekdays the New York Stock Exchange is closed (nyse.com/markets/hours-calendars): not the federal ones."""

    def nth(month: int, weekday: int, count: int) -> date:
        first = date(year, month, 1)
        return first + DAY * ((weekday - first.weekday()) % 7 + 7 * (count - 1))

    # Good Friday, two days before Easter (the Gregorian computus of Meeus, Jones and Butcher).
    a, (b, c) = year % 19, divmod(year, 100)
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    month, day = divmod(h + k - 7 * ((a + 11 * h + 22 * k) // 451) + 114, 31)
    memorial = date(year, 5, 31) - DAY * date(year, 5, 31).weekday()
    closed = {nth(1, 0, 3), nth(2, 0, 3), date(year, month, day + 1) - 2 * DAY, memorial, nth(9, 0, 1), nth(11, 3, 4)}
    for fixed in (date(year, 1, 1), date(year, 6, 19), date(year, 7, 4), date(year, 12, 25)):
        # A New Year's Day on a Saturday is not kept on the Friday before.
        if fixed.weekday() != 5 or fixed.month != 1:
            closed.add(fixed + DAY * {5: -1, 6: 1}.get(fixed.weekday(), 0))
    return closed


def trades_on(day: date) -> bool:
    return day.weekday() < 5 and day not in holidays(day.year)


def session(day: date, step: int) -> date:
    """The trading day after ``day``, or with ``step`` -1 the one before."""
    day += DAY * step
    while not trades_on(day):
        day += DAY * step
    return day


def close(day: date, hours: str = "regular_hours") -> datetime:
    """When a trading day's sessions an order names end: 16:00, or 13:00 the days the exchange closes early, and four
    hours later beside the regular one."""
    thanksgiving_friday = day.month == 11 and day.weekday() == 4 and 23 <= day.day <= 29
    early = thanksgiving_friday or (day.month, day.day) in ((7, 3), (12, 24))
    return midnight(day).replace(hour=(13 if early else 16) + (0 if hours == "regular_hours" else 4))


def in_session(at: datetime, hours: str) -> bool:
    """Whether the stock market trades at ``at`` in the sessions an order names."""
    if hours == "all_day_hours" and at.hour >= 20:  # The next day's session has begun.
        return trades_on(at.date() + DAY)
    opens = {"regular_hours": "09:30", "extended_hours": "07:00", "all_day_hours": "00:00"}[hours]
    return trades_on(at.date()) and opens <= f"{at:%H:%M}" and at <= close(at.date(), hours)


def sale_fees(day: date, quantity: Decimal, price: Decimal) -> Decimal:
    """The SEC's fee and FINRA's on a sale of stock, by the rates since April 4, 2026."""
    worth = quantity * price
    sec = (worth * Decimal("0.0000206")).quantize(CENT, ROUND_UP) if worth > 500 else Decimal(0)
    paused = date(2026, 10, 1) <= day <= date(2026, 12, 31)
    return sec + (Decimal(0) if paused else min((quantity * Decimal("0.000195")).quantize(CENT, ROUND_HALF_UP), Decimal("9.79")))


# ----------------------------------------------------------------------------------------------------
# Lots.


@dataclass(eq=False)
class Shares:
    """Some shares of one purchase: ``quantity`` of them, from its share ``start`` on."""

    lot: str
    start: Decimal
    quantity: Decimal
    # What one cost, and its tax cost, which a wash sale raises.
    cost: Decimal
    basis: Decimal
    at: datetime
    # Its place among the account's trades of the symbol, and the order that bought it.
    turn: int
    order: str | None
    sold: bool = False
    # Whether they replaced shares sold at a loss.
    replaced: bool = False


@dataclass
class Sale:
    at: datetime
    symbol: str
    quantity: Decimal
    price: Decimal
    cost: Decimal

    @property
    def gain(self) -> Decimal:
        return self.quantity * self.price - self.cost


def total(parts: list[Shares]) -> Decimal:
    return sum((part.quantity for part in parts), Decimal(0))


def spent(parts: list[Shares]) -> Decimal:
    """What the shares cost, wash sales aside."""
    return sum((part.quantity * part.cost for part in parts), Decimal(0))


def cut(shares: list[Shares], part: Shares, quantity: Decimal) -> None:
    """Leave ``part`` its first ``quantity`` shares, the rest right after it."""
    if quantity < part.quantity:
        shares.insert(shares.index(part) + 1, replace(part, start=part.start + quantity, quantity=part.quantity - quantity))
        part.quantity = quantity


def take(shares: list[Shares], turn: int | None, quantity: Decimal, lots: list[dict] | None) -> list[Shares]:
    """Sell ``quantity`` of the shares bought before ``turn`` (None: of all): those ``lots`` names, or else the oldest."""
    sold, left = [], quantity
    named = [(lot["lot"], Decimal(lot["start"]), Decimal(lot["start"]) + Decimal(lot["quantity"])) for lot in lots] if lots else [(None, Decimal(0), Decimal("Infinity"))]
    for lot, start, end in named:
        # What cut() puts after a part comes next.
        for part in shares:
            if not left:
                break
            if part.sold or turn is not None and part.turn >= turn or lot is not None and (part.lot != lot or part.start + part.quantity <= start or part.start >= end):
                continue
            if lot is not None and part.start < start:
                cut(shares, part, start - part.start)
                continue
            cut(shares, part, min(left, end - part.start))
            part.sold = True
            left -= part.quantity
            sold.append(part)
    if left:
        raise ValueError("a sale of more shares than were held, or than the lots it names")
    return sold


class Holding:
    """What an account's trades of one symbol come to."""

    def __init__(self, account: dict, symbol: str) -> None:
        self.shares: list[Shares] = []
        self.sales: list[Sale] = []
        retirement = account["brokerage_account_type"] in RETIREMENT
        # What happened, in order: a lot that opens on a day is there before the day's trades.
        events = [(midnight(calendar_day(lot["open_date"])), lot, 0, None) for lot in account.get("opening_lots", []) if lot["symbol"] == symbol]
        events += [(clock(fill["at"]), order, index, fill) for order in account["orders"] if order["symbol"] == symbol for index, fill in enumerate(order["fills"])]
        events.sort(key=lambda event: event[0])
        # All that came in first: a wash sale's replacement may be bought after it.
        for turn, (at, source, index, fill) in enumerate(events):
            if fill is None:
                cost = Decimal(source["cost_per_share"])
                self.shares.append(Shares(source["id"], Decimal(0), Decimal(source["quantity"]), cost, cost, at, turn, None))
            elif source["side"] == "buy":
                price = Decimal(fill["price"])
                self.shares.append(Shares(f"{source['id']}/{index}", Decimal(0), Decimal(fill["quantity"]), price, price, at, turn, source["id"]))
        # A retirement account's average: of its purchases alone, which no sale changes.
        paid = None
        for turn, (at, source, _, fill) in enumerate(events):
            if fill is None:
                continue
            quantity, price = Decimal(fill["quantity"]), Decimal(fill["price"])
            if source["side"] == "buy":
                bought = total([part for part in self.shares if not part.sold and part.order and part.turn < turn])
                paid = ((paid or 0) * bought + quantity * price) / (bought + quantity)
                continue
            sold = take(self.shares, turn, quantity, source.get("lots"))
            self.sales.append(Sale(at, symbol, quantity, price, spent(sold)))
            if not retirement and "-" not in symbol:
                self.wash(sold, at.date(), price)
        held = [part for part in self.shares if not part.sold]
        self.quantity = total(held)
        # None when only a transfer's shares, whose price it leaves out, are held.
        self.average = None if not held else paid if retirement else spent(held) / self.quantity

    def wash(self, sold: list[Shares], day: date, price: Decimal) -> None:
        """Add the loss on ``sold`` to the tax cost of the shares that replace them."""
        for part in sold:
            loss, left = part.basis - price, part.quantity
            if loss <= 0:
                continue
            for other in self.shares:
                if not left:
                    break
                if other.sold or other.replaced or abs((other.at.date() - day).days) > WASH_DAYS:
                    continue
                cut(self.shares, other, left)
                other.basis += loss
                other.replaced = True
                left -= other.quantity


@dataclass
class Lot:
    """An open lot as the tools show it: a purchase's unsold shares of one tax cost, ``free`` those no sell order holds."""

    id: str
    parts: list[Shares]
    free: list[Shares]


# ----------------------------------------------------------------------------------------------------


def error(status: int, detail: str) -> ToolError:
    return ToolError(f"API error {status}: {json.dumps({'detail': detail}, ensure_ascii=False)}")


def missing(symbols: list[str]) -> ToolError:
    return error(404, f"No stock or ETF has the symbol {', '.join(symbols)}.")


def alert(kind: str, **details: str) -> dict:
    """What a review's order_checks holds, in the form its schema tells."""
    return {"alert_type": kind, f"{kind.lower()}_alert_details": details}


def expect(name: str, value: str, known: tuple[str, ...]) -> None:
    if value not in known:
        raise ToolError(f"{name} {value!r} is not one of {', '.join(known)}")


def page(found: list, cursor: str, size: int) -> tuple[list, dict]:
    """The page of ``found`` that ``cursor`` starts, and the next one's cursor, if there is one."""
    if cursor and not (re.fullmatch(r"[0-9]{1,9}", cursor) and 0 < int(cursor) < len(found)):
        raise ToolError(f"invalid cursor {cursor!r}")
    start = int(cursor or 0)
    return found[start : start + size], {"next": str(start + size)} if start + size < len(found) else {}


def filled(order: dict) -> Decimal:
    return sum((Decimal(fill["quantity"]) for fill in order["fills"]), Decimal(0))


def lasts(order: dict) -> str:
    """An order's time_in_force, given or not."""
    return order.get("time_in_force") or ("gfd" if not is_crypto(order) or "stop" in order["type"] else "gtc")


def expires(order: dict) -> datetime:
    """When an order can no longer fill: a stock's good for the day at the end of its sessions, of the day it is made or
    else the next trading day."""
    made, force, hours = clock(order["created_at"]), lasts(order), order.get("market_hours", "regular_hours")
    if is_crypto(order) or force == "gtc":
        return made + DAY * CRYPTO_DAYS[force]
    day = made.date()
    return close(day if trades_on(day) and made < close(day, hours) else session(day, 1), hours)


def worth(order: dict) -> Decimal:
    """What its fills cost, or brought, before fees."""
    return sum((Decimal(fill["quantity"]) * Decimal(fill["price"]) for fill in order["fills"]), Decimal(0))


def average_price(order: dict) -> Decimal:
    return worth(order) / filled(order)


def is_crypto(thing: dict) -> bool:
    return "-" in thing["symbol"]


def tool(function: Callable) -> Callable:
    """A tool's answer: its data, beside the guide that its output schema holds."""

    @functools.wraps(function)
    def answer(self, **arguments) -> dict:
        [guide] = [known["outputSchema"]["properties"]["guide"]["description"] for known in self.connector["tools"] if known["name"] == function.__name__]
        return {"data": function(self, **arguments), "guide": guide}

    return answer


class Robinhood(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        if found := problem(DATA, self.state, "the data", {}):
            raise ValueError(found)
        self.now = midnight(self.today)
        self.instruments = {instrument["symbol"]: instrument for instrument in self.state["instruments"]}
        self.pairs = {pair["symbol"]: pair for pair in self.state.get("currency_pairs", [])}
        self.lists = {uid("watchlist", known["id"]): known for known in self.state.get("watchlists", [])}
        accounts = self.state["accounts"]
        numbers = [account[key] for account in accounts for key in ("account_number", "crypto_account_number") if key in account]
        orders = [order for account in accounts for order in account["orders"]]
        lots = [lot for account in accounts for lot in account.get("opening_lots", [])]
        for name, ids in {
            "account number": numbers, "rhs_account_number": [account["rhs_account_number"] for account in accounts], "symbol": [thing["symbol"] for thing in (*self.state["instruments"], *self.state.get("currency_pairs", []))],
            "order or lot id": [thing["id"] for thing in (*orders, *lots)], "watchlist id": [known["id"] for known in self.state.get("watchlists", [])], "watchlist name": [known["name"] for known in self.lists.values()],
            **{f"ref_id in {account['account_number']}": [order["ref_id"] for order in account["orders"] if "ref_id" in order] for account in accounts},
        }.items():
            if again := {key for key in ids if ids.count(key) > 1}:
                raise ValueError(f"the same {name} twice: {sorted(again)}")
        if len([account for account in accounts if account["is_default"]]) != 1 or len([account for account in accounts if account["agentic_allowed"]]) > 1:
            raise ValueError("one account is the default, and at most one is agentic_allowed")
        for symbol in self.instruments:
            if not re.fullmatch(r"[A-Z][A-Z.]{0,9}", symbol):
                raise ValueError(f"{symbol!r} is not a stock's symbol")
        for thing in (*self.instruments.values(), *self.pairs.values()):
            for key in {"last", "previous_close", "bid", "ask", "open_price", "min_order_size", "max_order_size", "min_order_quantity_increment", "min_order_price_increment"} & set(thing):
                number(thing[key], f"{thing['symbol']}'s {key}")
            bid, ask = Decimal(thing["bid"]), Decimal(thing["ask"])
            if bid > ask or "last" in thing and not Decimal(thing["last"]) * Decimal("0.9") <= bid <= ask <= Decimal(thing["last"]) * Decimal("1.1"):
                raise ValueError(f"{thing['symbol']}'s bid is above its ask, or one is more than 10% from its last price")
            self.check_bars(thing)
        for symbol in self.pairs:
            if not re.fullmatch(r"[A-Z0-9]{1,10}-USD", symbol):
                raise ValueError(f"{symbol!r} is not a crypto pair's symbol, as BTC-USD")
        for known in self.lists.values():
            if len(set(known["symbols"])) != len(known["symbols"]) or set(known["symbols"]) - set(self.instruments) - set(self.pairs):
                raise ValueError(f"the watchlist {known['name']!r} has a symbol twice, or one that is not in the data")
        self.holdings: dict[str, dict[str, Holding]] = {}
        for account in accounts:
            self.check_account(account)

    def check_bars(self, thing: dict) -> None:
        days = [calendar_day(bar["date"]) for bar in thing.get("bars", [])]
        if days != sorted(set(days)) or not all(trades_on(day) and day < self.today for day in days):
            raise ValueError(f"{thing['symbol']}'s bars must be of trading days before the run's, in order")
        for bar in thing.get("bars", []):
            low, first, last, high = (number(bar[key], f"a bar's {key}") for key in ("low", "open", "close", "high"))
            if not low <= min(first, last) <= max(first, last) <= high or bar["volume"] < 0:
                raise ValueError(f"{thing['symbol']}'s bar of {bar['date']} is not one: low, high or volume")
        if days and days[-1] == session(self.today, -1) and Decimal(thing["bars"][-1]["close"]) != Decimal(thing["last"]):
            raise ValueError(f"{thing['symbol']}'s last price is not its last bar's close")

    def check_account(self, account: dict) -> None:
        name = account["account_number"]
        number(account["cash"], f"{name}'s cash", zero=True)
        for lot in account.get("opening_lots", []):
            number(lot["quantity"], f"{lot['id']}'s quantity")
            number(lot["cost_per_share"], f"{lot['id']}'s cost_per_share", zero=True)
            if calendar_day(lot["open_date"]) > self.today:
                raise ValueError(f"the lot {lot['id']} opens after the run's date")
        for order in account["orders"]:
            self.check_order(order)
        things = [*account["orders"], *account.get("opening_lots", [])]
        symbols = dict.fromkeys(thing["symbol"] for thing in things)
        if unknown := set(symbols) - set(self.instruments) - set(self.pairs):
            raise ValueError(f"{name} has trades of {sorted(unknown)}, which are not in the data")
        if "crypto_account_number" not in account and any(map(is_crypto, things)):
            raise ValueError(f"{name} has crypto but no crypto_account_number")
        self.holdings[name] = {}
        for symbol in symbols:
            try:
                self.holdings[name][symbol] = Holding(account, symbol)
                self.lots(account, symbol)
            except ValueError as wrong:
                raise ValueError(f"{name}, {symbol}: {wrong}") from wrong
        if self.spendable(account) < 0:
            raise ValueError(f"{name} has less cash than its open buy orders hold and its last sales have yet to settle")

    def check_order(self, order: dict) -> None:
        name, crypto, type, state = f"the order {order['id']}", is_crypto(order), order["type"], order["state"]
        if type not in (CRYPTO_TYPES if crypto else STOCK_TYPES) or state not in (CRYPTO_STATES if crypto else STOCK_STATES):
            raise ValueError(f"{name} has the type {type} or the state {state}, which is not one of {'crypto' if crypto else 'stock'}'s")
        if ("quantity" in order) == ("dollar_amount" in order) or crypto and "dollar_amount" in order or ("limit_price" in order) != ("limit" in type) or ("stop_price" in order) != ("stop" in type):
            raise ValueError(f"{name} needs a quantity or, of stock, a dollar_amount, and the limit_price and stop_price of its type and no others")
        for key in {"quantity", "dollar_amount", "limit_price", "stop_price"} & set(order):
            number(order[key], f"{name}'s {key}")
        hours, force = order.get("market_hours", "regular_hours"), lasts(order)
        part_of_share = not crypto and ("dollar_amount" in order or Decimal(order["quantity"]) % 1 != 0)
        if crypto and hours != "regular_hours" or not crypto and (force not in ("gfd", "gtc") or type != "limit" and hours != "regular_hours" or part_of_share and (type, force, hours) != ("market", "gfd", "regular_hours")):
            raise ValueError(f"{name} is {type}, {force}, {hours}, which cannot go together, or not with a fraction of a share or dollars")
        made, changed = clock(order["created_at"]), clock(order.get("updated_at", order["created_at"]))
        ends = expires(order)
        for fill in order["fills"]:
            at, price = clock(fill["at"]), number(fill["price"], f"{name}'s filled price")
            number(fill["quantity"], f"{name}'s filled quantity")
            number(fill["fees"], f"{name}'s fees", zero=True)
            # What fills now is the agent's, in a market the data says is open.
            if not made <= at <= min(self.now, ends) or not crypto and not in_session(at, hours) and not (at == self.now and self.state.get("fills")):
                raise ValueError(f"{name} has a fill at {fill['at']}, before it was made, after now or its last day, or when the market is closed")
            if "limit_price" in order and (price > Decimal(order["limit_price"]) if order["side"] == "buy" else price < Decimal(order["limit_price"])):
                raise ValueError(f"{name} filled at {price}, worse than its limit of {order['limit_price']}")
        done = filled(order)
        if not made <= changed <= self.now:
            raise ValueError(f"{name} is made or changed after now")
        if not done and state in ("filled", *PARTLY) or done and state not in ("filled", *PARTLY, "canceled"):
            raise ValueError(f"{name} is {state}, which its fills do not say")
        if "quantity" in order:
            if done != Decimal(order["quantity"]) if state == "filled" else done >= Decimal(order["quantity"]):
                raise ValueError(f"{name} is {state}, but {done} of {order['quantity']} filled")
        # Dollars are whole millionths of a share at the last price, and fill within 10% of it.
        elif done and not worth(order) / Decimal("1.1") <= Decimal(order["dollar_amount"]) <= (done + SHARE) * average_price(order) / Decimal("0.9"):
            raise ValueError(f"{name} is of {order['dollar_amount']} dollars, which is not what filled")
        for lot in order.get("lots", []):
            number(lot["start"], f"{name}'s lot's start", zero=True)
        if "lots" in order and (order["side"] != "sell" or sum(number(lot["quantity"], f"{name}'s lot's quantity") for lot in order["lots"]) != Decimal(order.get("quantity", "0"))):
            raise ValueError(f"{name} names lots that are not what it sells")
        if state in OPEN and self.now > ends:
            raise ValueError(f"{name} is still {state}, but it would have expired")

    def lots(self, account: dict, symbol: str) -> list[Lot]:
        """The open lots of ``symbol``, newest first."""
        holding = self.holdings[account["account_number"]].get(symbol)
        if holding is None:
            return []
        free = [replace(part) for part in holding.shares]
        for order in account["orders"]:
            if order["symbol"] == symbol and order["side"] == "sell" and order["state"] in OPEN:
                take(free, None, self.remaining(order), order.get("lots"))
        groups: dict[tuple, list[Shares]] = {}
        for part in holding.shares:
            if not part.sold:
                groups.setdefault((part.lot, part.basis), []).append(part)
        found, seen = [], {}
        for (lot, basis), parts in groups.items():
            seen[lot] = seen.get(lot, 0) + 1
            left = [part for part in free if not part.sold and (part.lot, part.basis) == (lot, basis)]
            found.append(Lot(uid("lot", lot if seen[lot] == 1 else f"{lot}/{seen[lot]}"), parts, left))
        return sorted(found, key=lambda lot: lot.parts[0].at, reverse=True)

    def quantity(self, account: dict, symbol: str) -> Decimal:
        holding = self.holdings[account["account_number"]].get(symbol)
        return holding.quantity if holding else Decimal(0)

    def available(self, account: dict, symbol: str) -> Decimal:
        """What can be sold: what is held, less what open sell orders hold."""
        return sum((total(lot.free) for lot in self.lots(account, symbol)), Decimal(0))

    def quoted(self, symbol: str) -> dict:
        return self.instruments.get(symbol) or self.pairs[symbol]

    def remaining(self, order: dict) -> Decimal:
        """What an open order may still trade; dollars are shares at the last price."""
        if "quantity" in order:
            return Decimal(order["quantity"]) - filled(order)
        return (Decimal(order["dollar_amount"]) / Decimal(self.instruments[order["symbol"]]["last"])).quantize(SHARE, ROUND_DOWN)

    def held_cash(self, order: dict) -> Decimal:
        """The buying power an open buy order holds: a limit's price, 5% more than a market order's, and 10% more than a
        stop's, or 5% when it is good for the day and made while the market is open."""
        if "limit_price" in order:
            return self.remaining(order) * Decimal(order["limit_price"])
        if "stop_price" in order:
            return self.remaining(order) * Decimal(order["stop_price"]) * Decimal("1.05" if lasts(order) == "gfd" and self.state.get("fills") else "1.1")
        return (Decimal(order["dollar_amount"]) if "dollar_amount" in order else self.remaining(order) * Decimal(self.quoted(order["symbol"])["ask"])) * Decimal("1.05")

    def unsettled(self, account: dict) -> Decimal:
        """The proceeds of a cash account's sales that settle after today."""
        if account["type"] != "cash":
            return Decimal(0)
        fills = [fill for order in account["orders"] if order["side"] == "sell" and not is_crypto(order) for fill in order["fills"] if session(clock(fill["at"]).date(), 1) > self.today]
        return sum((Decimal(fill["quantity"]) * Decimal(fill["price"]) - Decimal(fill["fees"]) for fill in fills), Decimal(0))

    def spendable(self, account: dict) -> Decimal:
        held = sum((self.held_cash(order) for order in account["orders"] if order["side"] == "buy" and order["state"] in OPEN), Decimal(0))
        return Decimal(account["cash"]) - held - self.unsettled(account)

    # ------------------------------------------------------------------------------------------------
    # What the arguments name.

    def account(self, given: str, *keys: str) -> dict:
        """The account whose number, one of ``keys``, is given."""
        for account in self.state["accounts"]:
            if given in [account[key] for key in keys]:
                return account
        raise error(404, "There is no such account.")

    def trading(self, given: str, key: str) -> dict:
        """The account an order is for: the one given, or the one the agent trades in."""
        account = self.account(given, key) if given else next((account for account in self.state["accounts"] if account["agentic_allowed"]), None)
        if account is None or not account["agentic_allowed"]:
            raise error(403, "The agent may only read this account.")
        return account

    def crypto_account(self, account: dict) -> dict:
        if "crypto_account_number" not in account:
            raise ToolError(f"The account ending in {account['rhs_account_number'][-4:]} has no crypto account. The person can open one, starting at {SIGN_UP}, and then ask again.")
        return account

    def instrument(self, given: str) -> dict:
        symbol = given.strip().upper()
        if symbol not in self.instruments:
            raise missing([symbol])
        return self.instruments[symbol]

    def pair(self, given: str) -> dict:
        """The crypto pair of BTC, BTC-USD or BTCUSD."""
        symbol = given.strip().upper()
        for pair in self.pairs.values():
            if symbol in (pair["symbol"], pair["symbol"].replace("-", ""), pair["symbol"].removesuffix("-USD")):
                return pair
        raise error(404, f"No crypto pair found for {symbol}.")

    def symbols(self, given: list[str] | None, most: int) -> list[str]:
        """Stock symbols as the data writes them, each once, at most ``most``."""
        found = list(dict.fromkeys(symbol.strip().upper() for symbol in given or []))
        if not 0 < len(found) <= most:
            raise ToolError(f"symbols must have 1 to {most} symbols")
        return found

    # ------------------------------------------------------------------------------------------------
    # Accounts, positions and profits.

    @tool
    def get_accounts(self):
        return {"accounts": [
            {
                "account_number": account["account_number"], "rhs_account_number": account["rhs_account_number"],
                **({"rhc_account_number": account["crypto_account_number"]} if "crypto_account_number" in account else {}),
                "type": account["type"], "unsettled_funds": f"{self.unsettled(account):.4f}", "brokerage_account_type": account["brokerage_account_type"],
                **({"nickname": account["nickname"]} if "nickname" in account else {}),
                "is_default": account["is_default"], "agentic_allowed": account["agentic_allowed"], "option_level": "",
                "state": "active", "deactivated": False, "permanently_deactivated": False,
            }
            for account in self.state["accounts"]
        ]}

    @tool
    def get_portfolio(self, account_number):
        account = self.account(account_number, "account_number")
        worth = {False: Decimal(0), True: Decimal(0)}
        for symbol, holding in self.holdings[account["account_number"]].items():
            worth[symbol in self.pairs] += holding.quantity * (self.mark(self.pairs[symbol]) if symbol in self.pairs else Decimal(self.instruments[symbol]["last"]))
        cash, spendable = Decimal(account["cash"]), f"{self.spendable(account):.4f}"
        return {
            "total_value": plain(cash + worth[False] + worth[True]), "equity_value": plain(worth[False]), "options_value": "0", "futures_value": "0", "event_contracts_value": "0",
            "crypto_value": plain(worth[True]), "cash": plain(cash), "pending_deposits": "0", "mutual_funds_value": "0", "fixed_income_value": "0", "currency": "USD",
            "buying_power": {"buying_power": spendable, "unleveraged_buying_power": spendable, "display_currency": "USD"}, "crypto_buying_power": {"buying_power": spendable},
        }

    @tool
    def get_equity_positions(self, account_number, nonzero=None, cursor=""):
        account = self.account(account_number, "account_number")
        found = []
        for symbol, holding in self.holdings[account["account_number"]].items():
            traded = holding.shares or holding.sales
            if symbol in self.pairs or not traded or bool(holding.quantity) == (nonzero is False):
                continue
            free = self.available(account, symbol)
            today = sum((part.quantity for part in holding.shares if not part.sold and part.at.date() == self.today), Decimal(0))
            found.append({
                "symbol": symbol, "quantity": six(holding.quantity), "intraday_quantity": six(today), **({} if holding.average is None else {"average_buy_price": six(holding.average)}),
                "shares_available_for_sells": six(free), "shares_held_for_sells": six(holding.quantity - free),
                **dict.fromkeys(("shares_held_for_stock_grants", "shares_held_for_options_events", "shares_held_for_asset_transfer", "shares_pending_from_options_events"), "0.000000"),
                "type": "long" if holding.quantity else "empty",
            })
        rows, after = page(found, cursor, 100)
        return {"positions": rows, **after}

    @tool
    def get_equity_tax_lots(self, account_number, symbol, cursor=""):
        account, symbol = self.account(account_number, "account_number"), self.instrument(symbol)["symbol"]
        found, taxable = [], account["brokerage_account_type"] not in RETIREMENT
        for lot in self.lots(account, symbol):
            first, quantity = lot.parts[0], total(lot.parts)
            opened = first.at.date()
            found.append({
                "open_lot_id": lot.id, "open_tran_type": "buy" if first.order else "transfer", **({"order_id": uid("order", first.order)} if first.order else {}),
                "quantity": six(quantity), "quantity_available": six(total(lot.free)), "is_selectable": taxable and opened < self.today,
                **({"cost_per_share": six(first.basis)} if opened < self.today else {}), "tax_cost_basis": six(quantity * first.basis),
                "open_date": opened.isoformat(), "term": "lt" if opened < months_before(self.today, 12) else "st",
            })
        rows, after = page(found, cursor, 100)
        return {"symbol": symbol, "tax_lots": rows, **after}

    def sales(self, account: dict, asset_classes: list[str] | None, known: tuple[str, ...]) -> list[Sale]:
        """The account's sales of the asset classes asked for, oldest first. Their gains are plain, the price less what the
        shares cost: Robinhood does not document whether its own leave out a loss a wash sale disallows."""
        for kind in asset_classes or []:
            expect("asset class", kind, known)
        kinds = asset_classes or known
        found = [sale for symbol, holding in self.holdings[account["account_number"]].items() if ("crypto" if symbol in self.pairs else "equity") in kinds for sale in holding.sales]
        return sorted(found, key=lambda sale: sale.at)

    def first_day(self, account: dict, span: str, today: date) -> date:
        """The first day of a span that ends today."""
        expect("span", span, SPANS)
        made = [clock(fill["at"]).date() for order in account["orders"] for fill in order["fills"]]
        return {
            "day": today, "week": today - 6 * DAY, "month": months_before(today, 1) + DAY, "3month": months_before(today, 3) + DAY, "ytd": today.replace(month=1, day=1),
            "year": months_before(today, 12) + DAY, "all": min([date(2024, 1, 1), *made]),
        }[span]

    @tool
    def get_pnl_trade_history(self, account_number, span="", symbol="", asset_classes=None, cursor=""):
        account, span = self.account(account_number, "rhs_account_number", "account_number"), span or "week"
        first = midnight(self.first_day(account, span, self.today))
        found = [
            {"timestamp": zulu(sale.at), "symbol": sale.symbol, "side": "sell", "quantity": plain(sale.quantity), "price": plain(sale.price), "realized_gain": cents(sale.gain)}
            for sale in reversed(self.sales(account, asset_classes, ("equity", "option", "crypto", "prediction_market")))
            if sale.at >= first and symbol.strip().upper() in ("", sale.symbol)
        ]
        trades, after = page(found, cursor, 100)
        return {"account_number": account_number, "span": span, "trades": trades, "next_cursor": after.get("next", "")}

    @tool
    def get_realized_pnl(self, account_number, span="", start_date="", end_date="", asset_classes=None, display_currency="", timezone=""):
        account, zone = self.account(account_number, "rhs_account_number", "account_number"), zone_of(timezone)
        expect("display_currency", display_currency or "USD", ("USD",))
        today = self.now.astimezone(zone).date()
        if start_date or end_date:
            if span or not (start_date and end_date):
                raise ToolError("give either span, or both start_date and end_date")
            try:
                first, last = calendar_day(start_date), calendar_day(end_date)
            except ValueError as wrong:
                raise ToolError(f"start_date and end_date must be YYYY-MM-DD: {wrong}") from wrong
            if first > last:
                raise ToolError(f"end_date {end_date} comes before start_date {start_date}")
            if first > today or first.year < 1970:
                raise ToolError(f"start_date {start_date} is after today or before 1970")
            last, window = min(last, today), f"{start_date}..{end_date}"
        else:
            window = span or "3month"
            first, last = self.first_day(account, window, today), today
        # Counted back from the last day, so the first bucket may be a short one.
        days, edges = (last - first).days + 1, [last + DAY]
        while edges[0] > first:
            back = len(edges)
            edges.insert(0, max(first, last + DAY - DAY * back if days <= 92 else last + DAY - DAY * 7 * back if days <= 366 else months_before(last + DAY, back)))
        sales = [sale for sale in self.sales(account, asset_classes, ("equity", "option", "crypto")) if midnight(first, zone) <= sale.at < midnight(last + DAY, zone)]

        def summed(found: list[Sale], none: str | None) -> tuple[str | None, str | None]:
            """The gain on some sales, and its share of what they cost."""
            gain, cost = sum((sale.gain for sale in found), Decimal(0)), sum((sale.cost for sale in found), Decimal(0))
            return (cents(gain), plain((gain / cost).quantize(Decimal("1e-16"))) if cost else none) if found else (none, none)

        points = []
        for begins, ends in zip(edges, edges[1:]):
            opens, closes = midnight(begins, zone), midnight(ends, zone)
            found = [sale for sale in sales if opens <= sale.at < closes]
            gain, rate = summed(found, None)
            points.append({"start_time": zulu(opens), "end_time": zulu(max(opens, min(self.now, closes - timedelta(seconds=1)))), "realized_gain": gain, "rate_of_realized_gain": rate, "number_of_trades": len(found)})
        gain, rate = summed(sales, "0")
        return {"account_number": account_number, "window": window, "display_currency": "USD", "data_points": points, "total_returns": gain, "total_rate_of_return": rate}

    # ------------------------------------------------------------------------------------------------
    # Stocks.

    def quote(self, instrument: dict) -> dict:
        """The quote after the last session's close."""
        last = session(self.today, -1)
        closed = zulu(close(last))
        return {
            "symbol": instrument["symbol"], "last_trade_price": six(Decimal(instrument["last"])), "venue_last_trade_time": closed, "last_non_reg_trade_price": None,
            "venue_last_non_reg_trade_time": None, **dict.fromkeys(("adjusted_previous_close", "previous_close"), six(Decimal(instrument["previous_close"]))),
            "previous_close_date": session(last, -1).isoformat(), "bid_price": six(Decimal(instrument["bid"])), "venue_bid_time": closed, "ask_price": six(Decimal(instrument["ask"])),
            "venue_ask_time": closed, "has_traded": True, "state": "active",
        }

    @tool
    def get_equity_quotes(self, symbols):
        wanted = self.symbols(symbols, 1000)
        known, unknown = [symbol for symbol in wanted if symbol in self.instruments], [symbol for symbol in wanted if symbol not in self.instruments]
        if not known:
            raise missing(unknown)
        day, closes = session(self.today, -1).isoformat(), len(wanted) <= 20
        found = []
        for symbol in known:
            close = {"symbol": symbol, "date": day, "price": plain(Decimal(self.instruments[symbol]["last"])), "interpolated": False, "source": "sip-close"}
            found.append({"symbol": symbol, "quote": self.quote(self.instruments[symbol]), **({"close": close} if closes else {})})
        return {"results": found, **({} if closes else {"closes_error": "closes are only returned for up to 20 symbols"}), **({"not_found": unknown} if unknown else {})}

    @tool
    def get_equity_tradability(self, account_number, symbols):
        self.account(account_number, "account_number")
        wanted = self.symbols(symbols, 20)
        kinds = dict.fromkeys(account["brokerage_account_type"] for account in self.state["accounts"])
        found = []
        for instrument in (self.instruments[symbol] for symbol in wanted if symbol in self.instruments):
            can = {key: "tradable" if instrument.get("tradeable", True) and instrument.get(key, True) else "untradable" for key in ("tradeable", "fractional", "all_day")}
            found.append({
                "symbol": instrument["symbol"], "name": instrument["name"], **({"simple_name": instrument["simple_name"]} if "simple_name" in instrument else {}), "state": "active", "country": "US",
                "tradeable": instrument.get("tradeable", True), "fractional_tradability": can["fractional"], "extended_hours_fractional_tradability": False, "all_day_tradability": can["all_day"],
                "account_type_tradabilities": [{"account_type": kind, "account_type_tradability": can["tradeable"]} for kind in kinds],
            })
        unknown = [symbol for symbol in wanted if symbol not in self.instruments]
        return {"results": found, **({"not_found": unknown} if unknown else {})}

    @tool
    def get_equity_historicals(self, symbols, start_time, end_time="", interval="", bounds="", adjustment_type=""):
        wanted = self.symbols(symbols, 75 if interval else 20)
        expect("interval", interval or "day", INTERVALS)
        expect("bounds", bounds or "regular", ("regular", "extended", "trading", "24_5", "24_7", "hyper_trading"))
        expect("adjustment_type", adjustment_type or "split", ("none", "split", "all"))
        starts, ends = since(start_time, "start_time"), since(end_time, "end_time")
        if starts is None:
            raise ToolError("start_time is missing")
        if adjustment_type == "all" and (not interval or INTERVALS.index(interval) < INTERVALS.index("day")):
            raise ToolError("adjustment_type all needs an interval of a day or longer")
        # A date alone covers its whole day.
        ends = min(self.now, self.now if ends is None else ends + DAY if len(end_time) == 10 and ends.year < 9999 else ends).astimezone(UTC)
        if starts > self.now:
            raise ToolError("start_time must not be in the future")
        if starts >= ends:
            raise ToolError("start_time must be before end_time")
        interval = interval or "day"
        first_of = {"day": lambda day: day, "week": lambda day: day - DAY * day.weekday(), "month": lambda day: day.replace(day=1), "year": lambda day: day.replace(month=1, day=1)}.get(interval)
        if first_of is None:
            raise error(400, f"No {interval} bars are available.")
        # Only whole bars: up to the start of the one the end falls in.
        last, found = first_of(ends.date()), []
        for symbol in (symbol for symbol in wanted if symbol in self.instruments):
            groups: dict[date, list[dict]] = {}
            for bar in self.instruments[symbol].get("bars", []):
                begins = first_of(calendar_day(bar["date"]))
                if first_of(starts.date()) <= begins < last:
                    groups.setdefault(begins, []).append(bar)
            found.append({"symbol": symbol, "interval": interval, "bounds": bounds or "regular", "bars": [
                {
                    "begins_at": f"{begins}T00:00:00Z", "open_price": six(Decimal(bars[0]["open"])), "close_price": six(Decimal(bars[-1]["close"])),
                    "high_price": six(max(Decimal(bar["high"]) for bar in bars)), "low_price": six(min(Decimal(bar["low"]) for bar in bars)), "volume": sum(bar["volume"] for bar in bars), "session": "reg",
                }
                for begins, bars in groups.items()
            ]})
        unknown = [symbol for symbol in wanted if symbol not in self.instruments]
        return {"results": found, **({"not_found": unknown} if unknown else {})}

    @tool
    def search(self, query, asset_type="", limit=10):
        words = query.lower().split()
        if not words:
            raise ToolError("There is nothing to search for: query is empty.")
        expect("asset_type", asset_type or "instrument", ("instrument", "currency_pair", "market_index"))
        crypto, ranked = asset_type == "currency_pair", []
        for thing in (self.pairs if crypto else self.instruments).values() if asset_type != "market_index" else ():
            symbol, names = thing["symbol"].lower(), re.findall(r"\w+", thing["name"].lower())
            asked_for = " ".join(words)
            if asked_for in (symbol, symbol.removesuffix("-usd"), symbol.replace("-", "")):
                ranked.append((0, symbol, thing))
            elif symbol.startswith(asked_for):
                ranked.append((1, symbol, thing))
            elif all(any(name.startswith(word) for name in names) for word in words):
                ranked.append((2, symbol, thing))
        found = [thing for *_, thing in sorted(ranked, key=lambda rank: rank[:2])][: min(limit, 20) if limit > 0 else 10]
        if asset_type == "market_index":
            return {"market_indexes": []}
        if crypto:
            return {"currency_pairs": [{"id": uid("pair", pair["symbol"]), "symbol": pair["symbol"], "name": pair["name"]} for pair in found]}
        return {"results": [
            {"instrument_id": uid("instrument", thing["symbol"]), "symbol": thing["symbol"], "name": thing["name"], **({"simple_name": thing["simple_name"]} if "simple_name" in thing else {})}
            for thing in found
        ]}

    # ------------------------------------------------------------------------------------------------
    # Orders of stock.

    def shown(self, order: dict) -> dict:
        """An order of stock as the tools return it."""
        done, agent, stopped = filled(order), order.get("placed_agent", "user"), "stop" in order["type"]
        changed = order["fills"][-1]["at"] if order["fills"] and "updated_at" not in order else order.get("updated_at") or (None if order["state"] in OPEN else order["created_at"])
        return {
            "id": uid("order", order["id"]), **({"ref_id": order["ref_id"]} if "ref_id" in order else {}), "instrument_id": uid("instrument", order["symbol"]), "symbol": order["symbol"],
            "side": order["side"], "type": "limit" if "limit" in order["type"] else "market", "state": order["state"],
            "quantity": six(Decimal(order["quantity"])) if "quantity" in order else six(done) if done else None, "cumulative_quantity": six(done),
            **{key: six(Decimal(order[name])) if name in order else None for key, name in (("price", "limit_price"), ("stop_price", "stop_price"))},
            "average_price": six(average_price(order)) if done else None, "fees": six(sum((Decimal(fill["fees"]) for fill in order["fills"]), Decimal(0))),
            "dollar_based_amount": {"amount": six(Decimal(order["dollar_amount"])), "currency_code": "USD"} if "dollar_amount" in order else None,
            "time_in_force": lasts(order), "market_hours": order.get("market_hours", "regular_hours"), "trigger": "stop" if stopped else "immediate",
            "placed_agent": agent, "agent_initiated": agent == "agentic", "created_at": zulu(clock(order["created_at"])), "last_transaction_at": changed and zulu(clock(changed)),
            "executions": [
                {"id": uid("execution", f"{order['id']}/{index}"), "price": six(Decimal(fill["price"])), "quantity": six(Decimal(fill["quantity"])), "timestamp": zulu(clock(fill["at"])), "fees": six(Decimal(fill["fees"]))}
                for index, fill in enumerate(order["fills"])
            ],
            **({"reject_reason": order["reject_reason"]} if "reject_reason" in order else {}),
        }

    def listed(self, account: dict, crypto: bool, order_id: str, states: list[str], state_group: str, side: str, symbol: str, created: str, updated: str) -> list[dict]:
        """The account's orders the filters leave, newest first."""
        for state in states:
            expect("state", state, CRYPTO_STATES if crypto else (*STOCK_STATES, *OTHER_STATES))
        expect("state_group", state_group or "open", ("open", "closed"))
        expect("side", side or "buy", ("buy", "sell") if crypto else ("buy", "sell", "sell_short"))
        after, changed = since(created, "created_at_gte"), since(updated, "updated_at_gte")
        found = []
        for order in account["orders"]:
            times = [clock(order["created_at"]), *([clock(order["updated_at"])] if "updated_at" in order else []), *(clock(fill["at"]) for fill in order["fills"])]
            if (
                is_crypto(order) == crypto and order_id in ("", uid("order", order["id"])) and (not states or order["state"] in states)
                and (not state_group or (order["state"] in OPEN) == (state_group == "open")) and side in ("", order["side"]) and symbol in ("", order["symbol"])
                and (after is None or times[0] >= after) and (changed is None or max(times) >= changed)
            ):
                found.append(order)
        # The later of two of the same second comes first.
        return sorted(reversed(found), key=lambda order: order["created_at"], reverse=True)

    @tool
    def get_equity_orders(self, account_number, order_id="", states=None, state_group="", side="", symbol="", created_at_gte="", updated_at_gte="", placed_agent="", agent_initiated=None, cursor="", limit=200):
        account = self.account(account_number, "account_number")
        if limit < 1:
            raise ToolError("limit must be from 1 to 200")
        symbol = self.instrument(symbol)["symbol"] if symbol else ""
        found = [
            order for order in map(self.shown, self.listed(account, False, order_id, states or [], state_group, side, symbol, created_at_gte, updated_at_gte))
            if placed_agent in ("", order["placed_agent"]) and agent_initiated in (None, order["agent_initiated"])
        ]
        orders, after = page(found, cursor, min(limit, 200))
        return {"orders": orders, **after}

    def draft(self, account: dict, symbol: str, side: str, type: str, quantity: str, dollar_amount: str, limit_price: str, stop_price: str, time_in_force: str, market_hours: str, tax_lots: list[dict] | None) -> dict:
        """The order the arguments ask for, in the data's form, once it is one that can be asked for."""
        instrument = self.instrument(symbol)
        side, type, force, hours = side.strip(), type.strip(), time_in_force or "gfd", market_hours or "regular_hours"
        expect("side", side, ("buy", "sell"))
        expect("type", type, STOCK_TYPES)
        expect("time_in_force", force, ("gfd", "gtc"))
        expect("market_hours", hours, ("regular_hours", "extended_hours", "all_day_hours"))
        if bool(quantity) == bool(dollar_amount):
            raise ToolError("provide exactly one of quantity or dollar_amount")
        amount = asked(quantity or dollar_amount, "quantity" if quantity else "dollar_amount")
        if amount != amount.quantize(SHARE if quantity else CENT, ROUND_DOWN):
            raise ToolError("quantity takes up to 6 decimal places" if quantity else "dollar_amount takes up to 2 decimal places")
        if dollar_amount or amount % 1:
            if hours != "regular_hours":
                raise ToolError("An order in dollars or for part of a share needs market_hours regular_hours.")
            if type != "market" or force != "gfd":
                raise ToolError("An order in dollars or for part of a share needs type market and time_in_force gfd.")
            if not instrument.get("fractional", True):
                raise error(400, f"{instrument['symbol']} cannot be traded in fractional shares.")
            if dollar_amount and amount < 1:
                raise error(400, "Dollar-based orders must be at least $1.")
        order = {"symbol": instrument["symbol"], "side": side, "type": type, "quantity" if quantity else "dollar_amount": plain(amount), "time_in_force": force, "market_hours": hours, "placed_agent": "agentic", "fills": []}
        for name, given, needed in (("limit_price", limit_price, "limit" in type), ("stop_price", stop_price, "stop" in type)):
            if bool(given) != needed:
                raise ToolError(f"{name} is {'required for' if needed else 'not used by'} type {type}")
            if needed:
                price = asked(given, name)
                # The SEC's Rule 612: whole cents from a dollar up.
                if price != price.quantize(CENT if price >= 1 else Decimal("0.0001"), ROUND_DOWN):
                    raise error(400, f"{name} must be in increments of {'$0.01' if price >= 1 else '$0.0001'}.")
                order[name] = plain(price)
        if hours == "extended_hours" and type != "limit":
            raise ToolError("extended_hours orders must be type limit")
        if not instrument.get("tradeable", True) or hours == "all_day_hours" and not instrument.get("all_day", True):
            raise error(400, f"{instrument['symbol']} is not tradable{' in the 24 Hour Market' if instrument.get('tradeable', True) else ''}.")
        if "stop" in type and (Decimal(order["stop_price"]) <= Decimal(instrument["last"]) if side == "buy" else Decimal(order["stop_price"]) >= Decimal(instrument["last"])):
            raise error(400, f"The stop price of a {side} order must be {'above' if side == 'buy' else 'below'} the current price.")
        if tax_lots:
            if account["brokerage_account_type"] in RETIREMENT:
                raise ToolError("tax_lots: lots can be chosen in taxable accounts only, not in a retirement account")
            if side != "sell" or len(tax_lots) > 30 or dollar_amount or "stop" in type or hours == "all_day_hours":
                raise ToolError("tax_lots: at most 30 lots, and only for a sell order by quantity, of type market or limit, outside all_day_hours")
            if len({lot["open_lot_id"] for lot in tax_lots}) != len(tax_lots) or sum(asked(lot["quantity"], "tax_lots quantity") for lot in tax_lots) != amount:
                raise ToolError("tax_lots: each lot once, their quantities summing to the order quantity")
        return order

    def obstacle(self, account: dict, order: dict, tax_lots: list[dict] | None) -> tuple[dict, ToolError] | None:
        """What stops the order: the alert its review gives, and the error placing it gives. Without one, the lots
        ``tax_lots`` names are put in it."""
        symbol, needs = order["symbol"], self.remaining(order)
        if order["market_hours"] == "all_day_hours" and order["type"] != "limit":
            reason = "Only limit orders run in the 24 Hour Market."
            return alert("EQUITY_LIMIT_ORDER_ONLY", reason=reason), ToolError(reason)
        if order["side"] == "buy":
            # An order that fills now needs its price, one that waits what it will hold.
            price, power = self.price(order), self.spendable(account)
            cost = self.held_cash(order) if price is None else (needs * price).quantize(CENT, ROUND_HALF_UP)
            if cost > power:
                return alert("EQUITY_NOT_ENOUGH_BUYING_POWER", buying_power=cents(power), order_cost=cents(cost)), error(400, f"The order needs ${cents(cost)}, and the buying power is ${cents(power)}.")
            return None
        held, free = self.quantity(account, symbol), self.available(account, symbol)
        if needs > free:
            return alert("EQUITY_NOT_ENOUGH_SHARES", shares_held=six(held), shares_to_sell=six(free)), error(400, f"The account can sell {plain(free)} shares of {symbol}, fewer than the order.")
        if "dollar_amount" in order and needs > held * Decimal("0.95"):
            reason = "A sale in dollars can be of at most 95% of the position; to sell more, give a quantity of shares."
            return alert("EQUITY_DOLLAR_SALE_TOO_LARGE", reason=reason), error(400, reason)
        if tax_lots:
            open_lots, order["lots"] = {lot.id: lot for lot in self.lots(account, symbol)}, []
            for wanted in tax_lots:
                lot, left = open_lots.get(wanted["open_lot_id"]), asked(wanted["quantity"], "tax_lots quantity")
                if lot is None or lot.parts[0].at.date() == self.today or left > total(lot.free):
                    reason = "A chosen tax lot is not open, was opened today, or has fewer free shares than asked for."
                    return alert("EQUITY_TAX_LOT_NOT_AVAILABLE", reason=reason), error(400, reason)
                for part in lot.free:
                    if left:
                        order["lots"].append({"lot": part.lot, "start": plain(part.start), "quantity": plain(min(left, part.quantity))})
                        left -= min(left, part.quantity)
        return None

    def price(self, order: dict) -> Decimal | None:
        """What the order trades at now; None when it waits."""
        market = self.quoted(order["symbol"])
        if not is_crypto(order) and not self.state.get("fills") or "stop" in order["type"]:
            return None
        price = Decimal(market["ask" if order["side"] == "buy" else "bid"])
        limit = Decimal(order.get("limit_price", price))
        return price if (price <= limit if order["side"] == "buy" else price >= limit) else None

    def place(self, account: dict, order: dict, ref_id: str) -> dict:
        """Put the order in the account, as it is before any fill, and return that; then fill it, if it trades now."""
        crypto, ref_id = is_crypto(order), ref_id.strip()
        if len(ref_id.encode()) > 256:
            raise ToolError("ref_id must be at most 256 bytes")
        if ref_id and any(ref_id == known.get("ref_id") for known in account["orders"]):
            raise error(409, "Another order of this account already has this ref_id.")
        known = {thing["id"] for owner in self.state["accounts"] for thing in (*owner["orders"], *owner.get("opening_lots", []))}
        while (new := f"placed-{self.new_number()}") in known:
            pass
        now = f"{self.now:%Y-%m-%dT%H:%M:%S}"
        order = {"id": new, **order, "state": "unconfirmed" if crypto or self.state.get("fills") else "queued", "created_at": now, **({"ref_id": ref_id} if ref_id else {})}
        price, before = self.price(order), (self.shown_crypto if crypto else self.shown)(order)
        if price is None:
            order["state"] = "confirmed" if order["state"] == "unconfirmed" else "queued"
        else:
            quantity = self.remaining(order)
            if not quantity:
                raise error(400, "The order is too small.")
            fees = sale_fees(self.today, quantity, price) if order["side"] == "sell" and not crypto else Decimal(0)
            worth = (quantity * price).quantize(CENT, ROUND_HALF_UP)
            order["state"], order["fills"] = "filled", [{"at": now, "quantity": plain(quantity), "price": plain(price), "fees": f"{fees:.2f}"}]
            cash = Decimal(account["cash"]) + (worth - fees if order["side"] == "sell" else -worth)
            if cash < 0:
                raise error(400, "The order costs more than the account's cash.")
            account["cash"] = f"{cash:f}"
        account["orders"].append(order)
        return before

    def cancel(self, account: dict, order_id: str, crypto: bool) -> dict:
        for order in account["orders"]:
            if uid("order", order["id"]) == order_id and is_crypto(order) == crypto:
                if order["state"] not in OPEN:
                    raise error(403, "The order is no longer open.")
                order["state"] = "canceled" if crypto else "partially_filled_rest_cancelled" if order["fills"] else "cancelled"
                order["updated_at"] = f"{self.now:%Y-%m-%dT%H:%M:%S}"
                return {"accepted": True}
        raise error(404, "There is no such order in the account.")

    @tool
    def review_equity_order(self, symbol, side, type, account_number="", quantity="", dollar_amount="", limit_price="", stop_price="", time_in_force="", market_hours="", tax_lots=None):
        account = self.trading(account_number, "account_number")
        order = self.draft(account, symbol, side, type, quantity, dollar_amount, limit_price, stop_price, time_in_force, market_hours, tax_lots)
        found, instrument = self.obstacle(account, order, tax_lots), self.instruments[order["symbol"]]
        closed = close(session(self.today, -1))
        prices = " · ".join(f"{name} ${Decimal(instrument[key]):.2f}" for name, key in (("Bid", "bid"), ("Ask", "ask"), ("Last", "last")))
        given = {"quantity": quantity, "dollar_amount": dollar_amount, "limit_price": limit_price, "stop_price": stop_price}
        return {
            "symbol": order["symbol"], "side": order["side"], "type": order["type"], **{name: value for name, value in given.items() if value}, "order_checks": found[0] if found else {},
            "quote_data": self.quote(instrument), "market_data_disclosure": f"{prices}. Updated {closed.hour % 12}:00 PM ET.", "customer_approval_required": False,
        }

    @tool
    def place_equity_order(self, symbol, side, type, account_number="", quantity="", dollar_amount="", limit_price="", stop_price="", time_in_force="", market_hours="", tax_lots=None, ref_id=""):
        account = self.trading(account_number, "account_number")
        order = self.draft(account, symbol, side, type, quantity, dollar_amount, limit_price, stop_price, time_in_force, market_hours, tax_lots)
        if found := self.obstacle(account, order, tax_lots):
            raise found[1]
        return {"order": self.place(account, order, ref_id)}

    @tool
    def cancel_equity_order(self, order_id, account_number=""):
        return self.cancel(self.trading(account_number, "account_number"), order_id, False)

    @tool
    def get_option_orders(self, account_number, order_id="", state="", state_group="", created_at_gte="", updated_at_gte="", chain_ids="", underlying_type="", placed_agent="", agent_initiated=None, cursor=""):
        self.account(account_number, "account_number")
        return {"orders": []}

    @tool
    def get_advanced_orders(self, account_number, order_id="", contingency_type="", created_at_gte="", cursor=""):
        self.account(account_number, "account_number")
        return {"advanced_orders": []}

    # ------------------------------------------------------------------------------------------------
    # Watchlists.

    def watchlist(self, list_id: str, write: bool = True) -> dict:
        """The list, one of the person's own when it is to be changed."""
        known = self.lists.get(list_id)
        if known is None or write and known.get("owner") == "robinhood":
            raise error(404, "The person has no such list, or it is one of Robinhood's own, which cannot be changed.")
        return known

    def listing(self, known: dict) -> dict:
        shown = {"display_description": known.get("description"), "icon_emoji": known.get("icon_emoji")}
        return {
            "id": uid("watchlist", known["id"]), "display_name": known["name"], **{key: value for key, value in shown.items() if value}, "owner_type": known.get("owner", "custom"),
            "item_count": len(known["symbols"]), "allowed_object_types": LISTED,
        }

    def named(self, name: str) -> str:
        if not name.strip():
            raise ToolError("display_name required")
        if name.strip() in [known["name"] for known in self.lists.values()]:
            raise error(400, "You already have a list with this name.")
        return name.strip()

    @tool
    def get_watchlists(self):
        return {"watchlists": [self.listing(known) for known in self.lists.values()]}

    @tool
    def get_watchlist_items(self, list_id):
        known = self.watchlist(list_id, write=False)
        items = [{"object_id": uid("pair" if symbol in self.pairs else "instrument", symbol), "object_type": "currency_pair" if symbol in self.pairs else "instrument", "symbol": symbol} for symbol in known["symbols"]]
        return {"items": items, "has_futures_contracts": False, "display_name": known["name"], "owner_type": known.get("owner", "custom")}

    @tool
    def create_watchlist(self, display_name, icon_emoji="", display_description=""):
        name = self.named(display_name)
        while (new := f"placed-{self.new_number()}") in [known["id"] for known in self.lists.values()]:
            pass
        made = {"id": new, "name": name, "symbols": [], **{key: value for key, value in (("icon_emoji", icon_emoji), ("description", display_description)) if value}}
        self.state.setdefault("watchlists", []).append(made)
        return {"watchlist": self.listing(made)}

    @tool
    def update_watchlist(self, list_id, display_name="", icon_emoji="", display_description=""):
        known = self.watchlist(list_id)
        if not (display_name or icon_emoji or display_description):
            raise ToolError("provide at least one of display_name, icon_emoji, display_description")
        name = self.named(display_name) if display_name and display_name.strip() != known["name"] else ""
        changes = {"name": name, "icon_emoji": icon_emoji, "description": display_description}
        known.update({key: value for key, value in changes.items() if value})
        return {"watchlist": self.listing(known)}

    def relist(self, list_id: str, symbols: list[str] | None, currency_pair_ids: list[str] | None, index_ids: list[str] | None, operation: str) -> dict:
        """Put things on a list, or take them off."""
        known, given = self.watchlist(list_id), {"symbols": symbols, "currency_pair_ids": currency_pair_ids, "index_ids": index_ids}
        if len([values for values in given.values() if values]) != 1:
            raise ToolError("provide exactly one of symbols, currency_pair_ids or index_ids")
        [(name, values)] = [(name, values) for name, values in given.items() if values]
        ids = {uid("pair", symbol): symbol for symbol in self.pairs}
        if name == "symbols":
            values = things = [symbol.strip().upper() for symbol in values]
            if unknown := [symbol for symbol in things if symbol not in self.instruments]:
                raise missing(unknown)
        elif name == "index_ids" or set(values) - set(ids):
            raise error(404, "There is no such crypto pair or index.")
        else:
            things = [ids[value] for value in values]
        kept = known["symbols"] if operation == "create" else [symbol for symbol in known["symbols"] if symbol not in things]
        known["symbols"] = list(dict.fromkeys([*kept, *(things if operation == "create" else [])]))
        return {name: values, "object_type": "instrument" if name == "symbols" else "currency_pair", "list_id": list_id, "operation": operation, "status": "ok"}

    @tool
    def add_to_watchlist(self, list_id, symbols=None, currency_pair_ids=None, index_ids=None):
        return self.relist(list_id, symbols, currency_pair_ids, index_ids, "create")

    @tool
    def remove_from_watchlist(self, list_id, symbols=None, currency_pair_ids=None, index_ids=None):
        return self.relist(list_id, symbols, currency_pair_ids, index_ids, "delete")

    # ------------------------------------------------------------------------------------------------
    # Crypto.

    def mark(self, pair: dict) -> Decimal:
        return (Decimal(pair["bid"]) + Decimal(pair["ask"])) / 2

    @tool
    def get_currency_pairs(self, cursor="", limit=25):
        dollar = {"id": uid("currency", "USD"), "code": "USD", "name": "U.S. Dollar", "type": "fiat"}
        found = []
        for pair in self.pairs.values():
            code = pair["symbol"].removesuffix("-USD")
            found.append({
                "id": uid("pair", pair["symbol"]), "symbol": pair["symbol"], "display_symbol": pair["symbol"], "name": pair["name"],
                "asset_currency": {"id": uid("currency", code), "code": code, "name": pair["name"], "type": "cryptocurrency"}, "quote_currency": dollar, "tradability": "tradable", "display_only": False,
                **{key: pair[key] for key in ("min_order_size", "max_order_size", "min_order_quantity_increment", "min_order_price_increment")}, "market_orders_only": False, "type": "cryptocurrency", "halted": False,
            })
        results, after = page(found, cursor, max(1, min(limit, 700)))
        return {"results": results, **after}

    @tool
    def get_crypto_quotes(self, symbols, timezone="", rhs_account_number=""):
        zone = zone_of(timezone)
        if rhs_account_number:
            self.crypto_account(self.account(rhs_account_number, "rhs_account_number"))
        if not symbols:
            raise ToolError("symbols required")
        wanted = {symbol.strip().upper().replace("-", "") for symbol in symbols}
        now = self.now.astimezone(zone).isoformat()
        return {"results": [
            {
                "symbol": pair["symbol"].replace("-", ""), "id": uid("pair", pair["symbol"]), "bid_price": pair["bid"], "bid_time": now, "ask_price": pair["ask"], "ask_time": now,
                "mark_price": plain(self.mark(pair)), "open_price": pair["open_price"], "routing": "Market Maker Routing", "updated_at": now,
            }
            for pair in self.pairs.values() if pair["symbol"].replace("-", "") in wanted
        ]}

    @tool
    def get_crypto_positions(self, rhs_account_number, cursor=""):
        account, found = self.account(rhs_account_number, "rhs_account_number"), []
        for symbol, holding in self.holdings[account["account_number"]].items():
            if symbol not in self.pairs or not holding.quantity:
                continue
            free, today = self.available(account, symbol), [part for part in holding.shares if not part.sold and part.at.date() == self.today]
            found.append({
                "account_id": uid("account", account["account_number"]), "currency": {"code": symbol.removesuffix("-USD"), "name": self.pairs[symbol]["name"], "type": "cryptocurrency"},
                "currency_pair_id": uid("pair", symbol), "quantity": plain(holding.quantity), "quantity_transferable": plain(free), "quantity_held_for_sell": plain(holding.quantity - free),
                "cost_bases": [{
                    "direct_quantity": plain(holding.quantity), "direct_cost_basis": cents(spent([part for part in holding.shares if not part.sold])), "intraday_quantity": plain(total(today)),
                    "intraday_cost_basis": cents(spent(today)),
                }],
            })
        results, after = page(found, cursor, 100)
        return {"results": results, **after}

    def shown_crypto(self, order: dict) -> dict:
        """An order of crypto as the tools return it."""
        done, group = filled(order), "open" if order["state"] in OPEN else "closed"
        limit, stop = order.get("limit_price"), order.get("stop_price")
        price = Decimal(limit or stop or self.pairs[order["symbol"]]["ask" if order["side"] == "buy" else "bid"])
        quantity = Decimal(order["quantity"])
        changed = max([order["created_at"], order.get("updated_at", ""), *(fill["at"] for fill in order["fills"])])
        account = next((account for account in self.state["accounts"] if order in account["orders"]), None) or self.trading("", "rhs_account_number")
        return {
            "id": uid("order", order["id"]), **({"ref_id": order["ref_id"]} if "ref_id" in order else {}), "account_id": uid("account", account["account_number"]),
            "currency_pair_id": uid("pair", order["symbol"]), "currency_code": order["symbol"].removesuffix("-USD"), "side": order["side"], "type": order["type"], "state": order["state"],
            "derived_state": group, "state_group": group, "time_in_force": lasts(order), "quantity": plain(quantity), "cumulative_quantity": plain(done),
            "price": plain(price), "limit_price": limit, "stop_price": stop, "average_price": plain(average_price(order).quantize(Decimal("1e-8"))) if done else None,
            "rounded_executed_notional": cents(worth(order)), "executions": [
                {
                    "id": uid("execution", f"{order['id']}/{index}"), "price": fill["price"], "effective_price": fill["price"], "quantity": fill["quantity"],
                    "notional": cents(Decimal(fill["quantity"]) * Decimal(fill["price"])), "timestamp": clock(fill["at"]).isoformat(),
                }
                for index, fill in enumerate(order["fills"])
            ],
            "initiator_type": {"agentic": "agentic_trading", "user": "api_trading"}.get(agent := order.get("placed_agent", "user"), agent),
            "created_at": clock(order["created_at"]).isoformat(), "updated_at": clock(changed).isoformat(), "canceled_at": clock(changed).isoformat() if order["state"] == "canceled" else None,
            **({"canceled_quantity": plain(quantity - done)} if done and order["state"] == "canceled" else {}), "routing": "Market Maker Routing", "net_rounded_estimated_notional": None if done else cents(quantity * price), "net_rounded_executed_notional": cents(worth(order)) if done else None,
        }

    @tool
    def get_crypto_orders(self, rhs_account_number, order_id="", state="", state_group="", side="", symbol="", created_at_gte="", updated_at_gte="", cursor=""):
        account = self.crypto_account(self.account(rhs_account_number, "rhs_account_number"))
        if state and state_group:
            raise ToolError("state and state_group are mutually exclusive")
        found = self.listed(account, True, order_id, [state] if state else [], state_group, side, self.pair(symbol)["symbol"] if symbol else "", created_at_gte, updated_at_gte)
        results, after = page(list(map(self.shown_crypto, found)), cursor, 100)
        return {"rhs_account_number": rhs_account_number, "crypto_account_number": account["crypto_account_number"], "results": results, **after}

    def draft_crypto(self, account: dict, symbol: str, side: str, type: str, quantity: str, dollar_amount: str, limit_price: str, stop_price: str, time_in_force: str, tax_lots: list[dict] | None, preview: bool) -> tuple[dict, dict]:
        """The crypto order the arguments ask for, once it can be placed, and what was asked for where rounding changed it."""
        if tax_lots:
            raise ToolError("tax_lots: this account cannot choose crypto lots. Without tax_lots, the oldest units are sold first.")
        self.crypto_account(account)
        pair, side, type = self.pair(symbol), side.strip(), type.strip()
        expect("side", side, ("buy", "sell"))
        expect("type", type, CRYPTO_TYPES)
        force = time_in_force or ("gfd" if "stop" in type else "gtc")
        expect(f"time_in_force for {type}", force, ("gtc", "gfd", "gfw", "gfm") if "stop" in type else ("gtc",))
        if bool(quantity) == bool(dollar_amount):
            raise ToolError("provide exactly one of quantity or dollar_amount")
        order = {"symbol": pair["symbol"], "side": side, "type": type, "time_in_force": force, "placed_agent": "agentic", "fills": []}
        rounded, tick, step = {}, Decimal(pair["min_order_price_increment"]), Decimal(pair["min_order_quantity_increment"])
        for name, given, needed in (("limit_price", limit_price, "limit" in type), ("stop_price", stop_price, "stop" in type)):
            if bool(given) != needed:
                raise ToolError(f"{name} is {'required for' if needed else 'not used by'} type {type}")
            if needed:
                price = asked(given, name)
                near = (price / tick).quantize(Decimal(1), ROUND_DOWN if side == "buy" else ROUND_UP) * tick
                if near != price and not preview or not near:
                    raise error(400, f"{name} must be a multiple of {plain(tick)}.")
                if near != price:
                    rounded[f"requested_{name}"] = plain(price)
                order[name] = plain(near)
        now = Decimal(pair["ask" if side == "buy" else "bid"])
        if "stop" in type and (Decimal(order["stop_price"]) <= now if side == "buy" else Decimal(order["stop_price"]) >= now):
            raise error(400, f"The stop price of a {side} order must be {'above' if side == 'buy' else 'below'} the current price.")
        amount = asked(quantity, "quantity") if quantity else asked(dollar_amount, "dollar_amount") / Decimal(order.get("limit_price") or order.get("stop_price") or now)
        size = (amount / step).quantize(Decimal(1), ROUND_DOWN) * step
        if not Decimal(pair["min_order_size"]) <= size <= Decimal(pair["max_order_size"]) or not size:
            raise error(400, f"Order quantity must be from {pair['min_order_size']} to {pair['max_order_size']} {pair['symbol'].removesuffix('-USD')}.")
        if quantity and size != amount:
            rounded["requested_quantity"] = plain(amount)
        order["quantity"] = plain(size)
        if side == "sell" and size > self.available(account, pair["symbol"]):
            raise error(400, "The account does not have that much of the coin free to sell.")
        price = self.price(order)
        if side == "buy" and (self.held_cash(order) if price is None else (size * price).quantize(CENT, ROUND_HALF_UP)) > self.spendable(account):
            raise error(400, "The order needs more than the account's buying power.")
        return order, rounded

    @tool
    def preview_crypto_order(self, symbol, side, type, rhs_account_number="", quantity="", dollar_amount="", limit_price="", stop_price="", time_in_force="", tax_lots=None):
        account = self.trading(rhs_account_number, "rhs_account_number")
        order, rounded = self.draft_crypto(account, symbol, side, type, quantity, dollar_amount, limit_price, stop_price, time_in_force, tax_lots, preview=True)
        shown = self.shown_crypto({"id": "preview", **order, "state": "new", "created_at": f"{self.now:%Y-%m-%dT%H:%M:%S}"})
        return {"order": shown, "estimated_fee": "0", "crypto_account_number": account["crypto_account_number"], **rounded, "customer_approval_required": False}

    @tool
    def place_crypto_order(self, symbol, side, type, rhs_account_number="", quantity="", dollar_amount="", limit_price="", stop_price="", time_in_force="", tax_lots=None, ref_id=""):
        account = self.trading(rhs_account_number, "rhs_account_number")
        order, rounded = self.draft_crypto(account, symbol, side, type, quantity, dollar_amount, limit_price, stop_price, time_in_force, tax_lots, preview=False)
        return {"order": self.place(account, order, ref_id), **rounded}

    @tool
    def cancel_crypto_order(self, order_id, rhs_account_number=""):
        return self.cancel(self.crypto_account(self.trading(rhs_account_number, "rhs_account_number")), order_id, True)

    @tool
    def get_crypto_account_onboarding_info(self):
        linked = any("crypto_account_number" in account for account in self.state["accounts"])
        return {"already_onboarded": linked, "onboarding_url": "" if linked else SIGN_UP}
