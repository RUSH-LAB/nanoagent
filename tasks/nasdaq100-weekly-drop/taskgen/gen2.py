"""Generates the synthetic starting files of tasks/nasdaq100-weekly-drop/use-cases/files/NNN/ (seeded, reproducible)."""

import csv
import json
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

TASK = Path(__file__).resolve().parents[1]

COMPANIES = {
    "AAPL": "Apple Inc.", "ABNB": "Airbnb, Inc.", "ADBE": "Adobe Inc.", "ADI": "Analog Devices, Inc.", "ADP": "Automatic Data Processing, Inc.",
    "ADSK": "Autodesk, Inc.", "AEP": "American Electric Power Company, Inc.", "AMAT": "Applied Materials, Inc.", "AMD": "Advanced Micro Devices, Inc.",
    "AMGN": "Amgen Inc.", "AMZN": "Amazon.com, Inc.", "APP": "AppLovin Corporation", "ARM": "Arm Holdings plc", "ASML": "ASML Holding N.V.",
    "AVGO": "Broadcom Inc.", "AXON": "Axon Enterprise, Inc.", "AZN": "AstraZeneca PLC", "BIIB": "Biogen Inc.", "BKNG": "Booking Holdings Inc.",
    "BKR": "Baker Hughes Company", "CCEP": "Coca-Cola Europacific Partners PLC", "CDNS": "Cadence Design Systems, Inc.", "CDW": "CDW Corporation",
    "CEG": "Constellation Energy Corporation", "CHTR": "Charter Communications, Inc.", "CMCSA": "Comcast Corporation", "COST": "Costco Wholesale Corporation",
    "CPRT": "Copart, Inc.", "CRWD": "CrowdStrike Holdings, Inc.", "CSCO": "Cisco Systems, Inc.", "CSGP": "CoStar Group, Inc.", "CSX": "CSX Corporation",
    "CTAS": "Cintas Corporation", "CTSH": "Cognizant Technology Solutions Corporation", "DASH": "DoorDash, Inc.", "DDOG": "Datadog, Inc.",
    "DXCM": "DexCom, Inc.", "EA": "Electronic Arts Inc.", "EXC": "Exelon Corporation", "FANG": "Diamondback Energy, Inc.", "FAST": "Fastenal Company",
    "FTNT": "Fortinet, Inc.", "GEHC": "GE HealthCare Technologies Inc.", "GFS": "GlobalFoundries Inc.", "GILD": "Gilead Sciences, Inc.",
    "GOOG": "Alphabet Inc. Class C", "GOOGL": "Alphabet Inc. Class A", "HON": "Honeywell International Inc.", "IDXX": "IDEXX Laboratories, Inc.",
    "INTC": "Intel Corporation", "INTU": "Intuit Inc.", "ISRG": "Intuitive Surgical, Inc.", "KDP": "Keurig Dr Pepper Inc.", "KHC": "The Kraft Heinz Company",
    "KLAC": "KLA Corporation", "LIN": "Linde plc", "LRCX": "Lam Research Corporation", "LULU": "Lululemon Athletica Inc.", "MAR": "Marriott International, Inc.",
    "MCHP": "Microchip Technology Incorporated", "MDB": "MongoDB, Inc.", "MDLZ": "Mondelez International, Inc.", "MELI": "MercadoLibre, Inc.",
    "META": "Meta Platforms, Inc.", "MNST": "Monster Beverage Corporation", "MRVL": "Marvell Technology, Inc.", "MSFT": "Microsoft Corporation",
    "MSTR": "Strategy Inc", "MU": "Micron Technology, Inc.", "NFLX": "Netflix, Inc.", "NVDA": "NVIDIA Corporation", "NXPI": "NXP Semiconductors N.V.",
    "ODFL": "Old Dominion Freight Line, Inc.", "ON": "ON Semiconductor Corporation", "ORLY": "O'Reilly Automotive, Inc.", "PANW": "Palo Alto Networks, Inc.",
    "PAYX": "Paychex, Inc.", "PCAR": "PACCAR Inc", "PDD": "PDD Holdings Inc.", "PEP": "PepsiCo, Inc.", "PLTR": "Palantir Technologies Inc.",
    "PYPL": "PayPal Holdings, Inc.", "QCOM": "QUALCOMM Incorporated", "REGN": "Regeneron Pharmaceuticals, Inc.", "ROP": "Roper Technologies, Inc.",
    "ROST": "Ross Stores, Inc.", "SBUX": "Starbucks Corporation", "SHOP": "Shopify Inc.", "SNPS": "Synopsys, Inc.", "TEAM": "Atlassian Corporation",
    "TMUS": "T-Mobile US, Inc.", "TRI": "Thomson Reuters Corporation", "TSLA": "Tesla, Inc.", "TTD": "The Trade Desk, Inc.", "TTWO": "Take-Two Interactive Software, Inc.",
    "TXN": "Texas Instruments Incorporated", "VRSK": "Verisk Analytics, Inc.", "VRTX": "Vertex Pharmaceuticals Incorporated", "WBD": "Warner Bros. Discovery, Inc.",
    "WDAY": "Workday, Inc.", "XEL": "Xcel Energy Inc.", "ZS": "Zscaler, Inc.",
}
OUTSIDERS = {
    "WDC": "Western Digital Corporation", "STX": "Seagate Technology Holdings plc", "ALNY": "Alnylam Pharmaceuticals, Inc.", "MPWR": "Monolithic Power Systems, Inc.",
    "TER": "Teradyne, Inc.", "EBAY": "eBay Inc.", "ZM": "Zoom Communications, Inc.", "SMCI": "Super Micro Computer, Inc.", "DOCU": "Docusign, Inc.",
    "OKTA": "Okta, Inc.", "ILMN": "Illumina, Inc.", "ALGN": "Align Technology, Inc.", "INSM": "Insmed Incorporated", "NTAP": "NetApp, Inc.",
}
HOLIDAYS = {"2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25"}
EARLY = {"2026-11-27", "2026-12-24"}


def sessions_between(first, last):
    out, day = [], date.fromisoformat(first)
    while day <= date.fromisoformat(last):
        text = day.isoformat()
        if day.weekday() < 5 and text not in HOLIDAYS:
            out.append((text, "09:30", "13:00" if text in EARLY else "16:00"))
        day += timedelta(days=1)
    return out


def dt(text):
    return datetime.strptime(text if text.count(":") == 2 else text + ":00", "%Y-%m-%d %H:%M:%S")


class Case:
    def __init__(self, name, moment, first, last, as_of, seed, members, start, end):
        self.name, self.moment, self.as_of = name, dt(moment), as_of
        self.rng = random.Random(seed)
        self.calendar = sessions_between(first, last)
        self.dates = [d for d, _, _ in self.calendar]
        self.members = members
        self.start, self.end = start, end
        self.symbols = list(members)  # every symbol with trades (current names)
        self.closes = {}   # symbol -> {date: cents} economic (split-adjusted to post-last-split basis? no: raw)
        self.extra = []    # (time, symbol, cents) extra extended-hours trades
        self.halts = set()  # (symbol, date)
        self.actions = []  # (date, symbol, action, value)
        self.changes = []  # (effective, action, symbol, company)
        self.raw_symbol = {}  # current symbol -> [(first date, symbol)] trade names
        self.notices = []  # (published, text, fact)
        self.busts = []  # (reported, symbol, day, true cents, action)
        self.jumps = {}  # symbol -> {day: factor on the previous close}
        self.company = {}

    def walk(self, symbol, change, base=None):
        """Raw closes for every session: a random walk whose start->end change is change (fraction)."""
        rng = self.rng
        price = base or rng.uniform(25, 900)
        values = []
        for _ in self.dates:
            price *= math.exp(rng.gauss(0, 0.012))
            values.append(price)
        s, e = self.dates.index(self.start), self.dates.index(self.end)
        fix = (1 + change) / (values[e] / values[s])
        for k in range(len(values)):
            if k > s:
                values[k] *= fix ** (min(k - s, e - s) / (e - s))
        cents = {d: round(v * 100) for d, v in zip(self.dates, values)}
        cents[self.end] = round(cents[self.start] * (1 + change))
        self.closes[symbol] = cents

    def exact(self, symbol, start_cents, end_cents):
        self.walk(symbol, end_cents / start_cents - 1)
        scale = start_cents / self.closes[symbol][self.start]
        self.closes[symbol] = {d: round(c * scale) for d, c in self.closes[symbol].items()}
        self.closes[symbol][self.start] = start_cents
        self.closes[symbol][self.end] = end_cents

    def set_close(self, symbol, day, cents):
        self.closes[symbol][day] = cents

    def split(self, symbol, day, new, old):
        """Raw prices from day on are multiplied by old/new."""
        self.scale(symbol, day, old / new)

    def scale(self, symbol, day, factor):
        for d in self.dates:
            if d >= day:
                self.closes[symbol][d] = round(self.closes[symbol][d] * factor)
        self.jumps.setdefault(symbol, {})[day] = self.jumps.get(symbol, {}).get(day, 1) * factor

    def trade_name(self, symbol, day):
        name = symbol
        for first, old in self.raw_symbol.get(symbol, []):
            if day < first:
                name = old
        return name

    def notice(self, published, text, fact):
        self.notices.append((published, text, {"published": published, **fact}))

    def ndx(self, published, add, remove, effective, index="Nasdaq-100", reason="", when="open", wording=0, name_only=False):
        names = {**COMPANIES, **OUTSIDERS, **self.company}
        code = {"Nasdaq-100": "NDX", "Nasdaq Q-50": "NXTQ", "Nasdaq Next Generation 100": "NGX", "Nasdaq Biotechnology": "NBI"}[index]
        moment = f"prior to market open on {words(effective)}" if when == "open" else f"after the close of trading on {words(effective)}"
        gone = names[remove] if name_only else f"{names[remove]} (Nasdaq: {remove})"
        if wording == 0:
            text = (f"{names[add]} to Join the {index} Index\n\n"
                    f"Nasdaq announced today that {names[add]} (Nasdaq: {add}) will become a component of the {index} Index ({code}) "
                    f"{moment}. {names[add]} will replace {gone} in the {index} Index{reason}.")
        elif wording == 1:
            text = (f"{names[remove]} to Be Removed from the {index} Index\n\n"
                    f"Nasdaq announced today that {gone} will be removed from the {index} Index ({code}) {moment}{reason}. "
                    f"{names[add]} (Nasdaq: {add}) will replace it in the index at that time.")
        else:
            text = (f"Change to the {index} Index\n\n"
                    f"{moment[0].upper() + moment[1:]}, {names[add]} (Nasdaq: {add}) will be added to the {index} Index ({code}), "
                    f"and {gone} will be deleted from it{reason}.")
        self.notice(published, text, {"kind": "index", "index": index, "add": add, "remove": remove, "effective": effective, "when": when})

    def revise(self, published, add, remove, effective, was):
        names = {**COMPANIES, **OUTSIDERS}
        text = (f"Update: Effective Date Changed for {names[add]} Addition to the Nasdaq-100 Index\n\n"
                f"Nasdaq today announced that the effective date of the previously announced addition of {names[add]} (Nasdaq: {add}) "
                f"to the Nasdaq-100 Index (NDX), replacing {names[remove]} (Nasdaq: {remove}), has been changed. {names[add]} will now "
                f"become a component of the Nasdaq-100 Index prior to market open on {words(effective)}, instead of {words(was)} as previously announced.")
        self.notice(published, text, {"kind": "index", "index": "Nasdaq-100", "add": add, "remove": remove, "effective": effective, "when": "open"})

    def split_notice(self, published, symbol, phrase, n, m, record=None, payable=None, trading=None):
        """A split; its price effect starts at its ex-date (the trading date given, else the first session after payable)."""
        company = self.name_of(symbol)
        new, old = {"for": (n, m), "additional": (n + m, m), "stock_dividend": (100 + n, 100)}[phrase]
        ex = trading or min(d for d in self.dates if d > payable)
        self.split(self.current(symbol), ex, new, old)
        if trading and not payable:
            text = (f"{company} Announces {NUM[n].capitalize()}-for-{NUM[m].capitalize()} Reverse Stock Split\n\n"
                    f"{company} (Nasdaq: {symbol}) today announced a {n}-for-{m} reverse stock split of its common stock: every {NUM[m]} shares "
                    f"will be combined into {NUM[n]} share. The reverse stock split will become effective at 12:01 a.m. Eastern Time on "
                    f"{words(trading)}, and the common stock will begin trading on a split-adjusted basis at market open that day.")
        else:
            if phrase == "for":
                what, receive = f"a {n}-for-{m} forward stock split", f"{NUM[n - m]} additional share{'s' if n - m > 1 else ''} for each {'share' if m == 1 else NUM[m] + ' shares'} held"
            elif phrase == "additional":
                what, receive = "a forward stock split of its common stock", f"{NUM[n]} additional share{'s' if n > 1 else ''} for each {'share' if m == 1 else NUM[m] + ' shares'} held"
            else:
                what, receive = f"a {n}% stock dividend on its common stock", f"{n}% more shares"
            text = (f"{company} Announces Stock Split\n\n{company} (Nasdaq: {symbol}) today announced that its Board of Directors approved {what}. "
                    f"Shareholders of record as of the close of business on {words(record)} will receive {receive}, distributed after the close "
                    f"of trading on {words(payable)}.")
            if trading:
                text += f" Trading is expected to begin on a split-adjusted basis on {words(trading)}."
        self.notice(published, text, {"kind": "split", "symbol": symbol, "phrase": phrase, "n": n, "m": m, "record": record, "payable": payable, "trading": trading})

    def spinoff(self, published, symbol, ex, factor, newco):
        """A spin-off: raw prices from ex on are multiplied by factor, which the notice gives for index purposes."""
        self.scale(self.current(symbol), ex, factor)
        company = self.name_of(symbol)
        text = (f"{company} Completes Spin-Off of {newco}\n\n{company} (Nasdaq: {symbol}) announced the distribution of all shares of {newco} "
                f"to its shareholders of record. {company} common stock will begin trading ex-distribution at market open on {words(ex)}. "
                f"{newco} will not be added to the Nasdaq-100 Index. For index purposes, Nasdaq will multiply {company}'s last closing price "
                f"before the ex-distribution date by a price adjustment factor of {factor:.4f}.")
        self.notice(published, text, {"kind": "spinoff", "symbol": symbol, "ex": ex, "factor": f"{factor:.4f}"})

    def withdraw(self, published, add, remove):
        names = {**COMPANIES, **OUTSIDERS}
        text = (f"Update: {names[add]} Will Not Join the Nasdaq-100 Index\n\nNasdaq today announced that the previously announced addition of "
                f"{names[add]} (Nasdaq: {add}) to the Nasdaq-100 Index (NDX), replacing {names[remove]} (Nasdaq: {remove}), will not take place. "
                f"{names[remove]} will remain a component of the Nasdaq-100 Index.")
        self.notice(published, text, {"kind": "withdrawn", "add": add, "remove": remove})

    def bust(self, reported, symbol, day, decoy_change, action):
        """The close print of day is reported at a decoy price (decoy_change from the start close); a correction
        cancels it (the true close is then a trade 79 seconds before the close) or corrects it to the true close."""
        true = self.closes[symbol][day]
        self.closes[symbol][day] = round(self.closes[symbol][self.start] * (1 + decoy_change)) if day != self.start else round(self.closes[symbol][self.end] / (1 + decoy_change))
        if action == "cancel":
            close = [c for d, _, c in self.calendar if d == day][0]
            self.extra.append(((dt(f"{day} {close}") - timedelta(seconds=79)).strftime("%Y-%m-%d %H:%M:%S"), symbol, true))
        self.busts.append((reported, symbol, day, true, action))

    def name_of(self, symbol):
        return COMPANIES.get(symbol) or OUTSIDERS.get(symbol) or self.company[symbol]

    def current(self, symbol):
        """The key a stock's prices are under: its latest symbol, from any symbol it ever had."""
        return next((cur for cur, names in self.raw_symbol.items() if symbol in [o for _, o in names]), symbol)

    def rename(self, published, old, new, date):
        history = self.raw_symbol.pop(old, [])
        self.raw_symbol[new] = sorted(history + [(date, old)], reverse=True)
        self.company[new] = self.name_of(old)
        self.symbols[self.symbols.index(old)] = new
        if old in self.closes:
            self.closes[new] = self.closes.pop(old)
        if old in self.jumps:
            self.jumps[new] = self.jumps.pop(old)
        text = (f"{self.name_of(old)} to Change Ticker Symbol to \"{new}\"\n\n{self.name_of(old)} (Nasdaq: {old}) today announced that its common stock "
                f"will begin trading under the new ticker symbol \"{new}\" at market open on {words(date)}. Its shares currently trade under \"{old}\". "
                f"The company's CUSIP number will not change, and no action is required by shareholders.")
        self.notice(published, text, {"kind": "rename", "symbol": old, "new": new, "date": date})

    def dividend(self, published, symbol, amount, record, ex, payable, special=False):
        kind = "a special one-time cash dividend" if special else "a quarterly cash dividend"
        text = (f"{self.name_of(symbol)} Declares {'Special' if special else 'Quarterly'} Cash Dividend\n\n{self.name_of(symbol)} (Nasdaq: {symbol}) today declared "
                f"{kind} of ${amount} per share, payable on {words(payable)} to shareholders of record as of {words(record)}. The ex-dividend date is {words(ex)}.")
        self.notice(published, text, {"kind": "dividend", "symbol": symbol, "amount": amount, "ex": ex})

    def earnings(self, published, symbol, day):
        text = (f"{self.name_of(symbol)} to Report Quarterly Results\n\n{self.name_of(symbol)} (Nasdaq: {symbol}) will report its quarterly financial results "
                f"after the market closes on {words(day)} and host a conference call for investors at 5:00 p.m. Eastern Time.")
        self.notice(published, text, {"kind": "other"})

    def write(self):
        rng = self.rng
        folder = TASK / "use-cases/files" / self.name
        folder.mkdir(parents=True, exist_ok=True)
        for stale in ("index_changes.csv", "corporate_actions.csv"):
            (folder / stale).unlink(missing_ok=True)
        trades = []
        for symbol in self.symbols:
            closes = self.closes[symbol]
            prev = None
            for d, opens, close in self.calendar:
                c = closes[d]
                name = self.trade_name(symbol, d)
                o = round((prev * self.jumps.get(symbol, {}).get(d, 1) if prev is not None else c) * (1 + rng.gauss(0, 0.004)))
                day_trades = [(dt(f"{d} {opens}"), o)]
                lo, hi = dt(f"{d} {opens}"), dt(f"{d} {close}")
                span = int((hi - lo).total_seconds())
                for k in sorted(rng.sample(range(60, span - 60), 4)):
                    w = k / span
                    day_trades.append((lo + timedelta(seconds=k), round((o * (1 - w) + c * w) * (1 + rng.gauss(0, 0.003)))))
                day_trades.append((hi, c))
                pre = [(dt(f"{d} 04:00") + timedelta(seconds=rng.randrange(0, 5 * 3600 + 29 * 60)), round(o * (1 + rng.gauss(0, 0.004)))) for _ in range(rng.choice([1, 2]))]
                post = [(hi + timedelta(seconds=rng.randrange(60, int((dt(f"{d} 20:00") - hi).total_seconds()))), round(c * (1 + rng.gauss(0, 0.004)))) for _ in range(rng.choice([1, 2, 3]))]
                if (symbol, d) in self.halts:
                    day_trades, post = [], []
                for when, cents in sorted(pre) + day_trades + sorted(post):
                    if when <= self.moment:
                        trades.append((when, name, cents))
                prev = c
        for when, symbol, cents in self.extra:
            assert dt(when) <= self.moment
            trades.append((dt(when), self.trade_name(symbol, when[:10]), cents))
        trades.sort(key=lambda t: (t[0], t[1]))
        with (folder / "trades.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time", "symbol", "price"])
            for when, name, cents in trades:
                w.writerow([when.strftime("%Y-%m-%d %H:%M:%S"), name, f"{cents / 100:.2f}"])
        fixes = []
        for reported, symbol, day, true, action in self.busts:
            close = [c for d, _, c in self.calendar if d == day][0]
            when = dt(f"{day} {close}")
            [hit] = [t for t in trades if t[0] == when and t[1] == self.trade_name(symbol, day)]
            fixes.append((reported, hit[1], when.strftime("%Y-%m-%d %H:%M:%S"), f"{hit[2] / 100:.2f}", action, "" if action == "cancel" else f"{true / 100:.2f}"))
        sessions = {d: (dt(f"{d} {o}"), dt(f"{d} {c}")) for d, o, c in self.calendar}
        inner = [t for t in trades if t[0].strftime("%Y-%m-%d") in sessions and sessions[t[0].strftime("%Y-%m-%d")][0] < t[0] < sessions[t[0].strftime("%Y-%m-%d")][1] - timedelta(seconds=79)]
        for when, name, cents in rng.sample(inner, 24):
            reported = when + timedelta(minutes=rng.randrange(3, 40))
            if reported > self.moment:
                continue
            action = rng.choice(["cancel", "correct"])
            fixes.append((reported.strftime("%Y-%m-%d %H:%M"), name, when.strftime("%Y-%m-%d %H:%M:%S"), f"{cents / 100:.2f}", action, "" if action == "cancel" else f"{cents * (1 + rng.choice([-1, 1]) * rng.uniform(0.01, 0.03)) / 100:.2f}"))
        assert all(dt(f[0]) <= self.moment for f in fixes)
        with (folder / "trade_corrections.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["reported", "symbol", "trade_time", "trade_price", "action", "corrected_price"])
            w.writerows(sorted(fixes))
        with (folder / "calendar.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "open", "close"])
            w.writerows(self.calendar)
        names = {**COMPANIES, **OUTSIDERS}
        snapshot = {"as_of": self.as_of, "members": [{"symbol": s, "company": names[s]} for s in sorted(self.members)]}
        (folder / "constituents.json").write_text(json.dumps(snapshot, indent=2) + "\n")
        self.notices.sort(key=lambda n: n[0])
        assert all(dt(p) <= self.moment for p, _, _ in self.notices)
        (folder / "notices.txt").write_text("\n\n".join(f"Published: {p} ET\n{text}\n" + "-" * 72 for p, text, _ in self.notices) + "\n")
        facts = ",\n".join("    " + json.dumps(f) for _, _, f in self.notices).replace("null", "None")
        (TASK / f"verifiers/verifier_{self.name}.py").write_text(f'''"""Use case {self.name} of nasdaq100-weekly-drop: the moment is {self.moment:%Y-%m-%d %H:%M}, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/{self.name}/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
{facts},
]
EXPECTED = weekly_drops("{self.name}", "{self.moment:%Y-%m-%d %H:%M}", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
''')


NUM = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 8: "eight", 10: "ten", 20: "twenty"}


def words(day):
    return date.fromisoformat(day).strftime("%A, %B %-d, %Y")


def generic(case, symbols, drops):
    """Random changes outside -5.8..-4.2, with `drops` symbols clearly down."""
    rng = case.rng
    down = set(rng.sample(symbols, drops))
    for s in symbols:
        if s in down:
            c = rng.uniform(-0.15, -0.058)
        else:
            while True:
                c = rng.gauss(0.004, 0.025)
                if c > -0.042:
                    break
        case.walk(s, c)


def fill(case, planted, exact):
    """Generic walks for every symbol not planted, then the planted changes, then the exact borderline pairs."""
    case.used = set(planted) | set(exact)
    generic(case, [s for s in case.symbols if s not in planted and s not in exact], 8)
    for s, c in planted.items():
        case.walk(s, c)
    for s, (a, b) in exact.items():
        case.exact(s, a, b)


def case_001():
    members = [s for s in COMPANIES if s != "KHC"]
    case = Case("001", "2026-10-17 09:00", "2026-09-28", "2026-10-23", "2026-10-02 20:00", 101, members, "2026-10-09", "2026-10-16")
    case.symbols += ["WDC", "STX", "INSM", "ALGN", "EBAY"]
    planted = {"WDC": -0.068, "CSGP": -0.091, "STX": -0.075, "BIIB": -0.062, "INSM": -0.083, "ODFL": -0.054, "PAYX": -0.042,
               "LULU": 0.018, "TTD": -0.071, "CDW": 0.004, "ADBE": -0.061, "CSCO": -0.03, "ALGN": -0.08, "ROST": -0.066,
               "EBAY": -0.069, "VRTX": -0.072, "HON": 0.006}
    fill(case, planted, {"FAST": (50000, 47502), "VRSK": (50000, 47503), "EXC": (24000, 22800), "KDP": (6000, 5682)})
    case.extra.append(("2026-10-16 19:12:44", "ODFL", round(case.closes["ODFL"][case.start] * 0.954)))
    case.extra.append(("2026-10-16 18:47:03", "PAYX", round(case.closes["PAYX"][case.start] * 0.947)))
    case.earnings("2026-09-29 08:00", "NFLX", "2026-10-15")
    case.split_notice("2026-09-30 16:30", "LULU", "additional", 2, 1, record="2026-10-02", payable="2026-10-09")
    case.dividend("2026-10-01 16:05", "AAPL", "0.27", "2026-10-13", "2026-10-13", "2026-11-12")
    case.split_notice("2026-10-01 17:00", "CDW", "for", 1, 3, trading="2026-10-09")
    case.ndx("2026-10-05 20:00", "WDC", "CSGP", "2026-10-12", reason=" as a result of its pending acquisition")
    case.ndx("2026-10-05 20:05", "INSM", "NTAP", "2026-10-12", index="Nasdaq Q-50")
    case.ndx("2026-10-06 18:00", "STX", "BIIB", "2026-10-19", reason=" after it no longer met the index's eligibility criteria")
    case.dividend("2026-10-07 16:15", "KDP", "3.00", "2026-10-14", "2026-10-14", "2026-10-28", special=True)
    case.split_notice("2026-10-07 16:30", "TTD", "for", 2, 1, record="2026-10-08", payable="2026-10-13", trading="2026-10-14")
    case.earnings("2026-10-08 08:00", "TSLA", "2026-10-21")
    case.ndx("2026-10-06 20:30", "ALGN", "ROST", "2026-10-14", reason=" as a result of its pending acquisition")
    case.withdraw("2026-10-09 18:00", "ALGN", "ROST")
    case.bust("2026-10-16 16:45", "ADBE", "2026-10-16", -0.042, "cancel")
    case.bust("2026-10-16 17:10", "CSCO", "2026-10-16", -0.057, "correct")
    case.ndx("2026-10-09 20:00", "EBAY", "VRTX", "2026-10-16", when="close", wording=1, name_only=True, reason=" as a result of its pending acquisition")
    case.spinoff("2026-10-08 17:30", "HON", "2026-10-13", 0.8420, "Honeywell Aerospace Inc.")
    return case


def case_002():
    members = [s for s in COMPANIES if s not in ("ON", "TRI", "MSTR")]
    case = Case("002", "2026-11-27 14:00", "2026-11-09", "2026-12-04", "2026-11-13 20:00", 202, members, "2026-11-19", "2026-11-27")
    case.symbols += ["ALNY", "DOCU", "SMCI", "OKTA", "TER"]
    planted = {"ALNY": -0.082, "SBUX": -0.064, "DOCU": -0.071, "KDP": -0.066, "SMCI": -0.097, "MNST": -0.055, "CTAS": -0.06,
               "ROST": -0.045, "NXPI": -0.02, "PANW": -0.064, "OKTA": -0.09, "DXCM": -0.062, "TER": -0.071, "ODFL": -0.068}
    fill(case, planted, {"FTNT": (9000, 8550), "XEL": (70000, 66503), "MAR": (25000, 23752)})
    case.extra.append(("2026-11-27 13:41:20", "MNST", round(case.closes["MNST"][case.start] * 0.956)))
    case.set_close("CTAS", "2026-11-25", round(case.closes["CTAS"][case.start] * 0.96))
    case.set_close("ROST", "2026-11-20", round(case.closes["ROST"][case.end] / 0.942))
    case.split_notice("2026-11-05 16:10", "NXPI", "additional", 3, 1, record="2026-11-12", payable="2026-11-19")
    case.ndx("2026-11-13 21:00", "DOCU", "KDP", "2026-12-21", reason=" as part of the annual reconstitution")
    case.ndx("2026-11-16 20:00", "ALNY", "SBUX", "2026-11-23", reason=" as a result of its pending acquisition")
    case.set_close("ALNY", "2026-11-20", round(case.closes["ALNY"][case.end] / 0.970))
    case.dividend("2026-11-17 16:05", "CSCO", "0.41", "2026-11-24", "2026-11-24", "2026-12-15")
    case.ndx("2026-11-18 20:00", "SMCI", "ZM", "2026-11-23", index="Nasdaq Next Generation 100")
    case.earnings("2026-11-19 08:30", "NVDA", "2026-11-24")
    case.ndx("2026-11-10 20:00", "OKTA", "DXCM", "2026-12-07", reason=" after it no longer met the index's eligibility criteria")
    case.revise("2026-11-17 19:00", "OKTA", "DXCM", "2026-11-24", "2026-12-07")
    case.revise("2026-11-20 19:30", "OKTA", "DXCM", "2026-12-14", "2026-11-24")
    case.bust("2026-11-19 16:30", "PANW", "2026-11-19", -0.045, "cancel")
    case.ndx("2026-11-20 20:00", "TER", "ODFL", "2026-11-27", when="close", wording=2, reason=" after it no longer met the index's eligibility criteria")
    return case


def case_003():
    members = [s for s in COMPANIES if s not in ("TEAM", "GFS")]
    case = Case("003", "2026-12-03 10:00", "2026-11-16", "2026-12-11", "2026-11-20 20:00", 303, members, "2026-11-25", "2026-12-02")
    case.symbols += ["MPWR", "NTAP"]
    case.rename("2026-11-23 16:30", "PYPL", "PAYP", "2026-11-30")
    planted = {"MPWR": -0.059, "WBD": -0.07, "NTAP": -0.072, "MAR": -0.06, "PAYP": -0.077, "AEP": -0.052, "GILD": -0.046,
               "IDXX": -0.057, "DXCM": -0.063, "ZS": -0.061, "GOOGL": -0.058, "GEHC": -0.06}
    fill(case, planted, {"PEP": (15000, 14250), "ADP": (30000, 28501), "CSX": (3500, 3326)})
    case.extra.append(("2026-12-03 09:47:31", "AEP", round(case.closes["AEP"][case.start] * 0.961)))
    case.set_close("GILD", "2026-11-24", round(case.closes["GILD"][case.end] / 0.941))
    case.set_close("IDXX", "2026-11-27", round(case.closes["IDXX"][case.end] / 0.959))
    case.halts.add(("DXCM", "2026-12-02"))
    case.set_close("DXCM", "2026-12-01", round(case.closes["DXCM"][case.start] * 0.937))
    case.closes["DXCM"]["2026-12-02"] = case.closes["DXCM"]["2026-12-01"]
    case.extra.append(("2026-12-02 07:12:09", "DXCM", round(case.closes["DXCM"][case.start] * 0.96)))
    case.set_close("MPWR", "2026-11-27", round(case.closes["MPWR"][case.end] / 0.975))
    case.set_close("NTAP", "2026-11-30", round(case.closes["NTAP"][case.end] / 0.936))
    case.ndx("2026-11-23 20:00", "MPWR", "WBD", "2026-11-30", reason=" as a result of its pending acquisition", wording=1, name_only=True)
    case.ndx("2026-11-24 20:00", "NTAP", "MAR", "2026-12-07", reason=" after it no longer met the index's eligibility criteria")
    case.split_notice("2026-11-24 16:45", "ZS", "for", 1, 8, trading="2026-11-30")
    case.dividend("2026-11-25 16:05", "COST", "1.30", "2026-12-04", "2026-12-04", "2026-12-18")
    case.revise("2026-11-27 18:00", "NTAP", "MAR", "2026-12-01", "2026-12-07")
    case.earnings("2026-11-30 08:00", "CRWD", "2026-12-08")
    case.split_notice("2026-11-24 17:15", "PYPL", "for", 1, 3, trading="2026-12-01")
    case.bust("2026-12-02 16:20", "GOOGL", "2026-12-02", -0.031, "correct")
    case.spinoff("2026-11-25 17:00", "GEHC", "2026-12-03", 0.9000, "GE HealthCare Imaging Holdings Inc.")
    return case


def case_004():
    members = [s for s in COMPANIES if s not in ("APP", "AXON", "PLTR", "ARM")]
    case = Case("004", "2026-01-20 08:00", "2025-12-29", "2026-01-30", "2026-01-09 20:00", 404, members, "2026-01-12", "2026-01-16")
    case.symbols += ["EBAY", "ZM", "OKTA", "SMCI", "ALNY"]
    planted = {"EBAY": -0.06, "KHC": -0.055, "ZM": -0.08, "CHTR": -0.066, "OKTA": -0.09, "MDB": -0.073, "SMCI": -0.11,
               "MELI": -0.053, "CPRT": -0.044, "SNPS": -0.059, "ISRG": 0.008, "ADI": 0.01, "INTU": -0.071, "ALNY": -0.085, "BIIB": -0.065, "BKR": -0.02}
    fill(case, planted, {"HON": (21000, 19950), "PCAR": (11000, 10450), "ROP": (52000, 49401), "MCHP": (7000, 6643)})
    case.extra.append(("2026-01-20 07:41:55", "MELI", round(case.closes["MELI"][case.start] * 0.958)))
    case.set_close("CPRT", "2026-01-13", round(case.closes["CPRT"][case.end] / 0.944))
    case.set_close("SNPS", "2026-01-09", round(case.closes["SNPS"][case.end] / 0.962))
    case.split_notice("2025-12-30 16:00", "ADI", "stock_dividend", 50, 1, record="2026-01-06", payable="2026-01-13")
    case.ndx("2026-01-07 20:00", "OKTA", "MDB", "2026-01-15", reason=" after it no longer met the index's eligibility criteria")
    case.set_close("EBAY", "2026-01-13", round(case.closes["EBAY"][case.end] / 0.969))
    case.ndx("2026-01-09 21:00", "EBAY", "KHC", "2026-01-14", reason=" as a result of its pending acquisition", wording=2, name_only=True)
    case.dividend("2026-01-09 16:10", "MCHP", "1.80", "2026-01-14", "2026-01-14", "2026-02-04", special=True)
    case.ndx("2026-01-12 20:00", "SMCI", "ALGN", "2026-01-14", index="Nasdaq Q-50")
    case.ndx("2026-01-12 20:30", "ZM", "CHTR", "2026-01-22", reason=" as a result of its pending acquisition")
    case.revise("2026-01-13 19:00", "OKTA", "MDB", "2026-01-26", "2026-01-15")
    case.split_notice("2026-01-14 16:30", "ISRG", "for", 1, 5, trading="2026-01-20")
    case.earnings("2026-01-15 08:00", "NFLX", "2026-01-21")
    case.ndx("2026-01-08 20:00", "ALNY", "BIIB", "2026-01-15", reason=" as a result of its pending acquisition")
    case.withdraw("2026-01-13 20:00", "ALNY", "BIIB")
    case.bust("2026-01-12 16:35", "INTU", "2026-01-12", -0.044, "cancel")
    case.spinoff("2026-01-08 17:00", "BKR", "2026-01-15", 0.8815, "Baker Hughes Energy Technology Co.")
    return case


def case_005():
    members = [s for s in COMPANIES if s not in ("GEHC", "CCEP")]
    case = Case("005", "2026-07-06 07:00", "2026-06-15", "2026-07-17", "2026-06-22 20:00", 505, members, "2026-06-26", "2026-07-02")
    case.symbols += ["TER", "INSM"]
    case.rename("2026-06-23 16:30", "SHOP", "SHPF", "2026-06-29")
    planted = {"TER": -0.055, "LIN": -0.081, "INSM": -0.074, "SHPF": -0.064, "AMGN": -0.051, "REGN": -0.047, "CMCSA": -0.056,
               "TMUS": -0.01, "MAR": 0.021, "WDAY": -0.067, "DDOG": 0.015, "AVGO": -0.044, "QCOM": -0.059, "MDLZ": -0.062}
    fill(case, planted, {"KLAC": (80000, 76000), "EA": (16000, 15201), "ORLY": (140000, 133006)})
    case.extra.append(("2026-07-02 18:20:17", "AMGN", round(case.closes["AMGN"][case.start] * 0.957)))
    case.set_close("REGN", "2026-06-29", round(case.closes["REGN"][case.end] / 0.941))
    case.set_close("CMCSA", "2026-06-25", round(case.closes["CMCSA"][case.end] / 0.958))
    case.split_notice("2026-06-12 16:30", "TMUS", "for", 1, 4, trading="2026-06-26")
    case.set_close("TER", "2026-06-29", round(case.closes["TER"][case.end] / 0.982))
    case.ndx("2026-06-22 20:00", "TER", "LIN", "2026-06-30", reason=" after it no longer met the index's eligibility criteria", wording=1)
    case.ndx("2026-06-22 20:10", "INSM", "ZM", "2026-06-29", index="Nasdaq Next Generation 100")
    case.split_notice("2026-06-16 16:30", "DDOG", "additional", 1, 2, record="2026-06-19", payable="2026-06-26")
    case.split_notice("2026-06-24 16:30", "MAR", "for", 3, 1, record="2026-06-25", payable="2026-06-29", trading="2026-06-30")
    case.split_notice("2026-06-29 16:30", "SHPF", "additional", 2, 1, record="2026-06-30", payable="2026-07-01")
    case.dividend("2026-06-25 16:05", "PEP", "1.42", "2026-07-01", "2026-07-01", "2026-07-31")
    case.earnings("2026-06-30 08:00", "MSFT", "2026-07-22")
    case.bust("2026-07-02 16:25", "AVGO", "2026-07-02", -0.061, "correct")
    case.bust("2026-07-02 16:40", "QCOM", "2026-07-02", -0.047, "cancel")
    case.spinoff("2026-06-18 17:00", "MDLZ", "2026-06-26", 0.8500, "Mondelez Snacks International Inc.")
    return case




TICKERS = ["ALPX", "BRVN", "CYRA", "DLTX", "EONS", "FYRE", "GLYD", "HXLN", "IVRA", "JOLT", "KOVA", "LYRA", "MAVN", "NOVX", "ORBT", "PRZM", "QUIL", "RVNT"]
EXTRA_OUTSIDERS = {"BMRN": "BioMarin Pharmaceutical Inc.", "EXAS": "Exact Sciences Corporation", "NBIX": "Neurocrine Biosciences, Inc.",
                   "INCY": "Incyte Corporation", "UTHR": "United Therapeutics Corporation", "JKHY": "Jack Henry & Associates, Inc.",
                   "POOL": "Pool Corporation", "ULTA": "Ulta Beauty, Inc.", "TSCO": "Tractor Supply Company", "LKQ": "LKQ Corporation"}
OUTSIDERS.update(EXTRA_OUTSIDERS)


def volume(case, seed, chain=False):
    """Many more notices, corrections and halts, on symbols no planted rule uses: the real work of a week's feed."""
    rng = random.Random(seed)
    used = set(case.used) | {b[1] for b in case.busts} | {x[1] for x in case.extra} | {h[0] for h in case.halts}
    for _, _, fact in case.notices:
        used |= {fact.get(k) for k in ("symbol", "add", "remove", "new")}
    pool = [x for x in case.symbols if x not in used and x in case.members]
    rng.shuffle(pool)
    change = {x: case.closes[x][case.end] / case.closes[x][case.start] - 1 for x in pool}
    droppers = [x for x in pool if change[x] < -0.055]
    s, e = case.dates.index(case.start), case.dates.index(case.end)
    tickers = [t for t in TICKERS if t not in case.symbols]
    rng.shuffle(tickers)

    def before(day, lo, hi):
        p = datetime.fromisoformat(day) - timedelta(days=rng.randint(lo, hi)) + timedelta(hours=rng.randint(16, 20), minutes=rng.choice([0, 5, 10, 30]))
        return p.strftime("%Y-%m-%d %H:%M")

    forms = [("for", 2, 1), ("for", 3, 1), ("for", 4, 1), ("additional", 1, 1), ("additional", 2, 1), ("additional", 1, 2),
             ("stock_dividend", 25, 1), ("stock_dividend", 50, 1), ("for", 3, 2), ("for", 1, 10), ("for", 1, 20), ("for", 1, 5)]
    for form in rng.sample(forms, 9):
        symbol = pool.pop()
        ex = case.dates[rng.randint(s - 3, e + 2)]
        phrase, n, m = form
        if phrase == "for" and n < m:
            case.split_notice(before(ex, 6, 15), symbol, phrase, n, m, trading=ex)
        else:
            payable = case.dates[case.dates.index(ex) - 1]
            record = case.dates[case.dates.index(ex) - 4]
            case.split_notice(before(record, 3, 10), symbol, phrase, n, m, record=record, payable=payable, trading=ex if rng.random() < 0.5 else None)
    droppers = [x for x in droppers if x in pool]
    for k in range(3):
        symbol = droppers.pop() if k < 2 else pool.pop()
        if symbol in pool:
            pool.remove(symbol)
        day = case.dates[rng.randint(s - 2, e)]
        new = tickers.pop()
        case.rename(before(day, 4, 12), symbol, new, day)
        if chain and k == 0:
            later = case.dates[min(case.dates.index(day) + 2, e)]
            assert later > day
            case.rename(f"{day} 17:00", new, tickers.pop(), later)
    others = [o for o in EXTRA_OUTSIDERS if o not in case.symbols]
    rng.shuffle(others)
    for index in rng.sample(["Nasdaq Q-50", "Nasdaq Next Generation 100", "Nasdaq Biotechnology"], 2):
        add, remove = others.pop(), others.pop()
        case.symbols.append(add)
        case.walk(add, rng.uniform(-0.12, -0.06))
        eff = case.dates[rng.randint(s + 1, e)]
        case.ndx(before(eff, 5, 9), add, remove, eff, index=index, wording=rng.randrange(3))
    old_add, old_remove = pool.pop(), others.pop()
    eff = case.dates[max(0, s - 6)]
    assert eff + " 09:30" < case.as_of
    case.ndx(before(eff, 5, 8), old_add, old_remove, eff, reason=" as part of a scheduled replacement", wording=rng.randrange(3))
    for symbol in rng.sample(pool, 16):
        ex = case.dates[rng.randint(s - 4, min(e + 3, len(case.dates) - 1))]
        amount = f"{rng.uniform(0.1, 1.6):.2f}"
        payable = (date.fromisoformat(ex) + timedelta(days=rng.randint(14, 30))).isoformat()
        case.dividend(before(ex, 7, 20), symbol, amount, ex, ex, payable, special=rng.random() < 0.15)
    for symbol in rng.sample(pool, 6):
        day = case.dates[rng.randint(e, len(case.dates) - 1)]
        case.earnings(before(case.dates[s], 1, 6), symbol, day)
    droppers = [x for x in droppers if x in pool]
    for symbol in [droppers.pop()] + rng.sample([x for x in pool if x not in droppers and abs(change[x]) < 0.02], 2):
        day = rng.choice([case.start, case.end])
        reported = f"{day} 13:30" if day == "2026-11-27" else f"{day} {rng.choice(['16:20', '16:45', '17:05'])}"
        decoy = rng.uniform(-0.03, 0.01) if change[symbol] < -0.05 else rng.uniform(-0.09, -0.06)
        case.bust(reported, symbol, day, decoy, rng.choice(["cancel", "correct"]))
        pool.remove(symbol)
    for symbol in [droppers.pop(), rng.choice([x for x in pool if x not in droppers])]:
        case.halts.add((symbol, rng.choice([case.start, case.end])))
        pool.remove(symbol)


if __name__ == "__main__":
    for k, make in enumerate((case_001, case_002, case_003, case_004, case_005)):
        case = make()
        volume(case, 900 + k, chain=k in (2, 4))
        case.write()
