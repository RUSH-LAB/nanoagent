"""Yahoo Finance, through the tools of the most used MCP server for it.

The tools (connector.json, all 9) are those of https://github.com/Alex2Yang97/yahoo-finance-mcp at b9c17654, version
0.1.1 (MIT, see LICENSE), as its locked mcp 2.1.0 lists them. It is Toolathlon's Yahoo Finance too. Yahoo has no
connector of its own. The server asks Yahoo through yfinance 1.6.0 (github.com/ranaroussi/yfinance at 93eb4c23), so the
fields and their order are yfinance's, written as pandas 3.0.5 writes them. It only reads: no call changes the data.

What the numbers follow, read on 2026-12-25:

  * ``Close`` is adjusted for splits, ``Adj Close`` for splits and dividends (the notes under the table of
    finance.yahoo.com/quote/AAPL/history). A dividend multiplies every earlier close by 1 - dividend / the close before
    its ex-date (help.yahoo.com/kb/SLN28256.html), which the app works out;
  * bars are Yahoo's own, as query1.finance.yahoo.com/v8/finance/chart gave them for AAPL, MSFT, 0700.HK, VOD.L and BTC-USD
    on 2026-12-25: first open, highest high, lowest low, last close and adjusted close, all the volume, and only of days
    in the period. A week is named by its Monday, for ytd by the 1st of January and each 7th day after it. Months are
    whole: the one a period starts inside is left out. Quarters are made of those months, and start in the current
    month or, for ytd, in January, so the first may have fewer. For stocks Yahoo's ytd also leaves out January, its
    weekly bars start a day before its daily ones, and its ytd weeks take a dividend off Adj Close twice: none of these is
    followed here;
  * the New York exchange's days are those of nyse.com/trade/hours-calendars, and the days it closed besides (NYSE_CLOSED)
    those Yahoo's chart has no price of;
  * averages are of the last 50 and 200 closes, volumes of the last 10 days and 3 months, highs and lows of one year, market
    capitalization is price times shares (yfinance, scrapers/quote.py, FastInfo); prices in GBp, ZAc and ILA are in
    hundredths of the currency (yfinance, _CURRENCY_CONVERSIONS);
  * a dotted or slashed class share (BRK.B) is its hyphened symbol, the newest rating of each firm is the one shown, an
    option chain is cut to strikes and columns as the server's own server.py does.

Where nothing is documented, or the app differs from the server, the choice made here is this:

  * the history has both ``Close`` and ``Adj Close``, as the tool's description says. The server's yfinance really gives
    one ``Close``, which is the adjusted one, and does not say so; Open, High and Low are adjusted for splits only;
  * a time in an answer is UTC, as the server gives it: the trading day 2026-03-06 is 2026-03-06T05:00:00.000Z in New York
    and 2026-03-05T16:00:00.000Z in Hong Kong. get_stock_info gives the exchange's time zone. A date decides a case only
    when that is the trap the case is meant to have;
  * "now" is midnight at the start of the run's date at each exchange, so the last price is the last trading day's close and
    the market is closed. 1d and 5d are the last trading days there are prices of; the other periods start on the same
    day of the month so many months or years before the run's date;
  * 1d and 5d have no months or quarters: Yahoo answers with the last day alone, the app refuses;
  * intraday intervals and 5d (which yfinance's source calls nonsense) are refused, and so are periods the description does
    not list. An unknown symbol is an error, and so is a period that starts before the data's prices do, where the
    server would answer with an empty or a shorter list;
  * a strike window that is not above 0, and months_back below 1, are refused, where the server ignores them;
  * USDJPY=X is JPY=X, and a symbol may be in any case. The errors' words are partly our own;
  * dividendYield is a percentage of the price (0.44 is 0.44%), and trailingAnnualDividendYield a fraction of it, as Yahoo
    gives them. The trailing rate is the dividends of the 12 months before the run's date. For a price in pence every amount per
    share in get_stock_info is in pounds, lastDividendValue too, while the dividends of the other tools are in pence, as
    Yahoo's chart has them;
  * an ETF's capital gains are not shown.

The data file: ``tickers``, by Yahoo's symbol, and maybe ``news``. All are the numbers Yahoo shows on the run's date.

  * A ticker has ``name``, ``type`` (Yahoo's quoteType), ``currency``, ``exchange`` (Yahoo's code, NMS), ``timezone``
    (America/New_York), ``last_trade_at`` (2026-02-27T16:00:00, at the exchange, the time of the last price) and ``prices``:
    a CSV text, or {"file": "001/AAPL.csv"}, of the header Date,Open,High,Low,Close,Volume and a line for each trading
    day, oldest first, adjusted for splits only, as Yahoo's own table shows them.
  * Every trading day up to the run's date must have its line. ``closed`` lists the weekdays the exchange was closed on, for
    all but New York's stocks, funds and indexes, whose holidays the app knows.
  * ``prices_since`` is the day from which every trading day has its price, when the first line is later (a holiday).
    ``listed`` is the first day it was ever traded: with prices since then, any period can be asked for.
  * ``dividends`` [{date, amount}] and ``splits`` [{date, numerator, denominator}] are all it ever had, by ex-date, with
    amounts in the price's unit and adjusted for splits.
  * ``info`` has the other fields of get_stock_info, by Yahoo's names (TEXTS, NUMBERS, FRACTIONS, DAYS, MOMENTS below), DAYS as
    2026-02-27 and MOMENTS as last_trade_at. What follows from the prices, dividends and shares is worked out, not given.
    What is per share is in the currency itself (pounds, where prices are in pence). With statements, totalRevenue and
    trailingEps need mostRecentQuarter, and must be what the last four quarters, or the year that ends then, add up to.
  * ``statements``: for each financial_type, [{"date", "Total Revenue": ...}], with yfinance's names and null for none.
  * ``holders``: for each holder_type, its rows (HOLDERS below); major_holders is one object, insider_purchases too.
  * ``options``: {"2026-03-20": {"calls": [...], "puts": [...]}}, an option as OPTION below. Its symbol, percentChange and
    whether it is in the money are worked out.
  * ``recommendations`` and ``upgrades_downgrades``: rows as RECOMMENDED and GRADED below.
  * News: ``tickers``, ``title``, ``summary``, maybe ``description``, ``url`` and ``published`` (2026-02-26T14:05:00, UTC). The
    server shows no date, only the newest 10 with the newest first.
"""

import bisect
import calendar
import json
import math
import re
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from functools import cache
from itertools import groupby, pairwise
from zoneinfo import ZoneInfo

from apps import App, ToolError, problem

HEADER = "Date,Open,High,Low,Close,Volume"
MONTHS = {"1mo": 1, "3mo": 3, "6mo": 6, "1y": 12, "2y": 24, "5y": 60, "10y": 120}
PERIODS = ["1d", "5d", *MONTHS, "ytd", "max"]
INTERVALS = ["1d", "1wk", "1mo", "3mo"]
NOT_KEPT = ["1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h", "5d"]
STATEMENTS = ["income_stmt", "quarterly_income_stmt", "balance_sheet", "quarterly_balance_sheet", "cashflow", "quarterly_cashflow"]
# A whole that is the sum of its parts, by the names of the lines.
SUMS = [("Total Revenue", "Cost Of Revenue", "Gross Profit"), ("Total Assets", "Total Liabilities Net Minority Interest", "Total Equity Gross Minority Interest"), ("Free Cash Flow", "Operating Cash Flow", "Capital Expenditure")]
HUNDREDTHS = {"GBp", "ZAc", "ILA"}
MARKETS = ("EQUITY", "ETF", "INDEX", "MUTUALFUND")  # what is closed at midnight
FRIDAYS = {"Asia/Riyadh", "Asia/Kuwait", "Asia/Qatar", "Africa/Cairo"}  # where the weekend is Friday and Saturday
# The days since 2000 the New York exchange was closed on besides its holidays: 9/11, mourning for presidents, storms.
NYSE_CLOSED = {"2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11", "2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"}

TEXT, FILLED, NUMBER = {"type": "string"}, {"type": "string", "pattern": "[^ ]"}, {"type": "number"}
COUNT, PRICE, RATE = {"type": "integer", "minimum": 0}, {"type": "number", "exclusiveMinimum": 0}, {"type": "number", "minimum": 0}
SHARE = RATE | {"maximum": 1}
DAY = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
TIME = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


TEXTS = ("shortName", "displayName", "fullExchangeName", "address1", "city", "state", "zip", "country", "phone", "website", "irWebsite", "industry", "sector", "category", "fundFamily", "longBusinessSummary", "financialCurrency", "recommendationKey", "averageAnalystRating")
NUMBERS = (
    *("fullTimeEmployees", "beta", "trailingEps", "forwardEps", "epsCurrentYear", "bookValue", "dividendRate", "payoutRatio", "fiveYearAvgDividendYield"),
    *("totalRevenue", "revenuePerShare", "revenueGrowth", "earningsGrowth", "earningsQuarterlyGrowth", "grossProfits", "ebitda", "netIncomeToCommon"),
    *("profitMargins", "returnOnAssets", "returnOnEquity", "totalCash", "totalCashPerShare", "totalDebt"),
    *("debtToEquity", "currentRatio", "quickRatio", "operatingCashflow", "freeCashflow", "sharesOutstanding", "circulatingSupply", "floatShares"),
    *("sharesShort", "shortRatio"),
    *("targetHighPrice", "targetLowPrice", "targetMeanPrice", "targetMedianPrice", "recommendationMean", "numberOfAnalystOpinions"),
    *("totalAssets", "navPrice", "netExpenseRatio", "yield", "ytdReturn", "threeYearAverageReturn", "fiveYearAverageReturn"),
)
FRACTIONS = ("grossMargins", "ebitdaMargins", "operatingMargins", "heldPercentInsiders", "heldPercentInstitutions", "shortPercentOfFloat")
DAYS = ("exDividendDate", "dividendDate", "lastFiscalYearEnd", "nextFiscalYearEnd", "mostRecentQuarter")
MOMENTS = ("earningsTimestampStart", "earningsTimestampEnd")
FUND = rows({"Date Reported": DAY, "Holder": FILLED, "pctHeld": SHARE, "Shares": COUNT, "Value": COUNT}, {"pctChange": NUMBER})
BOUGHT = ("Purchases", "Sales", "Net Shares Purchased (Sold)", "Total Insider Shares Held", "% Net Shares Purchased (Sold)", "% Buy Shares", "% Sell Shares")
HOLDERS = {
    "major_holders": shape({"insidersPercentHeld": SHARE, "institutionsPercentHeld": SHARE, "institutionsFloatPercentHeld": SHARE, "institutionsCount": COUNT}),
    "institutional_holders": FUND,
    "mutualfund_holders": FUND,
    "insider_transactions": rows({"Shares": COUNT, "Value": {"type": ["number", "null"]}, "URL": TEXT, "Text": TEXT, "Insider": FILLED, "Position": TEXT, "Transaction": TEXT, "Start Date": DAY, "Ownership": one("D", "I")}),
    # The period (6m), the shares or fraction of each line, and the first three's number of trades.
    "insider_purchases": shape({"period": FILLED, "Shares": shape(dict.fromkeys(BOUGHT, NUMBER)), "Trans": shape(dict.fromkeys(BOUGHT[:3], COUNT))}),
    "insider_roster_holders": rows({"Name": FILLED, "Position": TEXT, "URL": TEXT, "Most Recent Transaction": TEXT, "Latest Transaction Date": DAY}, {"Position Direct Date": DAY, "Shares Owned Directly": COUNT}),
}
OPTION = shape({"strike": PRICE, "lastTradeDate": TIME, "lastPrice": RATE, "bid": RATE, "ask": RATE, "change": NUMBER, "volume": {"type": ["integer", "null"], "minimum": 0}, "openInterest": COUNT, "impliedVolatility": RATE})
COLUMNS = ("contractSymbol", "lastTradeDate", "strike", "lastPrice", "bid", "ask", "change", "percentChange", "volume", "openInterest", "impliedVolatility", "inTheMoney", "contractSize", "currency")
RECOMMENDED = rows({"period": one("0m", "-1m", "-2m", "-3m"), **dict.fromkeys(("strongBuy", "buy", "hold", "sell", "strongSell"), COUNT)})
GRADED = rows({"GradeDate": TIME, "Firm": FILLED, "ToGrade": TEXT, "FromGrade": TEXT, "Action": one("up", "down", "main", "init", "reit")}, {"priceTargetAction": TEXT, "currentPriceTarget": RATE, "priorPriceTarget": RATE})
TICKER = shape(
    {"name": FILLED, "type": one(*MARKETS, "CURRENCY", "CRYPTOCURRENCY", "FUTURE"), "currency": FILLED, "exchange": FILLED, "timezone": FILLED, "last_trade_at": TIME, "prices": TEXT},
    {
        "prices_since": DAY, "listed": DAY, "closed": {"type": "array", "items": DAY}, "dividends": rows({"date": DAY, "amount": PRICE}), "splits": rows({"date": DAY, "numerator": PRICE, "denominator": PRICE}),
        "info": shape({}, dict.fromkeys(TEXTS, FILLED) | dict.fromkeys(NUMBERS, NUMBER) | dict.fromkeys(FRACTIONS, NUMBER | {"maximum": 1}) | dict.fromkeys(DAYS, DAY) | dict.fromkeys(MOMENTS, TIME) | {"isEarningsDateEstimate": {"type": "boolean"}}),
        "statements": shape({}, dict.fromkeys(STATEMENTS, {"type": "array", "items": {"type": "object", "properties": {"date": DAY}, "required": ["date"], "additionalProperties": {"type": ["number", "null"]}}})),
        "holders": shape({}, HOLDERS),
        "options": {"type": "object", "additionalProperties": shape({"calls": {"type": "array", "items": OPTION}, "puts": {"type": "array", "items": OPTION}})},
        "recommendations": RECOMMENDED, "upgrades_downgrades": GRADED,
    },
)
DATA = shape({"tickers": {"type": "object", "additionalProperties": TICKER}}, {"news": rows({"tickers": {"type": "array", "items": TEXT, "minItems": 1}, "title": FILLED, "summary": TEXT, "url": FILLED, "published": TIME}, {"description": TEXT})})


def symbol(ticker: str) -> str:
    """A ticker as Yahoo writes it: normalize_ticker of the server's server.py, then what yfinance and Yahoo make of it."""
    if share := re.fullmatch(r"\s*([A-Za-z]{1,6})[./-]([ABab])\s*", ticker):
        ticker = f"{share[1]}-{share[2]}"
    ticker = ticker.strip().upper()
    return ticker.removeprefix("USD") if re.fullmatch(r"USD[A-Z]{3}=X", ticker) else ticker


def months_before(day: date, months: int) -> date:
    """The same day of the month, or the month's last, and the first day there is when that is too early."""
    year, month = divmod(day.year * 12 + day.month - 1 - months, 12)
    return date(year, month + 1, min(day.day, calendar.monthrange(year, month + 1)[1])) if year >= 1 else date.min


def bar_start(day: date, interval: str, start: date | None, last_month: int) -> date:
    """The day that names the bar ``day`` is in. Weeks run from ``start``, or from Mondays without one, and quarters
    from the months a whole number of quarters before ``last_month``."""
    if interval == "1wk":
        return day - timedelta((day - start).days % 7 if start else day.weekday())
    return months_before(day.replace(day=1), (day.month - last_month) % 3 if interval == "3mo" else 0) if interval != "1d" else day


@cache
def nyse_holidays(year: int) -> set[date]:
    """The weekdays of the year on which the New York exchange is closed for a holiday."""
    def monday(month: int, week: int) -> date:
        return date(year, month, 1) + timedelta(-date(year, month, 1).weekday() % 7 + 7 * (week - 1))

    # Easter, by the Gregorian calendar's rule (Meeus).
    century, rest = divmod(year, 100)
    epact = (19 * (year % 19) + century - century // 4 - (century - (century + 8) // 25 + 1) // 3 + 15) % 30
    ahead = (32 + 2 * (century % 4) + 2 * (rest // 4) - epact - rest % 4) % 7
    month, day = divmod(epact + ahead - 7 * ((year % 19 + 11 * epact + 22 * ahead) // 451) + 114, 31)
    fixed = [date(year, 1, 1), date(year, 7, 4), date(year, 12, 25), *([date(year, 6, 19)] if year >= 2022 else [])]
    # One on a Saturday is kept on Friday, but for New Year's Day, and one on a Sunday on Monday.
    kept = {day + timedelta({5: -1, 6: 1}.get(day.weekday(), 0)) for day in fixed if (day.month, day.weekday()) != (1, 5)}
    last_monday_of_may = date(year, 5, 31) - timedelta(date(year, 5, 31).weekday())
    return kept | {date(year, month, day + 1) - timedelta(2), monday(1, 3), monday(2, 3), last_monday_of_may, monday(9, 1), monday(11, 1) + timedelta(24 if monday(11, 1).day < 5 else 17)}


def moment(text: str, zone: ZoneInfo) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=zone)


def iso(when: datetime) -> str:
    """As pandas writes a time: in UTC when it has a zone, and as it is when it has none."""
    return when.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z") if when.tzinfo else when.strftime("%Y-%m-%dT%H:%M:%S.000")


def epoch(day: str) -> int:
    return calendar.timegm(date.fromisoformat(day).timetuple())


def tidy(value: float) -> float:
    """A number to the 10 decimals pandas writes."""
    return round(float(value), 10)


def compact(table: list[dict]) -> str:
    return json.dumps(table, ensure_ascii=False, separators=(",", ":"))


def read_prices(text: str) -> list[dict]:
    """The CSV text's days. A ValueError when a line is not one, or is out of order."""
    lines = text.strip().splitlines()
    if not lines or lines.pop(0).strip() != HEADER or not lines:
        raise ValueError(f"prices: must be the line {HEADER} and one for each trading day")
    days = []
    for line in lines:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(,[0-9]+(\.[0-9]+)?){4},[0-9]+", line.strip(), re.ASCII):
            raise ValueError(f"prices: not a day's date, four prices and whole volume: {line!r}")
        day, *numbers, volume = line.strip().split(",")
        opened, high, low, close = map(float, numbers)
        if not 0 < low <= min(opened, close) <= max(opened, close) <= high < math.inf:
            raise ValueError(f"prices: low and high are not the lowest and highest of the day: {line!r}")
        days.append({"day": date.fromisoformat(day), "Open": opened, "High": high, "Low": low, "Close": close, "Volume": int(volume)})
    if any(later["day"] <= earlier["day"] for earlier, later in pairwise(days)):
        raise ValueError("prices: the days must be in order, oldest first, each once")
    return days


class Quote:
    """A ticker's data, checked, with what follows from it. A ValueError when it is not consistent."""

    def __init__(self, name: str, data: dict, today: date) -> None:
        self.symbol, self.data, self.today, self.info = name, data, today, data.get("info", {})
        if symbol(name) != name or not re.fullmatch(r"[A-Z0-9^][A-Z0-9.^=-]*", name):
            raise ValueError("not a symbol as Yahoo writes it, such as AAPL, BRK-B, 0700.HK, EUR=X or ^GSPC")
        try:
            self.zone = ZoneInfo(data["timezone"])
        except (KeyError, OSError) as error:
            raise ValueError(f"timezone: there is no {data['timezone']}") from error
        self.days = read_prices(data["prices"])
        self.last, self.traded_at = self.days[-1], moment(data["last_trade_at"], self.zone)
        dates = [row["day"] for row in self.days]
        if dates[-1] >= today or self.traded_at.date() != dates[-1]:
            raise ValueError("last_trade_at must be on the last day of prices, which is before the run's date")
        self.since = date.fromisoformat(data.get("prices_since", str(dates[0])))
        listed = date.fromisoformat(data["listed"]) if "listed" in data else None
        if self.since > dates[0] or listed and listed > dates[0]:
            raise ValueError("prices_since and listed must not be after the first day of prices")
        self.check_days(set(dates), max(self.since, listed or self.since))
        if listed and self.since <= listed:
            self.since = date.min
        self.dividends = self.events("dividends", dates, lambda row: row["amount"])
        self.splits = self.events("splits", dates, lambda row: row["numerator"] / row["denominator"])
        for before, row in pairwise(self.days):
            ratio, move = self.splits.get(row["day"], 1), row["Open"] / before["Close"]
            if not 2 / 3 < ratio < 1.5 and abs(math.log(move * ratio)) < abs(math.log(move)):
                raise ValueError(f"prices: those before the split of {row['day']} are not adjusted for it")
        factor = 1.0
        for before, row in zip([None, *self.days][-2::-1], self.days[::-1], strict=True):
            row["Adj Close"] = row["Close"] * factor
            if before and (paid := self.dividends.get(row["day"], 0)):
                if paid >= before["Close"]:
                    raise ValueError(f"dividends: that of {row['day']} is not less than the price")
                factor *= 1 - paid / before["Close"]
        self.check_dates()
        self.check_numbers()

    def check_days(self, priced: set[date], first: date) -> None:
        """There is a price for each trading day since ``first``, and for no other day."""
        kind, zone, closed = self.data["type"], self.data["timezone"], {date.fromisoformat(day) for day in self.data.get("closed", [])}
        weekend = () if kind == "CRYPTOCURRENCY" else (4, 5) if zone in FRIDAYS else (5, 6)
        york = zone == "America/New_York" and kind in MARKETS

        def trades(day: date) -> bool:
            return day.weekday() not in weekend and day not in closed and not (york and (day in nyse_holidays(day.year) or str(day) in NYSE_CLOSED))

        if shut := sorted(str(day) for day in priced if not trades(day)):
            raise ValueError(f"prices: the exchange is closed on {', '.join(shut[:5])}")
        if missing := [str(day) for day in map(date.fromordinal, range(first.toordinal(), self.today.toordinal())) if day not in priced and trades(day)]:
            raise ValueError(f"prices: {len(missing)} trading days up to the run's date have none: {', '.join(missing[:5])}" + ("" if york else ". List in closed the days the exchange was closed on"))

    def events(self, name: str, dates: list[date], value) -> dict[date, float]:
        found = {date.fromisoformat(row["date"]): value(row) for row in self.data.get(name, [])}
        if len(found) != len(self.data.get(name, [])) or any(day >= self.today for day in found):
            raise ValueError(f"{name}: two are on one day, or one is not before the run's date")
        if missing := sorted(str(day) for day in found.keys() - set(dates) if day >= dates[0]):
            raise ValueError(f"{name}: not on days that prices has: {missing}")
        return dict(sorted(found.items()))

    def check_dates(self) -> None:
        """Every date is one, and what has happened is before the run's date."""
        holders = self.data.get("holders", {})
        past = [
            *(row["date"] for table in self.data.get("statements", {}).values() for row in table),
            *(value for table in holders.values() if isinstance(table, list) for row in table for key, value in row.items() if "Date" in key),
            *(row["GradeDate"] for row in self.data.get("upgrades_downgrades", [])),
            *(option["lastTradeDate"] for chain in self.data.get("options", {}).values() for side in chain.values() for option in side),
            *(self.info[key] for key in ("lastFiscalYearEnd", "mostRecentQuarter") if key in self.info),
        ]
        future = [*self.data.get("options", {}), *(self.info[key] for key in ("nextFiscalYearEnd",) if key in self.info)]
        for text in (*past, *future, *(self.info[key] for key in (*DAYS, *MOMENTS) if key in self.info)):
            datetime.fromisoformat(text)
        if late := [text for text in past if text >= str(self.today)]:
            raise ValueError(f"not before the run's date: {late[:3]}")
        if early := [text for text in future if text < str(self.today)]:
            raise ValueError(f"options, nextFiscalYearEnd: before the run's date: {early[:3]}")

    def check_numbers(self) -> None:
        """What the data tells twice, it tells alike."""
        info, holders = self.info, self.data.get("holders", {})
        for table in self.data.get("statements", {}).values():
            if len({row["date"] for row in table}) != len(table):
                raise ValueError("statements: two of one kind have the same date")
            for row in table:
                if odd := [name for name in row if name != "date" and not re.fullmatch(r"([A-Z]+|[A-Z][a-z]+)( ([A-Z]+|[A-Z][a-z]+))*", name)]:
                    raise ValueError(f"statements: not named as yfinance names lines (Total Revenue): {odd}")
                for whole, *parts in SUMS:
                    known = [row.get(name) for name in (whole, *parts)]
                    if None not in known and abs(known[0] - known[1] - known[2]) > 1e-6 * abs(known[0]) + 1:
                        raise ValueError(f"statements {row['date']}: {whole} is not {' and '.join(parts)} together")
        for own, theirs in (("heldPercentInsiders", "insidersPercentHeld"), ("heldPercentInstitutions", "institutionsPercentHeld")):
            if own in info and "major_holders" in holders and not math.isclose(info[own], holders["major_holders"][theirs], abs_tol=1e-4):
                raise ValueError(f"info's {own} is not holders' {theirs}")
        if bought := holders.get("insider_purchases", {}).get("Shares"):
            if bought["Purchases"] - bought["Sales"] != bought["Net Shares Purchased (Sold)"]:
                raise ValueError("holders: insider_purchases' net is not its purchases less its sales")
        targets = [info[key] for key in ("targetLowPrice", "targetMeanPrice", "targetHighPrice") if key in info]
        if targets != sorted(targets):
            raise ValueError("info: the target prices are not in order")
        if any(info.get(key, 1) <= 0 for key in ("sharesOutstanding", "circulatingSupply")):
            raise ValueError("info: sharesOutstanding and circulatingSupply must be above 0")
        if self.dividends and info.get("exDividendDate", "9999") < str(max(self.dividends)):
            raise ValueError("info: exDividendDate is before the last of dividends")
        self.check_shares()
        self.check_earnings()
        self.check_options()
        periods = [row["period"] for row in self.data.get("recommendations", [])]
        if len(set(periods)) != len(periods):
            raise ValueError("recommendations: two have the same period")

    def check_shares(self) -> None:
        info, holders, shares = self.info, self.data.get("holders", {}), self.info.get("sharesOutstanding")
        if shares and (more := [key for key in ("floatShares", "sharesShort") if info.get(key, 0) > shares]):
            raise ValueError(f"info: more {more[0]} than sharesOutstanding")
        for kind in ("institutional_holders", "mutualfund_holders"):
            rows = holders.get(kind, [])
            # A report is some months old, and the shares outstanding are today's.
            if shares and (odd := [row["Holder"] for row in rows if abs(row["Shares"] / shares - row["pctHeld"]) > max(0.1 * row["pctHeld"], 0.002)]):
                raise ValueError(f"holders: pctHeld is not Shares of info's sharesOutstanding: {odd[:3]}")
            if (held := math.fsum(row["pctHeld"] for row in rows)) > holders.get("major_holders", {}).get("institutionsPercentHeld", 1) + 0.01:
                raise ValueError(f"holders: the {kind} hold {held:.2%} together, more than all institutions")

    def check_earnings(self) -> None:
        """Revenue and earnings per share of the last 12 months are the statements'."""
        info, statements = self.info, self.data.get("statements", {})
        quarters, years = (sorted(statements.get(kind, []), key=lambda row: row["date"], reverse=True) for kind in ("quarterly_income_stmt", "income_stmt"))
        lines = [("totalRevenue", "Total Revenue", 0), ("netIncomeToCommon", "Net Income Common Stockholders", 0)]
        # Statements may be in another currency than the price (Alibaba's in New York), as earnings per share then are.
        lines += [("trailingEps", "Diluted EPS", 0.05)] if info.get("financialCurrency", self.data["currency"]) == self.data["currency"] else []
        if not (quarters or years) or not (given := [line for line in lines if line[0] in info]):
            return
        if (ends := info.get("mostRecentQuarter")) is None:
            raise ValueError(f"info: {given[0][0]} needs mostRecentQuarter, the end of the 12 months it is of, beside statements")
        if quarters and quarters[0]["date"] != ends:
            raise ValueError("info: mostRecentQuarter is not the last of quarterly_income_stmt")
        year = [row for row in quarters[:4] if (date.fromisoformat(ends) - date.fromisoformat(row["date"])).days < 300]
        for periods in ([row for row in years if row["date"] == ends], year if len(year) == 4 else []):
            for key, line, rounding in given:
                parts = [row.get(line) for row in periods]
                if parts and None not in parts and abs(info[key] - math.fsum(parts)) > max(0.02 * abs(math.fsum(parts)), rounding):
                    raise ValueError(f"info: {key} is {info[key]}, but {line} of the 12 months to {ends} is {tidy(math.fsum(parts))}")

    def check_options(self) -> None:
        """No option is priced so that buying it, or one and selling another, plainly gains without risk. An index's can
        only be exercised at the end, so before it they may be worth less than exercising them."""
        price, margin = self.last["Close"], 0.02 * self.last["Close"]
        for expires, chain in self.data.get("options", {}).items():
            for kind, side in chain.items():
                where, sign = f"options {expires} {kind}", 1 if kind == "calls" else -1
                if any(Decimal(str(option["strike"])) * 1000 % 1 for option in side) or len({option["strike"] for option in side}) != len(side):
                    raise ValueError(f"{where}: a strike is there twice, or has more than 3 decimals, which its symbol cannot tell")
                if wrong := [option["strike"] for option in side if option["ask"] and option["bid"] > option["ask"] or option["change"] > option["lastPrice"]]:
                    raise ValueError(f"{where}: bid above ask, or change above lastPrice: strikes {wrong}")
                # From the dearest strike to the cheapest: quotes, and the last prices of the last trading day.
                ordered = sorted(side, key=lambda option: sign * option["strike"])
                quoted = [(option["strike"], option["ask"], option["bid"]) for option in ordered if option["ask"]]
                traded = [(option["strike"], option["lastPrice"], option["lastPrice"]) for option in ordered if option["lastTradeDate"][:10] == str(self.last["day"])]
                for prices, slack in ((quoted, 0), (traded, margin)):
                    if low := [strike for strike, cost, _ in prices if self.data["type"] != "INDEX" and cost < sign * (price - strike) - margin]:
                        raise ValueError(f"{where}: worth less than exercising them at the price of {price}: strikes {low}")
                    if high := [strike for strike, _, worth in prices if worth > (price if sign == 1 else strike) + margin]:
                        raise ValueError(f"{where}: worth more than the {'stock' if sign == 1 else 'strike'}: strikes {high}")
                    cheapest = math.inf
                    for strike, cost, worth in prices:
                        if worth > cheapest + slack:
                            raise ValueError(f"{where}: {strike} is dearer than a strike that is worth more")
                        cheapest = min(cheapest, cost)

    def midnight(self, day: date) -> str:
        return iso(datetime(day.year, day.month, day.day, tzinfo=self.zone))

    def from_day(self, start: date) -> list[dict]:
        return self.days[bisect.bisect_left(self.days, start, key=lambda row: row["day"]):]

    def described(self) -> dict:
        """get_stock_info: what the data gives, and what follows from the prices."""
        data, info, last, price = self.data, self.info, self.last, self.last["Close"]
        fields = {
            "symbol": self.symbol, "quoteType": data["type"], "longName": data["name"], "currency": data["currency"], "exchange": data["exchange"], "exchangeTimezoneName": data["timezone"],
            "exchangeTimezoneShortName": self.traded_at.tzname(), "gmtOffSetMilliseconds": int(self.traded_at.utcoffset().total_seconds() * 1000),
            **({"marketState": "CLOSED"} if data["type"] in MARKETS else {}),
            **{key: epoch(value) if key in DAYS else int(moment(value, self.zone).timestamp()) if key in MOMENTS else value for key, value in info.items()},
            "currentPrice": price, "regularMarketPrice": price, "regularMarketTime": int(self.traded_at.timestamp()),
            **dict.fromkeys(("open", "regularMarketOpen"), last["Open"]), **dict.fromkeys(("dayLow", "regularMarketDayLow"), last["Low"]),
            **dict.fromkeys(("dayHigh", "regularMarketDayHigh"), last["High"]), **dict.fromkeys(("volume", "regularMarketVolume"), last["Volume"]),
        }
        if len(self.days) > 1:
            before = self.days[-2]["Close"]
            fields |= {"previousClose": before, "regularMarketPreviousClose": before, "regularMarketChange": tidy(price - before), "regularMarketChangePercent": tidy((price - before) / before * 100)}
        year = months_before(self.today + timedelta(1), 12)
        if self.since <= year:
            rows = self.from_day(year)
            fields |= {"fiftyTwoWeekLow": min(row["Low"] for row in rows), "fiftyTwoWeekHigh": max(row["High"] for row in rows)} if rows else {}
        for key, count in (("fiftyDayAverage", 50), ("twoHundredDayAverage", 200)):
            if len(self.days) >= count or self.since == date.min:
                closes = [row["Close"] for row in self.days[-count:]]
                fields[key] = tidy(math.fsum(closes) / len(closes))
        quarter, volumes = months_before(self.last["day"], 3) + timedelta(1), [row["Volume"] for row in self.days]
        if len(volumes) >= 10 or self.since == date.min:
            fields |= dict.fromkeys(("averageVolume10days", "averageDailyVolume10Day"), sum(volumes[-10:]) // len(volumes[-10:]))
        if self.since <= quarter:
            recent = [row["Volume"] for row in self.from_day(quarter)]
            fields |= dict.fromkeys(("averageVolume", "averageDailyVolume3Month"), sum(recent) // len(recent))
        whole = price / 100 if data["currency"] in HUNDREDTHS else price
        if shares := info.get("sharesOutstanding", info.get("circulatingSupply")):
            fields["marketCap"] = round(whole * shares)
        for key, per_share in (("trailingPE", "trailingEps"), ("forwardPE", "forwardEps"), ("priceToBook", "bookValue")):
            if info.get(per_share, 0) > 0:
                fields[key] = tidy(whole / info[per_share])
        if info.get("dividendRate"):
            fields["dividendYield"] = round(info["dividendRate"] / whole * 100, 2)
        if self.dividends:
            day, paid = list(self.dividends.items())[-1]
            rate = tidy(math.fsum(amount for when, amount in self.dividends.items() if when >= year) * whole / price)
            fields |= {"lastDividendValue": tidy(paid * whole / price), "lastDividendDate": epoch(str(day)), "trailingAnnualDividendRate": rate, "trailingAnnualDividendYield": tidy(rate / (fields.get("previousClose", price) * whole / price))}
            fields.setdefault("exDividendDate", epoch(str(day)))
        if self.data.get("splits"):
            split = max(self.data["splits"], key=lambda row: row["date"])
            fields |= {"lastSplitFactor": f"{split['numerator']:g}:{split['denominator']:g}", "lastSplitDate": epoch(split["date"])}
        return fields

    def option(self, expires: str, kind: str, row: dict) -> dict:
        """An option with the columns that follow from it: its OCC symbol (BRKB260320C00500000) and the rest."""
        root, before, price = re.sub("[^A-Z0-9]", "", self.symbol), row["lastPrice"] - row["change"], self.last["Close"]
        full = row | {
            "contractSymbol": f"{root}{expires[2:].replace('-', '')}{kind[0].upper()}{round(Decimal(str(row['strike'])) * 1000):08}",
            "lastTradeDate": iso(moment(row["lastTradeDate"], self.zone)), "percentChange": tidy(row["change"] / before * 100) if before else 0.0,
            "inTheMoney": row["strike"] < price if kind == "calls" else row["strike"] > price, "contractSize": "REGULAR", "currency": self.data["currency"],
        }
        return {column: full[column] for column in COLUMNS}


class YahooFinance(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        json.dumps(self.state, allow_nan=False)  # a ValueError for NaN and Infinity
        self.quotes = {}
        for name, data in self.state["tickers"].items():
            try:
                self.quotes[name] = Quote(name, data, self.today)
            except ValueError as error:
                raise ValueError(f"{name}: {error}") from error
        for item in self.state.get("news", []):
            datetime.fromisoformat(item["published"])
            if item["published"] >= str(self.today) or not set(item["tickers"]) <= set(self.quotes):
                raise ValueError(f"news: published on or after the run's date, or of a symbol not in tickers: {item['title']}")

    def quote(self, ticker: str, what: str) -> Quote:
        if (found := self.quotes.get(symbol(ticker))) is None:
            raise ToolError(f"Error: getting {what} for {ticker}: no data found, symbol may be delisted. Use the symbol Yahoo Finance has for it, not the company's name: AAPL, 0700.HK with the exchange's suffix, EURUSD=X or JPY=X for a currency, BTC-USD, ^GSPC for an index", flagged=False)
        return found

    def get_historical_stock_prices(self, ticker: str, period: str, interval: str) -> str:
        quote = self.quote(ticker, "historical stock prices")
        failed, period, interval = f"Error: getting historical stock prices for {ticker}: ", period.strip().lower(), interval.strip().lower()
        if period not in PERIODS:
            raise ToolError(f"{failed}Period {period!r} is invalid, must be one of: {', '.join(PERIODS)}. For a range of dates, take a period that holds it", flagged=False)
        if interval not in INTERVALS:
            reason = "is not available here" if interval in NOT_KEPT else "is invalid"
            raise ToolError(f"{failed}Interval {interval!r} {reason}, use one of: {', '.join(INTERVALS)}", flagged=False)
        if period in ("1d", "5d"):
            if interval in ("1mo", "3mo"):
                raise ToolError(f"{failed}Period {period!r} holds no month, use the interval 1d or 1wk, or a period of 1mo or more", flagged=False)
            start = quote.days[-int(period[0]):][0]["day"]
            start = start if len(quote.days) >= int(period[0]) or quote.since == date.min else date.min
        else:
            start = date.min if period == "max" else self.today.replace(month=1, day=1) if period == "ytd" else months_before(self.today, MONTHS[period])
        if interval in ("1mo", "3mo") and start.day > 1:
            start = months_before(start.replace(day=1), -1)
        if start < quote.since:
            raise ToolError(f"{failed}there are daily prices from {quote.since} only, and this needs {'all before it too' if start == date.min else f'them from {start}'}. Use a shorter period", flagged=False)
        weeks_from, last_month = (start, 1) if period == "ytd" else (None, self.today.month)
        bars = []
        for begins, group in groupby(quote.from_day(start), key=lambda row: bar_start(row["day"], interval, weeks_from, last_month)):
            days = list(group)
            split = math.prod(quote.splits.get(row["day"], 1) for row in days)
            bars.append({
                "Date": quote.midnight(begins), "Open": tidy(days[0]["Open"]), "High": tidy(max(row["High"] for row in days)), "Low": tidy(min(row["Low"] for row in days)),
                "Close": tidy(days[-1]["Close"]), "Adj Close": tidy(days[-1]["Adj Close"]), "Volume": sum(row["Volume"] for row in days),
                "Dividends": tidy(math.fsum(quote.dividends.get(row["day"], 0) for row in days)), "Stock Splits": tidy(split) if split != 1 else 0.0,
            })
        return compact(bars)

    def get_stock_info(self, ticker: str) -> str:
        return json.dumps(self.quote(ticker, "stock information").described(), ensure_ascii=False)

    def get_yahoo_finance_news(self, ticker: str) -> str:
        quote = self.quote(ticker, "news")
        found = sorted((item for item in self.state.get("news", []) if quote.symbol in item["tickers"]), key=lambda item: item["published"], reverse=True)
        texts = [f"Title: {item['title']}\nSummary: {item['summary']}\nDescription: {item.get('description', '')}\nURL: {item['url']}" for item in found[:10]]
        return "\n\n".join(texts) or f"No news found for ticker {ticker}."

    def get_stock_actions(self, ticker: str) -> str:
        quote = self.quote(ticker, "stock actions")
        columns = {name: events for name, events in (("Dividends", quote.dividends), ("Stock Splits", quote.splits)) if events}
        return compact([{"Date": quote.midnight(day)} | {name: tidy(events.get(day, 0)) for name, events in columns.items()} for day in sorted({*quote.dividends, *quote.splits})])

    def get_financial_statement(self, ticker: str, financial_type: str) -> str:
        quote = self.quote(ticker, "financial statement")
        if financial_type not in STATEMENTS:
            raise ToolError(f"Error: invalid financial type {financial_type}. Please use one of the following: {', '.join(STATEMENTS)}.", flagged=False)
        found = sorted(quote.data.get("statements", {}).get(financial_type, []), key=lambda row: row["date"], reverse=True)
        lines = dict.fromkeys(name for row in found for name in row if name != "date")
        return json.dumps([{"date": row["date"]} | {name: row.get(name) for name in lines} for row in found]) if found else f"No financial statement data found for ticker {ticker}."

    def get_holder_info(self, ticker: str, holder_type: str) -> str:
        quote = self.quote(ticker, "holder info")
        if holder_type not in HOLDERS:
            raise ToolError(f"Error: invalid holder type {holder_type}. Please use one of the following: {', '.join(HOLDERS)}.", flagged=False)
        if not (found := quote.data.get("holders", {}).get(holder_type)):
            return "[]"
        if holder_type == "major_holders":
            return compact([{"metric": metric, "Value": float(value)} for metric, value in found.items()])
        if holder_type == "insider_purchases":
            return compact([{f"Insider Purchases Last {found['period']}": name, "Shares": found["Shares"][name], "Trans": found["Trans"].get(name)} for name in BOUGHT])
        order = {"insider_transactions": "Start Date", "insider_roster_holders": "Latest Transaction Date"}.get(holder_type, "Shares")
        # The server asks pandas for ISO dates of every kind of holder but the institutional, whose are in milliseconds.
        when = (lambda day: epoch(day) * 1000) if holder_type == "institutional_holders" else (lambda day: iso(datetime.fromisoformat(day)))
        columns = dict.fromkeys(name for row in found for name in row)
        return compact([{name: when(row[name]) if "Date" in name and name in row else row.get(name) for name in columns} for row in sorted(found, key=lambda row: row[order], reverse=True)])

    def get_option_expiration_dates(self, ticker: str) -> str:
        quote = self.quote(ticker, "option expiration dates")
        return json.dumps(sorted(quote.data.get("options", {}))) if quote.data.get("options") else f"No options expiration dates found for ticker {ticker}."

    def get_option_chain(self, ticker: str, expiration_date: str, option_type: str, strike_window_pct: float | None, fields: list[str] | None) -> str:
        quote = self.quote(ticker, "option chain")
        if (chain := quote.data.get("options", {}).get(expiration_date)) is None:
            raise ToolError(f"Error: No options available for the date {expiration_date}. You can use `get_option_expiration_dates` to get the available expiration dates.", flagged=False)
        if option_type not in chain:
            raise ToolError("Error: Invalid option type. Please use 'calls' or 'puts'.", flagged=False)
        found = [quote.option(expiration_date, option_type, row) for row in sorted(chain[option_type], key=lambda row: row["strike"])]
        if strike_window_pct is not None:
            if not 0 < strike_window_pct < math.inf:
                raise ToolError("Error: strike_window_pct must be a fraction above 0, such as 0.15 for strikes from 85% to 115% of the current price. Omit it for every strike.", flagged=False)
            price, window = Decimal(str(quote.last["Close"])), Decimal(str(strike_window_pct))
            found = [row for row in found if abs(Decimal(str(row["strike"])) - price) <= price * window] or found
        if fields and set(fields) <= set(COLUMNS):
            found = [{name: value for name, value in row.items() if name in {"strike", *fields}} for row in found]
        return compact(found)

    def get_recommendations(self, ticker: str, recommendation_type: str, months_back: int) -> str:
        quote = self.quote(ticker, "recommendations")
        if recommendation_type == "recommendations":
            return compact(sorted(quote.data.get("recommendations", []), key=lambda row: row["period"][-2]))
        if recommendation_type != "upgrades_downgrades":
            raise ToolError(f"Error: invalid recommendation type {recommendation_type}. Please use one of the following: recommendations, upgrades_downgrades.", flagged=False)
        if months_back < 1:
            raise ToolError("Error: months_back must be 1 or more.", flagged=False)
        cutoff, latest = str(months_before(self.today, months_back)), {}
        for row in sorted(quote.data.get("upgrades_downgrades", []), key=lambda row: row["GradeDate"], reverse=True):
            if row["GradeDate"] >= cutoff:
                latest.setdefault(row["Firm"], row | {"GradeDate": iso(datetime.fromisoformat(row["GradeDate"]))})
        columns = dict.fromkeys(name for row in latest.values() for name in row)
        return compact([{name: row.get(name) for name in columns} for row in latest.values()])
