"""Tushare: the market data of China's stocks, indexes and ETFs, to be read only.

The tools (connector.json, 8 of some 60) are those of https://github.com/zhewenzhang/tushare_MCP at 7376464e (MIT, see LICENSE),
the server MCP-Persona names; Tushare has no connector of its own. Descriptions and arguments are its functions' docstrings and
signatures, in Chinese; it states no version of its own, 1.0.0 is ours. Left out: ready-made advice (scans, rankings, alpha),
live and minute quotes, sectors, futures, currencies, margin trading and the many lists for professionals. There is no account.

A field is what Tushare's documentation says, tushare.pro/document/2, read on 2026-12-25: daily quotes (doc_id 27), indexes (95) and
ETFs (127) come after the trading day, so today's are not there; a stock that does not trade has no quote; prices are as traded,
``pre_close`` is the previous close less a dividend or split, and the change is against it; volume is in lots (手), turnover in
thousands of yuan, market value and shares in ten thousands (32). An income statement (33) counts from January 1 unless its
report_type is a single quarter's, and start_date and end_date are those of its announcement; an indicator's (79) are of its period.

As in the server: the answers' texts, shorter by their explanations; the newest 20 quotes, 30 daily indicators and 10 periods are shown, with
how many there are; without a code, a day shows every stock (20 of them for indicators); trade_date goes before a range.
Where the app differs from it, or nothing is documented, the choice made here is this:

  * the server gives one number, the change against the row before, as both 同比 and 环比. Here 同比 is against the same period a
    year earlier, or not there (nor when that was zero or a loss), and 环比 is left out, since statements that count from January cannot be compared so;
  * the margins of an income statement are shares of revenue, as those of the indicators are, where the server takes total_revenue;
  * the report_type asked for is the one shown, where the server ignores it, and so is ``period``;
  * search_stocks also finds a stock by the full name, English name and pinyin the data gives, any word of the keyword. First come
    an exact name or code, then those that hold the keyword, names with its characters in order (工行, 工商银行), and the rest; a delisted stock is found too, and its status shown;
  * ETF prices have 3 decimals, which they trade in, not the server's 2; q_profit_yoy is named the single quarter's that it is;
  * a code in lower case is taken; one without data, or a day without trading, is named in an ordinary answer, and a wrong date is an error.

The data file: ``stocks``, and by code ``daily``, ``index_daily``, ``etf_daily`` and ``daily_basic``, and maybe the lists ``income`` and
``fina_indicator``, all with Tushare's own names of fields and its units, dates as 20260210.

  * A stock has ``ts_code``, ``name``, ``list_status`` (L, D or P), ``list_date``, and maybe the texts in MAYBE; ``delist_date`` belongs to D alone.
  * ``daily`` and the two like it are {code: [quote, ...]}, a quote with the fields of QUOTE; change and pct_chg follow from close and pre_close.
  * ``daily_basic`` is the same with BASIC's; a null is what does not exist, as a loss's pe. Its close and market values agree with the rest.
  * ``income`` has ``ts_code``, ``ann_date``, ``end_date`` (the last day of a quarter), ``report_type`` ("1") and INCOME's in yuan; ``fina_indicator``
    has the first three and INDICATORS'. A field that is not there is shown as -.
"""

from datetime import date

from apps import App, ToolError, hits, problem, words

FILLED = {"type": "string", "pattern": "[^\\s]"}
DAY = {"type": "string", "pattern": "^[0-9]{8}$"}
PRICE = {"type": "number", "exclusiveMinimum": 0, "maximum": 10**9}
AMOUNT = {"type": "number", "minimum": 0, "maximum": 10**15}
ANY = {"type": ["number", "null"], "minimum": -(10**15), "maximum": 10**15}
QUOTE = {"trade_date": DAY, **dict.fromkeys(("open", "high", "low", "close", "pre_close"), PRICE), "vol": AMOUNT, "amount": AMOUNT}
MAYBE = {
    "area": "所属地区", "industry": "所属行业", "market": "市场类型", "exchange": "交易所", "curr_type": "币种", "delist_date": "退市日期",
    "fullname": "股票全称", "enname": "英文全称", "cnspell": "拼音缩写",
}
# Daily indicators: the label of the column, and of the summary with its unit.
BASIC = {
    "turnover_rate": ("换手率(%)", "换手率", "%"), "turnover_rate_f": ("换手率(自由)", "换手率(自由流通)", "%"), "volume_ratio": ("量比", "量比", ""),
    "pe": ("PE", "市盈率(PE)", ""), "pe_ttm": ("PE(TTM)", "市盈率(TTM)", ""), "pb": ("PB", "市净率(PB)", ""), "ps": ("PS", "市销率(PS)", ""), "ps_ttm": ("PS(TTM)", "市销率(TTM)", ""),
    "dv_ratio": ("股息率(%)", "股息率", "%"), "total_mv": ("总市值(万元)", "总市值", " 万元"), "circ_mv": ("流通市值(万元)", "流通市值", " 万元"),
    "total_share": ("", "总股本", " 万股"), "float_share": ("", "流通股本", " 万股"), "free_share": ("", "自由流通股本", " 万股"),
}
INCOME = {
    "total_revenue": "营业总收入", "revenue": "营业收入", "total_cogs": "营业总成本", "oper_cost": "营业成本", "sell_exp": "销售费用", "admin_exp": "管理费用", "fin_exp": "财务费用",
    "operate_profit": "营业利润", "total_profit": "利润总额", "n_income": "净利润", "n_income_attr_p": "归母净利润", "basic_eps": "每股收益(元)",
}
INDICATORS = {
    "eps": ("每股收益(EPS)", 4, ""), "dt_eps": ("稀释每股收益", 4, ""), "roe": ("净资产收益率(ROE)", 2, "%"), "roa": ("总资产报酬率(ROA)", 2, "%"), "grossprofit_margin": ("销售毛利率", 2, "%"),
    "netprofit_margin": ("销售净利率", 2, "%"), "debt_to_assets": ("资产负债率", 2, "%"), "assets_turn": ("总资产周转率", 4, ""), "ca_turn": ("流动资产周转率", 4, ""), "fa_turn": ("固定资产周转率", 4, ""),
    "inv_turn": ("存货周转率", 4, ""), "ar_turn": ("应收账款周转率", 4, ""), "current_ratio": ("流动比率", 4, ""), "quick_ratio": ("速动比率", 4, ""), "cash_ratio": ("现金比率", 4, ""),
    "or_yoy": ("营业收入同比增长率", 2, "%"), "netprofit_yoy": ("归母净利润同比增长率", 2, "%"), "q_profit_yoy": ("净利润同比增长率(单季度)", 2, "%"), "equity_yoy": ("净资产同比增长率", 2, "%"),
    "bps": ("每股净资产(BPS)", 4, ""), "ocfps": ("每股经营活动产生的现金流量净额", 4, ""), "cfps": ("每股现金流量净额", 4, ""),
}
REPORTS = dict(enumerate(("合并报表", "单季合并", "调整单季合并表", "调整合并报表", "调整前合并报表", "母公司报表", "母公司单季表", "母公司调整单季表", "母公司调整表", "母公司调整前报表", "母公司调整前合并报表", "母公司调整前报表"), 1))
SINGLE_QUARTER = ("2", "3", "7", "8")
QUARTERS = {"0331": "Q1", "0630": "Q2", "0930": "Q3", "1231": "Q4"}
STATUS = {"L": "上市", "D": "退市", "P": "暂停上市"}
RULE, LINE = "=" * 80, "-" * 80


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


def by_code(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "additionalProperties": rows(needed, maybe)}


REPORT = {"ts_code": FILLED, "ann_date": DAY, "end_date": DAY}
DATA = shape(
    {"stocks": rows({"ts_code": FILLED, "name": FILLED, "list_status": {"type": "string", "enum": list(STATUS)}, "list_date": DAY}, dict.fromkeys(MAYBE, FILLED) | {"delist_date": DAY})},
    {
        **dict.fromkeys(("daily", "index_daily", "etf_daily"), by_code(QUOTE, {})), "daily_basic": by_code({"trade_date": DAY, "close": PRICE}, dict.fromkeys(BASIC, ANY)),
        "income": rows(REPORT | {"report_type": {"type": "string", "enum": [str(kind) for kind in REPORTS]}}, dict.fromkeys(INCOME, ANY)), "fina_indicator": rows(REPORT, dict.fromkeys(INDICATORS, ANY)),
    },
)


def day(text: str, field: str) -> str:
    """``text`` when it is a date as 20260210, or empty."""
    try:
        if not text or len(text) == 8 and text.isascii() and text.isdigit() and date.fromisoformat(text):
            return text
    except ValueError:
        pass
    raise ToolError(f"{field}: {text!r} 不是有效日期，格式应为 YYYYMMDD，如 20240101")


def shown(text: str) -> str:
    return f"{text[:4]}-{text[4:6]}-{text[6:]}"


def number(value: float | None, form: str = ".2f", unit: str = "") -> str:
    return "-" if value is None else f"{value:{form}}{unit}"


def table(head: list[str], body: list[list[str]]) -> list[str]:
    return [" | ".join(head), LINE, *(" | ".join(row) for row in body)]


class Tushare(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = self.today.strftime("%Y%m%d")
        codes = [row["ts_code"] for row in self.state["stocks"]]
        if len(set(codes)) != len(codes):
            raise ValueError("stocks: two have the same ts_code")
        reports = [*self.state.get("income", []), *self.state.get("fina_indicator", [])]
        self.names = {row["ts_code"]: row["name"] for row in self.state["stocks"]}
        lives = {row["ts_code"]: (row["list_date"], row.get("delist_date", self.now)) for row in self.state["stocks"]}
        for kind in ("daily", "index_daily", "etf_daily", "daily_basic"):
            for code, found in self.state.get(kind, {}).items():
                if kind in ("daily", "daily_basic") and code not in self.names or code != code.upper() or "." not in code:
                    raise ValueError(f"{kind}: {code} is not in stocks, or not a code as 600519.SH")
                days = [row["trade_date"] for row in found]
                if len(set(days)) != len(days):
                    raise ValueError(f"{kind}: {code} has two rows for one day")
                first, last = lives.get(code, ("0", self.now)) if kind in ("daily", "daily_basic") else ("0", self.now)
                for row in found:
                    if not first <= row["trade_date"] <= last:
                        raise ValueError(f"{kind}: {code} on {row['trade_date']} was not listed yet, or no longer")
                    if date.fromisoformat(row["trade_date"]).weekday() > 4 or row["trade_date"] >= self.now:
                        raise ValueError(f"{kind}: {code}: {row['trade_date']} is a weekend, or not before the run's date")
                    if kind != "daily_basic" and not row["low"] <= min(row["open"], row["close"]) <= max(row["open"], row["close"]) <= row["high"]:
                        raise ValueError(f"{kind}: {code} on {row['trade_date']}: its open or close is not between low and high")
                    # Turnover in thousands of yuan by volume in lots of 100; an index's is that of its many stocks.
                    if kind in ("daily", "etf_daily") and row["vol"] and not 0.99 * row["low"] <= row["amount"] * 10 / row["vol"] <= 1.01 * row["high"]:
                        raise ValueError(f"{kind}: {code} on {row['trade_date']}: amount (thousands of yuan) / vol (lots of 100) is no price between low and high")
        for code, found in self.state.get("daily_basic", {}).items():
            quotes = {row["trade_date"]: row for row in self.state.get("daily", {}).get(code, [])}
            first, last = min(quotes, default=""), max(quotes, default="")
            for row in found:
                quote = quotes.get(row["trade_date"])
                if quote is None and first < row["trade_date"] < last or quote and quote["close"] != row["close"]:
                    raise ValueError(f"daily_basic: {code} on {row['trade_date']}: daily has no quote, or another close, for the day")
                for rate, count in (("turnover_rate", "float_share"), ("turnover_rate_f", "free_share")):
                    if quote and row.get(rate) is not None and row.get(count) and abs(row[rate] - quote["vol"] / row[count]) > 0.01 + 0.02 * row[rate]:
                        raise ValueError(f"daily_basic: {code} on {row['trade_date']}: {rate} (%) is not vol (lots) / {count} (ten thousands)")
                if any(row.get(part) is not None and row.get("total_share") is not None and row[part] > row["total_share"] for part in ("float_share", "free_share")):
                    raise ValueError(f"daily_basic: {code} on {row['trade_date']}: more shares float than there are")
                for value, count in (("total_mv", "total_share"), ("circ_mv", "float_share")):
                    if row.get(value) is not None and row.get(count) is None:
                        raise ValueError(f"daily_basic: {code} on {row['trade_date']}: {value} needs {count} beside it, in ten thousands both")
                    if row.get(value) is not None and abs(row[value] - row["close"] * row[count]) > 0.001 * row[value]:
                        raise ValueError(f"daily_basic: {code} on {row['trade_date']}: {value} is not close x {count}")
        for row in self.state["stocks"]:
            if ("delist_date" in row) != (row["list_status"] == "D") or not date.fromisoformat(row["list_date"]) <= date.fromisoformat(row.get("delist_date", self.now)) <= self.today:
                raise ValueError(f"stocks: {row['ts_code']}: its list_date, delist_date, list_status and the run's date do not agree")
        for row in reports:
            if row["ts_code"] not in self.names or row["end_date"][4:] not in QUARTERS or not date.fromisoformat(row["end_date"]) < date.fromisoformat(row["ann_date"]) <= self.today:
                raise ValueError(f"the report of {row['ts_code']} for {row['end_date']}: an unknown stock, not the end of a quarter, or not announced between then and the run's date")
        for row in self.state.get("income", []):
            if None not in (row.get("revenue"), row.get("total_revenue")) and row["revenue"] > row["total_revenue"]:
                raise ValueError(f"income: {row['ts_code']} for {row['end_date']}: revenue is above total_revenue, which it is a part of")
        for kind in ("income", "fina_indicator"):
            keys = [(row["ts_code"], row["end_date"], row.get("report_type")) for row in self.state.get(kind, [])]
            if len(set(keys)) != len(keys):
                raise ValueError(f"{kind}: two rows are for the same stock, period and report_type")

        self.check_reports()

    def check_reports(self) -> None:
        """The consolidated income statements grow from January on, and the indicators agree with them."""
        whole = {(row["ts_code"], row["end_date"]): row for row in self.state.get("income", []) if row["report_type"] == "1"}
        for (code, end), row in whole.items():
            earlier = [other["total_revenue"] for (of, at), other in whole.items() if of == code and at[:4] == end[:4] and at < end and other.get("total_revenue") is not None]
            if row.get("total_revenue") is not None and earlier and max(earlier) > row["total_revenue"]:
                raise ValueError(f"income: {code} for {end}: total_revenue counts from January 1, and is less than an earlier quarter's")
        for row in self.state.get("fina_indicator", []):
            now, then = (whole.get((row["ts_code"], end), {}) for end in (row["end_date"], f"{int(row['end_date'][:4]) - 1:04}{row['end_date'][4:]}"))
            revenue, cost = now.get("revenue"), now.get("oper_cost")
            expected = {
                "eps": now.get("basic_eps"), "netprofit_margin": self.percent(now.get("n_income"), revenue),
                "grossprofit_margin": None if None in (revenue, cost) else self.percent(revenue - cost, revenue),
                "or_yoy": self.growth(revenue, then.get("revenue")), "netprofit_yoy": self.growth(now.get("n_income_attr_p"), then.get("n_income_attr_p")),
            }
            for key, value in expected.items():
                if None not in (value, row.get(key)) and abs(row[key] - value) > (0.02 if key == "eps" else 0.1 + 0.02 * abs(value) * key.endswith("yoy")):
                    raise ValueError(f"fina_indicator: {row['ts_code']} for {row['end_date']}: {key} is {row[key]}, but {value:.2f} by the income statements; leave the older statement out when it was restated")

    def percent(self, amount: float | None, whole: float | None) -> float | None:
        return amount / whole * 100 if amount is not None and whole else None

    def growth(self, now: float | None, then: float | None) -> float | None:
        """In percent, when there was something to grow from."""
        return self.percent(now - then, then) if None not in (now, then) and then > 0 else None

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """An optional argument that is null is not given."""
        return {key: value.strip() if isinstance(value, str) else value for key, value in arguments.items() if value is not None or key in tool["inputSchema"].get("required", [])}

    def nothing(self, text: str) -> ToolError:
        """What says that nothing was found, as in the server an ordinary answer."""
        return ToolError(text, flagged=False)

    def why(self, code: str, kind: str) -> str:
        """Why ``kind`` of the data has nothing for a code."""
        if "." not in code:
            return "代码需带交易所后缀（如 600519.SH）"
        for other, held, tool in (("daily", self.names, "get_stock_daily"), ("index_daily", self.state.get("index_daily", {}), "get_index_daily"), ("etf_daily", self.state.get("etf_daily", {}), "get_etf_daily")):
            if code in held and kind != other and not (code in self.names and kind not in ("index_daily", "etf_daily")):
                return f"该代码不属于此类，请用 {tool}"
        return "该股票没有此类数据" if code in self.names else "没有该代码"

    def codes(self, text: str) -> list[str]:
        return list(dict.fromkeys(code.strip().upper() for code in text.replace("，", ",").split(",") if code.strip()))

    def dates(self, trade_date: str, start_date: str, end_date: str) -> tuple[str, str, str]:
        """The first and the last day asked for, and what they are called; trade_date goes before the others."""
        only, first, last = day(trade_date, "trade_date"), day(start_date, "start_date"), day(end_date, "end_date")
        if only:
            return only, only, f"日期 {only}"
        if first and last and first > last:
            raise ToolError(f"start_date {first} 晚于 end_date {last}")
        return first or "0", last or "9", f"日期范围 {first or '开始'} 至 {last or '最新'}" if first or last else "最近数据"

    # Stocks.

    def search_stocks(self, keyword: str) -> str:
        if not words(keyword):
            raise ToolError("关键词(keyword)中没有可搜索的内容")
        found = []
        for row in self.state["stocks"]:
            texts = [row["ts_code"], row["name"], *(row[key] for key in ("fullname", "enname", "cnspell") if key in row)]
            asked, (code, name, *others) = keyword.casefold(), [text.casefold() for text in texts]
            letters = iter(name)
            ranks = (asked in (code, name), asked in code or asked in name, len(asked) > 1 and not asked.isascii() and all(char in letters for char in asked), any(asked in text for text in others))
            count = hits(keyword, *texts)
            if any(ranks) or count:
                found.append(((ranks.index(True) if any(ranks) else len(ranks), -count), f"{row['ts_code']} - {row['name']}" + ("" if row["list_status"] == "L" else f"（{STATUS[row['list_status']]}）")))
        if not found:
            raise self.nothing("未找到符合条件的股票（仅按股票代码和名称搜索，不含指数和ETF）")
        return "\n".join(line for _, line in sorted(found, key=lambda pair: pair[0]))

    def get_stock_basic_info(self, ts_code: str = "", name: str = "") -> str:
        codes = self.codes(ts_code)
        found = [row for row in self.state["stocks"] if (not codes or row["ts_code"] in codes) and name.casefold() in ("", row["name"].casefold())]
        if not found:
            raise self.nothing("未找到符合条件的股票，代码需带交易所后缀（如 000001.SZ），名称需完整")
        lines = [f"未找到股票代码 {code}" for code in codes if code not in {row["ts_code"] for row in found}]
        for row in found:
            lines += [f"股票代码: {row['ts_code']}", f"股票名称: {row['name']}", f"上市日期: {row['list_date']}", f"上市状态: {STATUS[row['list_status']]}"]
            lines += [*(f"{label}: {row[key]}" for key, label in MAYBE.items() if key in row), "------------------------"]
        return "\n".join(lines)

    # Quotes.

    def pick(self, kind: str, what: str, ts_code: str, days: tuple[str, str, str]) -> tuple[dict[str, list[dict]], list[str]]:
        """The rows of each code in these days, newest first, and a line for each code that has none."""
        data, (first, last, called), found, missing = self.state.get(kind, {}), days, {}, []
        for code in self.codes(ts_code) or data:
            if here := [row for row in data.get(code, []) if first <= row["trade_date"] <= last]:
                found[code] = sorted(here, key=lambda row: row["trade_date"], reverse=True)
            elif ts_code:
                missing.append(f"未找到 {code} 在 {called} 的{what}：" + ("该期间无数据（非交易日、停牌或尚未入库）" if code in data else self.why(code, kind)))
        if not found:
            raise self.nothing("\n".join(missing) or f"未找到 {called} 的{what}：该期间无数据（非交易日或尚未入库）")
        return found, missing

    def quotes(self, kind: str, what: str, asked: tuple[str, str, str, str], places: int = 2) -> str:
        ts_code, trade_date, start_date, end_date = asked
        if not self.codes(ts_code) and not trade_date:
            raise ToolError(f"请至少提供{what}代码(ts_code)或交易日期(trade_date)之一")
        found, lines = self.pick(kind, "日线行情数据", ts_code, self.dates(trade_date, start_date, end_date))
        form, head = f".{places}f", ["涨跌额", "涨跌幅", "成交量(手)", "成交额(千元)"]

        def moved(row: dict) -> list[str]:
            change = row["close"] - row["pre_close"]
            return [f"{change:+{form}}", f"{change / row['pre_close'] * 100:+.2f}%", f"{row['vol']:.0f}", f"{row['amount']:.0f}"]

        if not self.codes(ts_code):
            body = [[code, f"{row['close']:{form}}", *moved(row)] for code, here in found.items() for row in here]
            return "\n".join([f"📅 交易日期: {shown(trade_date)}", RULE, *table([f"{what}代码", "收盘", *head], body)])
        for code, here in found.items():
            body = [[shown(row["trade_date"]), *(f"{row[key]:{form}}" for key in ("open", "high", "low", "close", "pre_close")), *moved(row)] for row in here[:20]]
            lines += [f"📈 {code} {what}日线行情{'' if kind == 'index_daily' else '（未复权）'}", RULE, *table(["日期", "开盘", "最高", "最低", "收盘", "昨收", *head], body), *self.cut(here, 20), ""]
        return "\n".join(lines)

    def cut(self, found: list, most: int) -> list[str]:
        return [f"（共 {len(found)} 条数据，仅显示最近 {most} 条；更早的数据请缩小日期范围查询）"] if len(found) > most else []

    def get_stock_daily(self, ts_code: str = "", trade_date: str = "", start_date: str = "", end_date: str = "") -> str:
        return self.quotes("daily", "股票", (ts_code, trade_date, start_date, end_date))

    def get_index_daily(self, ts_code: str = "", trade_date: str = "", start_date: str = "", end_date: str = "") -> str:
        return self.quotes("index_daily", "指数", (ts_code, trade_date, start_date, end_date))

    def get_etf_daily(self, ts_code: str = "", trade_date: str = "", start_date: str = "", end_date: str = "") -> str:
        return self.quotes("etf_daily", "ETF", (ts_code, trade_date, start_date, end_date), places=3)

    def get_daily_basic(self, ts_code: str = "", trade_date: str = "", start_date: str = "", end_date: str = "") -> str:
        if not self.codes(ts_code) and not trade_date and not start_date and not end_date:
            raise ToolError("请至少提供以下参数之一：股票代码(ts_code)、交易日期(trade_date)或日期范围(start_date/end_date)")
        found, lines = self.pick("daily_basic", "每日指标数据", ts_code, self.dates(trade_date, start_date, end_date))
        columns = [key for key, (label, _, _) in BASIC.items() if label]

        def cells(row: dict) -> list[str]:
            return [number(row["close"]), *(number(row.get(key), ",.0f" if key.endswith("_mv") else ".2f") for key in columns)]

        head = ["收盘价", *(BASIC[key][0] for key in columns)]
        if not self.codes(ts_code):
            days = sorted({row["trade_date"] for here in found.values() for row in here}, reverse=True)
            for each in days[:10]:
                body = [[code, *cells(row)] for code, here in found.items() for row in here if row["trade_date"] == each]
                lines += [f"📅 交易日期: {shown(each)}", RULE, *table(["股票代码", *head], body[:20]), *([f"（共 {len(body)} 只股票，仅显示前 20 只）"] if len(body) > 20 else []), ""]
            return "\n".join([*lines, *([f"（共 {len(days)} 个交易日，仅显示最近 10 个）"] if len(days) > 10 else [])])
        for code, here in found.items():
            lines += [f"📈 {code} 每日指标数据", RULE, *table(["日期", *head], [[shown(row["trade_date"]), *cells(row)] for row in here[:30]]), *self.cut(here, 30)]
            lines += ["", f"📊 最新数据摘要（{shown(here[0]['trade_date'])}，收盘价 {here[0]['close']:.2f}）："]
            lines += [f"  {label}: {number(here[0].get(key), ',.0f' if unit.startswith(' ') else '.2f', unit)}" for key, (_, label, unit) in BASIC.items()] + [""]
        return "\n".join(lines)

    # Reports.

    def get_income_statement(self, ts_code: str, start_date: str = "", end_date: str = "", report_type: str = "1") -> str:
        code, kind = ts_code.upper(), report_type or "1"
        if not kind.isascii() or not kind.isdigit() or len(kind) > 2 or int(kind) not in REPORTS:
            raise ToolError(f"report_type: {report_type!r} 无效，应为 1 至 12")
        first, last, _ = self.dates("", start_date, end_date)
        every = {row["end_date"]: row for row in self.state.get("income", []) if (row["ts_code"], row["report_type"]) == (code, str(int(kind)))}
        found = [row for _, row in sorted(every.items()) if first <= row["ann_date"] <= last]
        if not found:
            raise self.nothing("未找到符合条件的利润表数据" + (f"：该股票有报告期 {'、'.join(sorted(every))}，日期按公告日期筛选" if every else f"：{code} 没有{REPORTS[int(kind)]}，{self.why(code, 'income')}"))
        body = [[label, *(number(row.get(key)) if key == "basic_eps" else number(None if row.get(key) is None else row[key] / 10**8, unit="亿") for row in found)] for key, label in INCOME.items()]
        newest = found[-1]
        before = every.get(f"{int(newest['end_date'][:4]) - 1}{newest['end_date'][4:]}", {})
        lines = [
            f"我查询到了 {self.names[code]}（{code}）的{REPORTS[int(kind)]}利润数据，如下呈现：", "", *table(["项目", *(row["end_date"][:4] + QUARTERS[row["end_date"][4:]] for row in found)], body),
            " | ".join(["公告日期", *(shown(row["ann_date"]) for row in found)]), "", "（金额单位：亿元；" + ("各期为单季度数据" if str(int(kind)) in SINGLE_QUARTER else "各期为年初至报告期末的累计数") + "；日期范围按公告日期筛选；利润率以营业收入为分母）",
            "", f"📊 {shown(newest['end_date'])} 报告期分析", LINE,
        ]
        for key in ("total_revenue", "n_income", "n_income_attr_p", "basic_eps"):
            now, then = newest.get(key), before.get(key)
            change = self.growth(now, then)
            reason = "无数据" if now is None else "无上年同期数据" if then is None else "上年同期为 0，无法计算" if then == 0 else "上年同期为负，变动率无意义" + "，本期扭亏为盈" * (now > 0)
            lines.append(f"• {INCOME[key]}同比变动：" + (f"-（{reason}）" if change is None else f"{change:+.2f}%"))
        revenue, cost = newest.get("revenue"), newest.get("oper_cost")
        for label, value in (("毛利率", None if None in (revenue, cost) else revenue - cost), ("营业利润率", newest.get("operate_profit")), ("净利润率", newest.get("n_income"))):
            lines.append(f"• {label}：{number(self.percent(value, revenue), unit='%')}")
        return "\n".join(lines)

    def get_fina_indicator(self, ts_code: str = "", ann_date: str = "", start_date: str = "", end_date: str = "", period: str = "") -> str:
        codes, announced, exact = self.codes(ts_code), day(ann_date, "ann_date"), day(period, "period")
        if not (codes or announced or start_date or end_date or exact):
            raise ToolError("请至少提供以下参数之一：股票代码(ts_code)、公告日期(ann_date)、报告期(period)或日期范围(start_date/end_date)")
        first, last, _ = self.dates("", start_date, end_date)
        asked = [row for row in self.state.get("fina_indicator", []) if not codes or row["ts_code"] in codes]
        found = [row for row in asked if first <= row["end_date"] <= last and announced in ("", row["ann_date"]) and exact in ("", row["end_date"])]
        if not found:
            raise self.nothing("未找到符合条件的财务指标数据" + (f"：有报告期 {'、'.join(sorted({row['end_date'] for row in asked}))}" if codes and asked else "：" + "；".join(f"{code} {self.why(code, 'fina_indicator')}" for code in codes) if codes else ""))
        found.sort(key=lambda row: row["end_date"], reverse=True)
        columns = ("eps", "roe", "roa", "grossprofit_margin", "netprofit_margin", "debt_to_assets", "assets_turn")

        def cells(row: dict) -> list[str]:
            return [number(row.get(key), f".{INDICATORS[key][1]}f", INDICATORS[key][2]) for key in columns]

        lines, head = [f"未找到 {code} 的财务指标数据" for code in codes if code not in {row["ts_code"] for row in found}], [INDICATORS[key][0] for key in columns]
        if not codes:
            periods = sorted({row["end_date"] for row in found}, reverse=True)
            for each in periods[:5]:
                body = [[row["ts_code"], *cells(row)] for row in found if row["end_date"] == each]
                lines += [f"📅 报告期: {shown(each)}", RULE, *table(["股票代码", *head], body[:20]), *([f"（共 {len(body)} 只股票，仅显示前 20 只）"] if len(body) > 20 else []), ""]
            return "\n".join([*lines, *([f"（共 {len(periods)} 个报告期，仅显示最近 5 个）"] if len(periods) > 5 else [])])
        for code in codes:
            if here := [row for row in found if row["ts_code"] == code]:
                lines += [f"📈 {code} 财务指标数据", RULE, *table(["报告期", "公告日期", *head], [[shown(row["end_date"]), shown(row["ann_date"]), *cells(row)] for row in here[:10]]), *self.cut(here, 10)]
                lines += ["", f"📊 最新数据摘要（报告期 {shown(here[0]['end_date'])}）："]
                lines += [f"  {label}: {number(here[0].get(key), f'.{places}f', unit)}" for key, (label, places, unit) in INDICATORS.items()] + [""]
        return "\n".join(lines)
