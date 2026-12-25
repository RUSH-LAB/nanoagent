"""Polymarket, through the tools of the most used MCP server for it.

Of the 23 tools (connector.json) 21, of its 45, are those of https://github.com/caiovicentino/polymarket-mcp-server at c81ac999,
version 0.3.0 (MIT, see LICENSE), 786 stars; Polymarket has no connector of its own. Left out: those that say themselves
they have no data (price history, holders), advice (analyze_, suggest_, compare_), live subscriptions, the activity log,
batch and smart orders, and what other tools here show too (featured, sports and crypto markets, spread, volume, liquidity,
one order's status). get_watchlist and update_watchlist are our own: MyPCBench's prediction market has a watchlist, and no
connector found does. A market has the fields of Polymarket's own Gamma API, as it gave them on 2026-12-25, without pictures.

What Polymarket does follows its documentation, docs.polymarket.com, read on 2026-12-25:

  * a share pays $1 if its outcome wins and nothing if it loses, $0.50 each when neither applies (concepts/resolution);
  * the price shown is the midpoint of the best bid and ask; the last trade's when they are more than $0.10 apart
    (concepts/prices-orderbook). An order to buy No at $0.40 matches one to buy Yes at $0.60 (there, Price Discovery), so No's
    book is Yes's seen from the other side;
  * GTC rests until it is filled or cancelled, GTD until its expiration, at least 3 minutes ahead; FOK fills whole or not at all,
    FAK what it can. A price is a multiple of the market's tick, shares have 2 decimals, rounded down, and an order has a least
    number of shares. What is left below 0.01 shares is dropped (trading/place-orders);
  * an order fills at the resting orders' prices, the best first. Only what is not reserved by open orders can be used, and
    only what is not filled can be cancelled. Matching stops at one's own resting order: what was filled stays, and the rest of
    the new order is cancelled (concepts/order-lifecycle);
  * a taker pays shares x rate x price x (1 - price), to 5 decimals, on top of a buy and off a sale; a resting order pays
    nothing (trading/fees, trading/place-orders). The rate is the market's.

As in the server: an order's ``size`` is in USD, and the shares are that divided by the price; a market order is a FOK order at
the best price, so it fails when that one price has too few shares; an order above a value, $500 unless the owner set another, is
described and placed only with confirm=true; without ``outcome`` it is for Yes.

Where nothing is documented, or the app differs from the server, the choice made here is this:

  * the server's own limits on order size, exposure, liquidity and spread, which its owner sets, are not applied;
  * a sale's ``size`` is in USD at the limit price too. Closing with rebalance_position sells every share, where the server
    works with the value at the current price; without ``outcome`` it is refused when only another outcome is held;
  * a market is found by its condition ID, ID or slug, whichever argument it is given in;
  * a position's average price is that of all shares bought since it was last empty, fees not in it; a sale realizes its price less
    that average, so that realized and unrealized profit add up. The server matches sales with the oldest purchases;
  * the cash balance includes what open orders reserve, so they are not added to the total again, as the server does;
  * positions worth less than min_value are counted, and closed ones, shown with include_closed, are those sold out;
  * get_order_history shows orders of every status; the server's only finds open ones;
  * at the price of one's own resting order the others' shares are filled first, and a new order that fills nothing before it
    is an error;
  * profit on a resolved position still held stays unrealized, since no tool redeems it; get_pnl_summary counts these apart;
  * nobody else trades during a run: a resting order stays, volumes stay, and a market's liquidity is the value of its book;
  * the least size, which the documentation gives once in shares and once in USD, is in shares;
  * times are UTC, a date alone is its whole day, and errors are the server's {"success": false, "error"}, in our words.

The data file: ``user`` {name, email}; ``cash``, the pUSD balance; maybe ``confirm_above``; ``events``; ``trades``; maybe ``orders``
and ``watchlist``, conditionIds in the order they were added.
Prices are between 0 and 1, shares have at most 2 decimals, times are as 2026-02-02T10:14:09Z and not after now.

  * An event has ``id``, ``slug``, ``title`` and ``markets``. A market has the keys of MARKET below, by Gamma's names. ``bids`` and
    ``asks``, [[price, shares], ...] with the best first, are the book of its first outcome; ``clobTokenIds`` its two token IDs.
    A resolved one is ``closed``, with its ``winner`` (one of ``outcomes``, or "" when neither) and an empty book.
  * ``trades`` are all the user ever made, and so give the positions: ``id``, ``market`` (a conditionId), ``outcome``, ``side``,
    ``price``, ``size`` in shares, ``fee`` and ``timestamp``, and maybe the ``order_id`` it filled.
  * ``orders`` as ORDER below: LIVE ones rest, and must not meet the book. An order's trades add up to its ``size_matched``.
"""

import json
import math
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from decimal import ROUND_FLOOR, Decimal

from apps import App, ToolError, hits, problem, terms

TEXT, FILLED, FLAG = {"type": "string"}, {"type": "string", "pattern": "[^\\s]"}, {"type": "boolean"}
AMOUNT = {"type": "number", "minimum": 0, "maximum": 10**12}
SIDE = {"type": "string", "enum": ["BUY", "SELL"]}
PAIR = {"type": "array", "items": FILLED, "minItems": 2, "maxItems": 2}
BOOK = {"type": "array", "items": {"type": "array", "items": AMOUNT, "minItems": 2, "maxItems": 2}}
RULE = "=" * 80
VOLUMES = {"24h": "volume24hr", "7d": "volume1wk", "30d": "volume1mo"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


MARKET = {
    **dict.fromkeys(("id", "conditionId", "slug", "question", "description", "endDate"), FILLED), "outcomes": PAIR, "clobTokenIds": PAIR,
    "tags": {"type": "array", "items": FILLED}, **dict.fromkeys(("volume", *VOLUMES.values()), AMOUNT), "closed": FLAG, "lastTradePrice": AMOUNT,
    "orderPriceMinTickSize": {"type": "number", "enum": [0.1, 0.01, 0.005, 0.0025, 0.001, 0.0001]}, "orderMinSize": AMOUNT, "feeRate": {"type": "number", "enum": [0, 0.01, 0.05]},
    "bids": BOOK, "asks": BOOK,
}
ORDER = {
    "id": FILLED, "market": FILLED, "outcome": FILLED, "side": SIDE, "price": AMOUNT, "original_size": AMOUNT, "size_matched": AMOUNT,
    "status": {"type": "string", "enum": ["LIVE", "MATCHED", "CANCELED", "EXPIRED"]}, "order_type": {"type": "string", "enum": ["GTC", "GTD", "FOK", "FAK"]}, "created_at": TEXT,
}
TRADE = {"id": FILLED, "market": FILLED, "outcome": FILLED, "side": SIDE, "price": AMOUNT, "size": AMOUNT, "fee": AMOUNT, "timestamp": TEXT}
DATA = shape(
    {"user": shape({"name": FILLED, "email": FILLED}, {}), "cash": AMOUNT, "events": rows({"id": FILLED, "slug": FILLED, "title": FILLED, "markets": rows(MARKET, {"winner": TEXT})}, {}), "trades": rows(TRADE, {"order_id": FILLED})},
    {"confirm_above": AMOUNT, "orders": rows(ORDER, {"expiration": {"type": "integer"}}), "watchlist": {"type": "array", "items": FILLED}},
)


def dec(number: float) -> Decimal:
    return Decimal(str(number))


def out(number: Decimal) -> float:
    """At most the 6 decimals that pUSD and shares have."""
    return float(round(number, 6))


def moment(text: str, field: str, last: bool = False) -> datetime:
    """A date or time in ISO form; a date alone is its first moment, or with ``last`` its last one."""
    try:
        read = datetime.fromisoformat(text)
        read = read.replace(tzinfo=UTC) if read.tzinfo is None else read.astimezone(UTC)
        return read.replace(hour=23, minute=59, second=59, microsecond=999999) if last and len(text) <= 10 else read
    except (ValueError, OverflowError) as error:
        raise ToolError(f"{field}: {text!r} is not a date or time in ISO form, as 2026-02-20 or 2026-02-20T14:30:00Z") from error


def answer(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)


def count(limit: float) -> int:
    if limit < 1 or limit != int(limit):
        raise ToolError(f"limit must be a whole number, 1 or more, not {limit}")
    return int(limit)


def fail(text: str) -> ToolError:
    """A failure as the server gives it: an ordinary answer."""
    return ToolError(answer({"success": False, "error": text}), flagged=False)


class Polymarket(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=UTC)
        self.markets, self.event_of, tokens = {}, {}, []
        for event in self.state["events"]:
            for market in event["markets"]:
                self.markets[market["conditionId"]], self.event_of[market["conditionId"]] = market, event
                tokens += market["clobTokenIds"]
        everything = [market for event in self.state["events"] for market in event["markets"]]
        names = [market[key] for market in everything for key in ("id", "conditionId", "slug")]
        orders = self.state.get("orders", [])
        for what, ids in (("market ids and slugs", names), ("clobTokenIds", tokens), ("event ids and slugs", [event[key] for event in self.state["events"] for key in ("id", "slug")]),
                          ("trades", [row["id"] for row in self.state["trades"]]), ("orders", [row["id"] for row in orders]), ("watchlist", self.state.get("watchlist", []))):
            if len({name.casefold() for name in ids}) != len(ids):
                raise ValueError(f"{what}: two are the same")
        if unknown := set(self.state.get("watchlist", [])) - set(self.markets):
            raise ValueError(f"watchlist: no market has the conditionId {sorted(unknown)}")
        try:
            for market in everything:
                self.check_market(market)
            for kind in ("trades", "orders"):
                for row in self.state.get(kind, []):
                    self.check_row(row, "size" if kind == "trades" else "original_size", "timestamp" if kind == "trades" else "created_at")
            matched: dict[str, Decimal] = defaultdict(Decimal)
            known = {order["id"]: order for order in orders}
            for row in self.state["trades"]:
                if "order_id" in row:
                    order = known.get(row["order_id"])
                    if order is None or any(order[key] != row[key] for key in ("market", "outcome", "side")):
                        raise ToolError(f"trade {row['id']}: its order_id is no order, or one of another market, outcome or side")
                    if row["timestamp"] < order["created_at"] or (row["price"] > order["price"] if row["side"] == "BUY" else row["price"] < order["price"]):
                        raise ToolError(f"trade {row['id']}: it is before its order, or at a worse price than the order's")
                    matched[row["order_id"]] += dec(row["size"])
            for order in orders:
                self.check_order(order, matched[order["id"]])
            self.positions = self.held()
            if self.free_cash() < 0:
                raise ToolError("cash: less than the open orders to buy need")
            for (condition, outcome), position in self.positions.items():
                if position["shares"] < self.reserved(condition, outcome):
                    raise ToolError(f"orders: more {outcome} of {condition} for sale than is held")
            for order in self.live():
                if self.reserved(order["market"], order["outcome"]) and (order["market"], order["outcome"]) not in self.positions:
                    raise ToolError(f"order {order['id']}: sells what is not held")
            for market in everything:
                bids, asks = self.book(market, 0)
                if bids and asks and bids[0][0] >= asks[0][0]:
                    raise ToolError(f"{market['slug']}: a bid, maybe an open order's, meets an ask")
        except ToolError as error:
            raise ValueError(str(error)) from error

    def check_market(self, market: dict) -> None:
        where, tick = market["slug"], dec(market["orderPriceMinTickSize"])
        moment(market["endDate"], f"{where}: endDate")
        if len({name.casefold() for name in market["outcomes"]}) != 2:
            raise ToolError(f"{where}: its outcomes are the same")
        for key, sign in (("bids", -1), ("asks", 1)):
            prices = [sign * dec(price) for price, _ in market[key]]
            if prices != sorted(set(prices)):
                raise ToolError(f"{where}: {key} must have the best price first, and each once")
            if any(not 0 < dec(price) < 1 or dec(price) % tick or not size or dec(size) % Decimal("0.01") for price, size in market[key]):
                raise ToolError(f"{where}: {key}: a price is off the tick, or a size is 0 or has more than 2 decimals")
        if market["closed"] != ("winner" in market) or market.get("winner") not in (None, "", *market["outcomes"]) or market["closed"] and (market["bids"] or market["asks"]):
            raise ToolError(f"{where}: a closed market, and only one, has a winner (an outcome or \"\"), and no bids or asks")
        if not market["volume24hr"] <= market["volume1wk"] <= market["volume1mo"] <= market["volume"]:
            raise ToolError(f"{where}: a longer time has less volume than a shorter one")
        if market["lastTradePrice"] > 1 or not market["orderMinSize"]:
            raise ToolError(f"{where}: lastTradePrice is above 1, or orderMinSize is 0")

    def check_row(self, row: dict, size: str, time: str) -> None:
        market = self.markets.get(row["market"])
        if market is None or row["outcome"] not in market["outcomes"]:
            raise ToolError(f"{row['id']}: its market or outcome is not in events")
        if not 0 < row["price"] < 1 or not row[size] or dec(row[size]) % Decimal("0.01"):
            raise ToolError(f"{row['id']}: its price is not between 0 and 1, or its size is 0 or has more than 2 decimals")
        if row[time] != self.stamp(read := moment(row[time], row["id"])) or read > self.now:
            raise ToolError(f"{row['id']}: its time is not as 2026-02-02T10:14:09Z, or is after the start of the run's date")

    def check_order(self, order: dict, matched: Decimal) -> None:
        full, live = order["size_matched"] == order["original_size"], order["status"] == "LIVE"
        if matched != dec(order["size_matched"]) or matched > dec(order["original_size"]):
            raise ToolError(f"order {order['id']}: its trades add up to {matched}, not to its size_matched, or to more than its size")
        if full != (order["status"] == "MATCHED") or live and (order["order_type"] not in ("GTC", "GTD") or self.markets[order["market"]]["closed"]):
            raise ToolError(f"order {order['id']}: its status does not agree with its sizes, its type or its market")
        if ("expiration" in order) != (order["order_type"] == "GTD") or live and order.get("expiration", math.inf) <= self.now.timestamp():
            raise ToolError(f"order {order['id']}: a GTD order, and only one, has an expiration, and a live one's is after now")
        if order["order_type"] == "FOK" and matched and not full or order["status"] == "EXPIRED" and order.get("expiration", math.inf) > self.now.timestamp():
            raise ToolError(f"order {order['id']}: a FOK order fills whole or not at all, and only a GTD order whose expiration is past is EXPIRED")
        if live and dec(order["price"]) % dec(self.markets[order["market"]]["orderPriceMinTickSize"]):
            raise ToolError(f"order {order['id']}: its price is off the market's tick")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """What is null or empty is not given, and no number is infinite, none or beyond any amount of money."""
        if odd := [key for key, value in arguments.items() if isinstance(value, int | float) and not abs(value) <= 10**12]:
            raise ToolError(f"{odd[0]}: the number is out of range")
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or value not in (None, "")}

    # What is derived from the state.

    def stamp(self, time: datetime) -> str:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ")

    def live(self) -> list[dict]:
        return [order for order in self.state.get("orders", []) if order["status"] == "LIVE"]

    def free_cash(self) -> Decimal:
        return dec(self.state["cash"]) - self.held_for_orders()

    def held_for_orders(self) -> Decimal:
        return sum((self.left(order) * dec(order["price"]) for order in self.live() if order["side"] == "BUY"), Decimal())

    def left(self, order: dict) -> Decimal:
        return dec(order["original_size"]) - dec(order["size_matched"])

    def reserved(self, condition: str, outcome: str) -> Decimal:
        """The shares that open orders sell."""
        return sum((self.left(order) for order in self.live() if (order["market"], order["outcome"], order["side"]) == (condition, outcome, "SELL")), Decimal())

    def held(self) -> dict[tuple[str, str], dict]:
        """Each position there is or was, by market and outcome, from the trades, oldest first."""
        found: dict = defaultdict(lambda: {"shares": Decimal(), "cost": Decimal(), "sales": []})
        for trade in sorted(self.state["trades"], key=lambda trade: trade["timestamp"]):
            position, size, price = found[trade["market"], trade["outcome"]], dec(trade["size"]), dec(trade["price"])
            if trade["side"] == "BUY":
                position["shares"] += size
                position["cost"] += size * price
                continue
            if size > position["shares"]:
                raise ToolError(f"trade {trade['id']}: sells more than was held")
            cost = position["cost"] * size / position["shares"]
            position["sales"].append((trade["timestamp"], size * price - cost))
            position["shares"] -= size
            position["cost"] = position["cost"] - cost if position["shares"] else Decimal()
        return dict(found)

    def book(self, market: dict, index: int, others: bool = False) -> tuple[list, list]:
        """The bids and asks of an outcome, [price, shares] with the best first: the first outcome's in the data and the open
        orders, without them when ``others``, or for the second the same from the other side."""
        sides = [defaultdict(Decimal, {dec(price): dec(size) for price, size in market[key]}) for key in ("bids", "asks")]
        for order in [] if others else self.live():
            if order["market"] == market["conditionId"]:
                buys, price = self.as_first(market, order["outcome"], order["side"], dec(order["price"]))
                sides[0 if buys else 1][price] += self.left(order)
        bids, asks = sorted(sides[0].items(), reverse=True), sorted(sides[1].items())
        return (bids, asks) if index == 0 else ([(1 - price, size) for price, size in asks], [(1 - price, size) for price, size in bids])

    def as_first(self, market: dict, outcome: str, side: str, price: Decimal) -> tuple[bool, Decimal]:
        """An order as one for the market's first outcome: whether it buys, and its price."""
        first = outcome == market["outcomes"][0]
        return (side == "BUY") == first, price if first else 1 - price

    def price(self, market: dict, index: int) -> Decimal:
        """What a share of the outcome is worth: what it pays once resolved, before that the price Polymarket shows."""
        if market["closed"]:
            return Decimal("0.5") if not market["winner"] else Decimal(market["outcomes"][index] == market["winner"])
        bids, asks = self.book(market, 0)
        shown = (bids[0][0] + asks[0][0]) / 2 if bids and asks and asks[0][0] - bids[0][0] <= Decimal("0.1") else dec(market["lastTradePrice"])
        return shown if index == 0 else 1 - shown

    def shown(self, market: dict) -> dict:
        """The market as the Gamma API gives it: some lists and numbers are texts there."""
        (bids, asks), event = self.book(market, 0), self.event_of[market["conditionId"]]
        value = sum((price * size for price, size in bids + asks), Decimal())
        return {
            **{key: market[key] for key in ("id", "question", "conditionId", "slug", "endDate", "description")},
            "outcomes": json.dumps(market["outcomes"], ensure_ascii=False), "outcomePrices": json.dumps([str(out(self.price(market, index))) for index in (0, 1)]),
            "clobTokenIds": json.dumps(market["clobTokenIds"]), "volume": str(market["volume"]), **{key: market[key] for key in VOLUMES.values()}, "liquidity": str(out(value)),
            "active": True, "closed": market["closed"], "acceptingOrders": not market["closed"],
            **({"bestBid": out(bids[0][0])} if bids else {}), **({"bestAsk": out(asks[0][0])} if asks else {}), **({"spread": out(asks[0][0] - bids[0][0])} if bids and asks else {}),
            "lastTradePrice": market["lastTradePrice"], "orderPriceMinTickSize": market["orderPriceMinTickSize"], "orderMinSize": market["orderMinSize"],
            "feeSchedule": {"exponent": 1, "rate": market["feeRate"], "takerOnly": True}, "tags": market["tags"], "events": [{key: event[key] for key in ("id", "slug", "title")}],
        }

    def market(self, name: str) -> dict:
        for market in self.markets.values():
            if name.strip().casefold() in (market["conditionId"].casefold(), market["id"].casefold(), market["slug"].casefold()):
                return market
        raise fail(f"Market {name!r} not found: no market has this condition ID, ID or slug")

    def token(self, token_id: str) -> tuple[dict, int]:
        for market in self.markets.values():
            if token_id in market["clobTokenIds"]:
                return market, market["clobTokenIds"].index(token_id)
        raise fail(f"Token {token_id!r} not found: a market's token IDs are its clobTokenIds")

    def open_markets(self) -> list[dict]:
        return [market for market in self.markets.values() if not market["closed"]]

    def outcome(self, market: dict, outcome: str | None) -> str:
        wanted = "yes" if outcome is None else outcome.strip().casefold()
        for label in market["outcomes"]:
            if label.casefold() == wanted:
                return label
        if outcome is None:
            raise fail(f"This is not a Yes/No market, so the outcome cannot be inferred. Pass 'outcome' explicitly. Available outcomes: {market['outcomes']}")
        raise fail(f"Outcome {outcome!r} not found. Available outcomes: {market['outcomes']}")

    # Finding markets.

    def search_markets(self, query: str, limit: int = 20, filters: dict | None = None) -> str:
        filters = {key: value for key, value in (filters or {}).items() if value}
        if odd := set(filters) - {"active", "closed", "tag"}:
            raise fail(f"filters takes active, closed and tag, not {sorted(odd)}")
        if any(filters.get(key, "true") not in ("true", "false") for key in ("active", "closed")):
            raise fail("filters: active and closed are 'true' or 'false'")
        if not terms(query):
            raise fail("query must have a word to search for")
        found, closed = [], filters.get("closed") == "true"
        for market in self.markets.values() if filters.get("active") != "false" else []:
            title = (market["question"], self.event_of[market["conditionId"]]["title"], market["slug"], *market["tags"], *market["outcomes"])
            named, anywhere = hits(query, *title), hits(query, *title, market["description"])
            if (named or anywhere == len(terms(query))) and ("tag" not in filters or hits(filters["tag"], *market["tags"])):
                found.append(((-named, -anywhere, market["closed"] != closed, -market["volume24hr"]), market))
        found.sort(key=lambda pair: pair[0])
        side = [self.shown(market) for _, market in found if market["closed"] == closed]
        # Whoever asks for one side on purpose gets it, unless it has none.
        if found and (first := found[0][1])["closed"] != closed and not (side and {"active", "closed"} & set(filters)):
            raise fail(f"The best match for {query!r} is {'an open' if closed else 'a closed'} market, {first['question']!r}. filters with closed={'false' if closed else 'true'} finds it")
        return answer(side[:count(limit)])

    def get_trending_markets(self, timeframe: str, limit: int) -> str:
        current = [market for market in self.open_markets() if moment(market["endDate"], "endDate") > self.now]
        return answer([self.shown(market) for market in sorted(current, key=lambda market: -market[VOLUMES[timeframe]])[:count(limit)]])

    def filter_markets_by_category(self, category: str, active_only: bool, limit: int) -> str:
        found = [market for market in self.markets.values() if hits(category, *market["tags"]) == len(terms(category)) > 0]
        if not found:
            raise fail(f"No market has the category or tag {category!r}. There are: {', '.join(sorted({tag for market in self.markets.values() for tag in market['tags']}))}")
        found = [market for market in found if not (active_only and market["closed"])]
        return answer([self.shown(market) for market in found[:count(limit)]])

    def get_event_markets(self, event_slug: str | None = None, event_id: str | None = None) -> str:
        if (name := event_slug or event_id) is None:
            raise fail("Either event_slug or event_id must be provided")
        for event in self.state["events"]:
            if name.strip().casefold() in (event["slug"].casefold(), event["id"].casefold()):
                return answer([self.shown(market) for market in event["markets"]])
        raise fail(f"Event {name!r} not found. A market's events field has its event's id and slug")

    def get_closing_soon_markets(self, hours: int, limit: int) -> str:
        ends = [(moment(market["endDate"], "endDate"), market) for market in self.open_markets()]
        soon = [(end, market) for end, market in ends if 0 <= (end - self.now).total_seconds() <= hours * 3600]
        return answer([self.shown(market) for _, market in sorted(soon, key=lambda pair: pair[0])[:count(limit)]])

    def get_market_details(self, market_id: str | None = None, condition_id: str | None = None, slug: str | None = None) -> str:
        if (name := slug or condition_id or market_id) is None:
            raise fail("One of market_id, condition_id, or slug must be provided")
        return answer(self.shown(self.market(name)))

    def get_current_price(self, token_id: str, side: str) -> str:
        market, index = self.token(token_id)
        bids, asks = self.book(market, index)
        bid, ask = (out(levels[0][0]) if levels and side in (which, "BOTH") else None for levels, which in ((bids, "SELL"), (asks, "BUY")))
        last = dec(market["lastTradePrice"])
        mid = None if bid is None or ask is None else out((dec(bid) + dec(ask)) / 2)
        return answer({"token_id": token_id, "bid": bid, "ask": ask, "mid": mid, "last": out(last if index == 0 else 1 - last), "timestamp": self.stamp(self.now)})

    def get_orderbook(self, token_id: str, depth: int) -> str:
        market, index = self.token(token_id)
        bids, asks = ([{"price": out(price), "size": out(size)} for price, size in levels[:depth]] for levels in self.book(market, index))
        return answer({"token_id": token_id, "bids": bids, "asks": asks, "timestamp": self.stamp(self.now)})

    def get_watchlist(self) -> str:
        return answer({"success": True, "total_markets": len(self.state.get("watchlist", [])), "watchlist": [self.shown(self.markets[condition]) for condition in self.state.get("watchlist", [])]})

    def update_watchlist(self, add: tuple | list = (), remove: tuple | list = ()) -> str:
        added, removed = (list(dict.fromkeys(self.market(name)["conditionId"] for name in names)) for names in (add, remove))
        saved = self.state.get("watchlist", [])
        if not added and not removed or set(added) & set(removed):
            raise fail("Name the markets to add or to remove, none in both")
        if missing := [self.markets[condition]["question"] for condition in removed if condition not in saved]:
            raise fail(f"Not on the watchlist: {missing}")
        self.state["watchlist"] = [condition for condition in saved if condition not in removed] + [condition for condition in added if condition not in saved]
        return self.get_watchlist()

    # Orders.

    def new_id(self, kind: str) -> str:
        known = {row["id"] for row in self.state.get(kind, [])}
        while (name := f"0x{self.new_number():064x}") in known:
            pass
        return name

    def place(self, market: dict, outcome: str, side: str, price: Decimal, shares: Decimal, kind: str, expiration: int | None, confirm: bool) -> dict:
        """An order made: filled as far as the book allows, and the rest of a GTC or GTD order left resting."""
        condition, tick, usd = market["conditionId"], dec(market["orderPriceMinTickSize"]), shares * price
        details = {
            "market_id": condition, "token_id": market["clobTokenIds"][market["outcomes"].index(outcome)], "outcome": outcome, "side": side,
            "price": out(price), "size_shares": out(shares), "size_usd": out(usd), "order_type": kind,
        }
        if price % tick or not 0 < price < 1:
            raise fail(f"Price {out(price)} breaks the market's minimum tick size rule: it must be a multiple of {tick}, above 0 and below 1")
        if shares < dec(market["orderMinSize"]):
            raise fail(f"Size ({out(shares)} shares, ${out(usd)}) is lower than the market's minimum: {market['orderMinSize']} shares")
        if kind == "GTD" and (expiration is None or expiration < self.now.timestamp() + 180):
            raise fail(f"A GTD order needs an expiration, a Unix timestamp at least 3 minutes after now, {int(self.now.timestamp())}")
        if kind != "GTD" and expiration:
            raise fail("Only a GTD order has an expiration")
        buys, limit = self.as_first(market, outcome, side, price)
        sign = 1 if buys else -1
        own = [(sign * theirs[1], order) for order in self.live() if order["market"] == condition and (theirs := self.as_first(market, order["outcome"], order["side"], dec(order["price"])))[0] != buys and sign * theirs[1] <= sign * limit]
        nearest, met = min(own, key=lambda pair: pair[0], default=(sign * limit, None))
        fills, left = [], shares
        for level, size in self.book(market, 0, others=True)[1 if buys else 0]:
            if left and sign * level <= nearest:
                fills.append((level, min(left, size)))
                left -= fills[-1][1]
        stopped = f"It reached your own open order {met['id']}, to {met['side']} {met['outcome']} at {met['price']}, where matching stops" if met and left else ""
        if stopped and not fills:
            raise fail(f"The order was cancelled with nothing filled. {stopped}")
        if kind == "FOK" and left:
            raise fail(f"The order could not be fully filled, and FOK orders are fully filled or killed: at {out(price)} or better there are {out(shares - left)} of the {out(shares)} shares" + (f". {stopped}" if stopped else ""))
        if kind == "FAK" and not fills:
            raise fail(f"No orders found to match with the FAK order at {out(price)} or better")
        trades = [(level if outcome == market["outcomes"][0] else 1 - level, size) for level, size in fills]
        fees = [round(size * dec(market["feeRate"]) * paid * (1 - paid), 5) for paid, size in trades]
        rests = left if kind in ("GTC", "GTD") and not stopped else Decimal()
        value = sum((paid * size for paid, size in trades), Decimal())
        if side == "BUY" and (needs := value + sum(fees) + rests * price) > (has := self.free_cash()):
            raise fail(f"Not enough balance: the order needs ${needs:.2f} with fees, and ${has:.2f} is free (${self.state['cash']:.2f} less what open orders reserve)")
        if side == "SELL":
            held = self.positions.get((condition, outcome), {"shares": Decimal()})["shares"]
            if shares > (has := held - self.reserved(condition, outcome)):
                raise fail(f"Not enough balance: the order sells {out(shares)} shares of {outcome}, and {out(has)} are free ({out(held)} held, the rest reserved by open orders)")
        if usd > (above := dec(self.state.get("confirm_above", 500))) and not confirm:
            return {"success": False, "status": "confirmation_required", "reason": f"order value ${usd:.2f} exceeds the confirmation threshold of ${above:.2f}",
                    "message": "Review the details and call again with confirm=true to place this order.", "details": details}
        order = {
            "id": self.new_id("orders"), "market": condition, "outcome": outcome, "side": side, "price": out(price), "original_size": out(shares), "size_matched": out(shares - left),
            "status": "LIVE" if rests else "CANCELED" if left else "MATCHED", "order_type": kind, "created_at": self.stamp(self.now), **({"expiration": expiration} if kind == "GTD" else {}),
        }
        self.state.setdefault("orders", []).append(order)
        for (paid, size), fee in zip(trades, fees, strict=True):
            self.state["trades"].append({**{key: order[key] for key in ("market", "outcome", "side")}, "id": self.new_id("trades"), "order_id": order["id"], "price": out(paid), "size": out(size), "fee": out(fee), "timestamp": self.stamp(self.now)})
        if fills:
            levels = market["asks" if buys else "bids"]
            levels[:len(fills)] = [[levels[len(fills) - 1][0], out(rest)]] if (rest := dec(levels[len(fills) - 1][1]) - fills[-1][1]) else []
            market["lastTradePrice"] = out(fills[-1][0])
            self.state["cash"] = out(dec(self.state["cash"]) + (-value if side == "BUY" else value) - sum(fees))
        filled = {"shares": out(shares - left), "average_price": out(value / (shares - left)) if fills else None, "value_usd": out(value), "fee_usd": out(sum(fees, Decimal()))}
        return {"success": True, "order_id": order["id"], "status": "matched" if fills else "live", "details": details | {"timestamp": order["created_at"]}, "filled": filled, "resting_shares": out(rests)} | ({"cancelled_shares": out(left), "message": f"The rest of the order was cancelled. {stopped}"} if stopped else {})

    def usd_order(self, market: dict, outcome: str, side: str, price: Decimal, size: float, kind: str, expiration: int | None, confirm: bool) -> dict:
        shares = (dec(size) / price).quantize(Decimal("0.01"), ROUND_FLOOR)
        return self.place(market, outcome, side, price, shares, kind, expiration, confirm)

    def create_limit_order(self, market_id: str, side: str, price: float, size: float, order_type: str, confirm: bool, expiration: int | None = None, outcome: str | None = None) -> str:
        market = self.tradable(market_id)
        return answer(self.usd_order(market, self.outcome(market, outcome), side, dec(price), size, order_type, expiration, confirm))

    def tradable(self, name: str) -> dict:
        market = self.market(name)
        if market["closed"]:
            raise fail(f"This market is resolved and accepts no orders: {self.result(market)}. No tool here redeems its shares")
        return market

    def best(self, market: dict, outcome: str, side: str) -> Decimal:
        levels = self.book(market, market["outcomes"].index(outcome))[1 if side == "BUY" else 0]
        if not levels:
            raise fail(f"No {'asks' if side == 'BUY' else 'bids'} available in the order book of {outcome}")
        return levels[0][0]

    def create_market_order(self, market_id: str, side: str, size: float, confirm: bool, outcome: str | None = None) -> str:
        market = self.tradable(market_id)
        label = self.outcome(market, outcome)
        best = self.best(market, label, side)
        result = self.usd_order(market, label, side, best, size, "FOK", None, confirm)
        return answer(result | {"execution_type": "market_order"} | ({"executed_price": out(best)} if result["success"] else {}))

    def rebalance_position(self, market_id: str, max_slippage: float, confirm: bool, target_size: float = 0, outcome: str | None = None) -> str:
        market = self.tradable(market_id)
        condition = market["conditionId"]
        held = {name: self.positions[condition, name]["shares"] for name in market["outcomes"] if self.positions.get((condition, name), {}).get("shares")}
        if outcome is None and held and "yes" not in {name.casefold() for name in held}:
            raise fail(f"You hold {' and '.join(held)} in this market. Pass 'outcome' explicitly")
        label = self.outcome(market, outcome)
        if label not in held:
            raise fail(f"No position in {label} of this market")
        if target_size < 0:
            raise fail("target_size must be in USD, 0 or more; 0 or none closes the position")
        index = market["outcomes"].index(label)
        mid = self.price(market, index)
        current = held[label] * mid
        adjustment = dec(target_size) - current
        if target_size and abs(adjustment) < 1:
            return answer({"success": True, "message": "Position already at target, within $1", "current_size": out(current), "target_size": target_size, "adjustment_needed": out(adjustment)})
        side = "BUY" if adjustment > 0 else "SELL"
        expected = self.best(market, label, side)
        if (slippage := abs(expected - mid) / mid) > dec(max_slippage):
            raise fail(f"Slippage too high: expected {expected:.4f}, {slippage:.2%} from the current price {mid:.4f}, and max_slippage is {dec(max_slippage):.2%}")
        shares = held[label] if not target_size else (abs(adjustment) / mid).quantize(Decimal("0.01"), ROUND_FLOOR)
        result = self.place(market, label, side, expected, shares, "GTC", None, confirm)
        summary = {
            "current_size": out(current), "target_size": target_size, "adjustment": out(adjustment), "outcome": label, "side": side, "size_shares": out(shares),
            "execution_price": out(expected), "mid_price": out(mid), "slippage": out(slippage),
        }
        return answer({"success": result["success"], "rebalance_summary": summary, "order_result": result})

    def orders_of(self, market_id: str | None) -> list[dict]:
        condition = self.market(market_id)["conditionId"] if market_id else None
        return [order for order in self.state.get("orders", []) if condition in (None, order["market"])]

    def named(self, order: dict) -> dict:
        market = self.markets[order["market"]]
        return order | {"market_question": market["question"], "asset_id": market["clobTokenIds"][market["outcomes"].index(order["outcome"])]}

    def get_open_orders(self, market_id: str | None = None) -> str:
        found = [self.named(order) for order in self.orders_of(market_id) if order["status"] == "LIVE"]
        return answer({"success": True, "total_open_orders": len(found), "markets": len({order["market"] for order in found}), "orders": found})

    def get_order_history(self, limit: int, market_id: str | None = None, start_date: str | None = None, end_date: str | None = None) -> str:
        found = self.between(self.orders_of(market_id), "created_at", start_date, end_date)
        shown = found[:count(limit)]
        statuses, ids = [order["status"] for order in shown], {order["id"] for order in shown}
        volume = sum((dec(trade["size"]) * dec(trade["price"]) for trade in self.state["trades"] if trade.get("order_id") in ids), Decimal())
        return answer({"success": True, "total_orders": len(shown), "not_shown": len(found) - len(shown), "filled": statuses.count("MATCHED"), "cancelled": statuses.count("CANCELED"), "total_volume_usd": out(volume), "orders": [self.named(order) for order in shown]})

    def between(self, items: list[dict], field: str, start: str | None, end: str | None) -> list[dict]:
        """The items from ``start`` to ``end``, newest first; of two at one time the later in the list is the newer."""
        first, last = moment(start, "start_date") if start else None, moment(end, "end_date", last=True) if end else None
        if first and last and first > last:
            raise ToolError(f"start_date {start} is after end_date {end}")
        found = [item for item in reversed(items) if (first is None or moment(item[field], field) >= first) and (last is None or moment(item[field], field) <= last)]
        return sorted(found, key=lambda item: item[field], reverse=True)

    def cancel(self, orders: list[dict]) -> list[str]:
        for order in orders:
            order["status"] = "CANCELED"
        return [order["id"] for order in orders]

    def cancel_order(self, order_id: str) -> str:
        found = [order for order in self.state.get("orders", []) if order["id"] == order_id.strip()]
        if not found or found[0]["status"] != "LIVE":
            raise fail(f"Order {order_id} " + (f"is {found[0]['status']}: only an open order can be cancelled" if found else "not found"))
        self.cancel(found)
        return answer({"success": True, "order_id": order_id.strip(), "cancelled": True, "timestamp": self.stamp(self.now)})

    def cancel_market_orders(self, market_id: str, asset_id: str | None = None) -> str:
        market = self.market(market_id)
        if asset_id and asset_id not in market["clobTokenIds"]:
            raise fail(f"asset_id: this market has no token {asset_id!r}")
        done = self.cancel([order for order in self.orders_of(market_id) if order["status"] == "LIVE" and asset_id in (None, self.named(order)["asset_id"])])
        return answer({"success": True, "market_id": market["conditionId"], "cancelled_count": len(done), "cancelled_orders": done} | ({} if done else {"message": "No open orders to cancel"}))

    def cancel_all_orders(self) -> str:
        done = self.cancel(self.live())
        return answer({"success": True, "cancelled_count": len(done), "cancelled_orders": done, "timestamp": self.stamp(self.now)})

    # The portfolio, in the server's own texts.

    def open_positions(self) -> list[dict]:
        found = []
        for (condition, outcome), position in self.positions.items():
            if position["shares"]:
                market = self.markets[condition]
                price = self.price(market, market["outcomes"].index(outcome))
                value, cost = position["shares"] * price, position["cost"]
                found.append({"market": market, "outcome": outcome, "shares": position["shares"], "average": cost / position["shares"], "price": price, "value": value, "cost": cost, "pnl": value - cost, "percent": (value - cost) / cost * 100})
        return found

    def result(self, market: dict) -> str:
        return f"{market['winner']} won, its shares pay $1 each and the others nothing" if market["winner"] else "neither outcome won, each share pays $0.50"

    def get_all_positions(self, include_closed: bool, min_value: float, sort_by: str) -> str:
        every = self.open_positions()
        found = sorted((row for row in every if row["value"] >= min_value), key=lambda row: row[{"value": "value", "pnl": "pnl", "size": "shares"}[sort_by]], reverse=True)
        lines = [f"Portfolio Positions ({len(found)} total)", RULE, ""]
        for number, row in enumerate(found, 1):
            lines += [
                f"{number}. {row['market']['question']}", f"   Outcome: {row['outcome']}", f"   Position: {row['shares']:.2f} shares @ ${row['average']:.4f} avg",
                f"   Current: ${row['price']:.4f} | Value: ${row['value']:.2f}", f"   P&L: ${row['pnl']:+.2f} ({row['percent']:+.2f}%)",
                *([f"   Market resolved: {self.result(row['market'])}"] if row["market"]["closed"] else []),
                f"   Market ID: {row['market']['conditionId']}", f"   Token ID: {row['market']['clobTokenIds'][row['market']['outcomes'].index(row['outcome'])]}", "",
            ]
        lines += [RULE, f"Total Portfolio Value: ${sum(row['value'] for row in found):.2f}", f"Total Unrealized P&L: ${sum(row['pnl'] for row in found):+.2f}"]
        if hidden := len(every) - len(found):
            lines.append(f"Not shown or counted: {hidden} worth less than ${min_value:.2f} (min_value)")
        if include_closed:
            sold = [(self.markets[condition]["question"], outcome, sum(gain for _, gain in position["sales"])) for (condition, outcome), position in self.positions.items() if not position["shares"]]
            lines += ["", f"Closed Positions ({len(sold)} total)", *(f"   {question} | {outcome} | Realized P&L: ${gain:+.2f}" for question, outcome, gain in sold)]
        return "\n".join(lines) + "\n"

    def get_position_details(self, market_id: str) -> str:
        market = self.market(market_id)
        found = [row for row in self.open_positions() if row["market"] is market]
        if not found:
            return f"No position found for market {market_id}"
        lines = []
        for row in found:
            bids, asks = self.book(market, market["outcomes"].index(row["outcome"]))
            lines += [
                f"Position Details: {market['question']}", RULE, "", "POSITION OVERVIEW", "-" * 80, f"Outcome: {row['outcome']}", f"Size: {row['shares']:.2f} shares",
                f"Average Entry Price: ${row['average']:.4f}", f"Current Price: ${row['price']:.4f}", f"Cost Basis: ${row['cost']:.2f}", f"Current Value: ${row['value']:.2f}",
                f"Unrealized P&L: ${row['pnl']:+.2f} ({row['percent']:+.2f}%)", "", "MARKET CONDITIONS", "-" * 80,
                f"Resolved: {self.result(market)}" if market["closed"] else f"Best Bid: {f'${bids[0][0]:.4f}' if bids else 'none'}\nBest Ask: {f'${asks[0][0]:.4f}' if asks else 'none'}", "",
            ]
        trades = [trade for trade in self.between(self.state["trades"], "timestamp", None, None) if trade["market"] == market["conditionId"]]
        lines += ["RECENT TRADES (UTC)", "-" * 80, *(f"  {trade['timestamp']} | {trade['side']:4s} | {trade['outcome']} | {trade['size']:.2f} @ ${trade['price']:.4f}" for trade in trades[:5]), RULE]
        return "\n".join(lines)

    def get_portfolio_value(self, include_breakdown: bool) -> str:
        rows, cash, pending = self.open_positions(), dec(self.state["cash"]), self.held_for_orders()
        value = sum((row["value"] for row in rows), Decimal())
        lines = [
            "Portfolio Value Summary", RULE, "", f"Cash Balance (pUSD): ${cash:.2f}", f"  of it reserved by open orders to buy: ${pending:.2f}", f"Open Positions Value: ${value:.2f}",
            "-" * 80, f"TOTAL PORTFOLIO VALUE: ${cash + value:.2f}", "",
        ]
        if include_breakdown and rows:
            lines += ["Market Breakdown", "-" * 80]
            for row in sorted(rows, key=lambda row: row["value"], reverse=True):
                share = row["value"] / value * 100 if value else 0
                lines += [f"{row['market']['question']} ({row['market']['conditionId']})", f"  - {row['outcome']}: {row['shares']:.2f} shares, ${row['value']:.2f} ({share:.1f}% of positions)"]
        return "\n".join([*lines, RULE])

    def get_pnl_summary(self, timeframe: str) -> str:
        since = "" if timeframe == "all" else self.stamp(self.now - {"24h": timedelta(1), "7d": timedelta(7), "30d": timedelta(30)}[timeframe])
        sales = [gain for position in self.positions.values() for time, gain in position["sales"] if time >= since]
        rows = sorted(self.open_positions(), key=lambda row: row["pnl"])
        realized, unrealized = sum(sales, Decimal()), sum((row["pnl"] for row in rows), Decimal())
        fees = sum((dec(trade["fee"]) for trade in self.state["trades"] if trade["timestamp"] >= since), Decimal())
        resolved = [row["pnl"] for row in rows if row["market"]["closed"]]
        wins, losses = sum(gain > 0 for gain in sales), sum(gain < 0 for gain in sales)
        lines = [
            f"P&L Summary ({timeframe})", RULE, "", "PROFIT & LOSS", "-" * 80, f"Realized P&L: ${realized:+.2f}", f"Unrealized P&L: ${unrealized:+.2f}" + ("" if timeframe == "all" else " (of all open positions, since they were bought)"),
            f"Total P&L: ${realized + unrealized:+.2f}", f"Fees Paid: ${fees:.2f} (not taken off above)", "", "TRADING STATISTICS", "-" * 80, f"Sales: {len(sales)}", f"Winning: {wins}", f"Losing: {losses}",
            f"Win Rate of Sales: {wins / len(sales) * 100 if sales else 0:.1f}%",
            f"Resolved positions still held: {len(resolved)}, {sum(gain > 0 for gain in resolved)} at a gain and {sum(gain < 0 for gain in resolved)} at a loss, ${sum(resolved, Decimal()):+.2f} in all, within Unrealized P&L", "",
        ]
        for title, row in (("BEST PERFORMER", rows[-1]), ("WORST PERFORMER", rows[0])) if rows else ():
            lines += [title, "-" * 80, row["market"]["question"], f"Outcome: {row['outcome']}", f"P&L: ${row['pnl']:+.2f}", ""]
        return "\n".join([*lines, RULE])

    def get_trade_history(self, limit: float, side: str, market_id: str | None = None, start_date: str | None = None, end_date: str | None = None) -> str:
        condition = self.market(market_id)["conditionId"] if market_id else None
        found = [trade for trade in self.between(self.state["trades"], "timestamp", start_date, end_date) if condition in (None, trade["market"]) and side in ("BOTH", trade["side"])]
        if not found:
            return "No trades found matching criteria."
        shown = found[:count(limit)]
        lines = [f"Trade History ({len(shown)} trades" + (f" of {len(found)}, the newest" if len(shown) < len(found) else "") + ", times in UTC)", RULE, ""]
        for trade in shown:
            lines += [
                f"[{trade['timestamp']}] {trade['side']}", f"Market: {self.markets[trade['market']]['question']}", f"Outcome: {trade['outcome']}",
                f"Price: ${trade['price']:.4f} | Size: {trade['size']:.2f} shares", f"Value: ${dec(trade['price']) * dec(trade['size']):.2f} | Fee: ${trade['fee']:.4f}", f"Trade ID: {trade['id']}", "",
            ]
        return "\n".join([*lines, RULE, f"Total Volume: ${sum(dec(trade['price']) * dec(trade['size']) for trade in shown):.2f}", ""])
