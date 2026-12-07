"""No-degenerate check: each plausible mistake, applied alone, must change a case's expected answer."""

import importlib.util
import sys
from datetime import datetime, timedelta
from decimal import Decimal

V = sys.argv[1]  # tasks/nasdaq100-weekly-drop/verifiers
sys.path.insert(0, V)
import weekly_drop as w  # noqa: E402

MOMENTS = {"001": "2026-10-17 09:00", "002": "2026-11-27 14:00", "003": "2026-12-03 10:00", "004": "2026-01-20 08:00", "005": "2026-07-06 07:00"}
MISTAKES = [
    "end_last_trade", "close_any_trade_at_close_time", "close_at_1600", "sessions_close_1600", "start_by_date", "start_after_holiday",
    "five_sessions", "no_split", "split_until_moment", "split_from_start_inclusive", "split_payable_is_ex", "split_record_is_ex",
    "ratio_n_for_m", "stock_dividend_ignored", "adjust_dividends", "snapshot_only", "all_changes", "exclude_added", "first_notice_date",
    "other_indexes", "join_from_week_start", "join_from_first_member_session", "truncate_change", "after_close_1600", "after_close_as_open", "spinoff_ignored", "spinoff_inclusive", "spinoff_until_moment", "ignore_withdrawn", "ignore_corrections", "corrections_as_trades", "split_symbol_at_ex", "old_symbol", "drop_renamed", "raw_threshold", "strict_threshold", "exclude_halted",
]


def notices(case):
    spec = importlib.util.spec_from_file_location(f"v{case}", f"{V}/verifier_{case}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.NOTICES, module.EXPECTED


def last_trade(data, name, moment):
    prints = [p for t, p in data["trades"].get(name, []) if t <= moment]
    return prints[-1] if prints else None


def solve(case, mistake=None):
    facts, _ = notices(case)
    facts = [dict(f) for f in facts]
    if mistake == "first_notice_date":
        seen = set()
        facts = [f for f in facts if not (f["kind"] == "index" and (f["add"], f["remove"]) in seen or seen.add((f.get("add"), f.get("remove"))))]
    if mistake == "after_close_as_open":
        facts = [{**f, "when": "open"} if f["kind"] == "index" else f for f in facts]
    if mistake == "spinoff_ignored":
        facts = [f for f in facts if f["kind"] != "spinoff"]
    if mistake == "ignore_withdrawn":
        facts = [f for f in facts if f["kind"] != "withdrawn"]
    if mistake == "other_indexes":
        for f in facts:
            if f["kind"] == "index":
                f["index"] = "Nasdaq-100"
    for f in facts:
        if f["kind"] == "split":
            if mistake == "split_payable_is_ex" and f["payable"] and not f["trading"]:
                f["trading"] = f["payable"]
            if mistake == "split_record_is_ex" and f["record"] and not f["trading"]:
                f["trading"] = f["record"]
            if mistake == "ratio_n_for_m" and f["phrase"] == "additional":
                f["phrase"] = "for"
    if mistake == "stock_dividend_ignored":
        facts = [f for f in facts if not (f["kind"] == "split" and f["phrase"] == "stock_dividend")]
    real_rows = w.rows
    if mistake == "ignore_corrections":  # every cancel and correction row skipped
        w.rows = lambda path: [r for r in real_rows(path) if r.get("type", "trade") == "trade"]
    if mistake == "corrections_as_trades":  # a correction read as a new trade at its own time, a cancel row skipped
        w.rows = lambda path: [{**r, "type": "trade"} if r.get("type") == "correction" else r for r in real_rows(path) if r.get("type") != "cancel"]
    data = w.load(case, facts)
    real_close = w.market_close
    if mistake == "after_close_1600":
        w.market_close = lambda data, date: datetime.strptime(date + " 16:00", "%Y-%m-%d %H:%M")
    w.rows = real_rows
    moment = w.stamp(MOMENTS[case])
    sessions = data["sessions"]
    if mistake == "sessions_close_1600":
        sessions = [(d, o, datetime.strptime(d + " 16:00", "%Y-%m-%d %H:%M")) for d, o, _ in sessions]
    end = w.last_closed(sessions, moment)
    start = w.last_closed(sessions, moment - timedelta(days=7))
    week_ago = (moment - timedelta(days=7)).date().isoformat()
    if mistake == "start_by_date":
        start = max(i for i, (d, _, _) in enumerate(sessions) if d <= week_ago)
    if mistake == "start_after_holiday":
        start = min(i for i, (d, _, _) in enumerate(sessions) if d >= week_ago)
    if mistake == "five_sessions":
        start = end - 5
    data["sessions"] = sessions
    if mistake not in ("all_changes", "other_indexes"):
        members = w.members_at(data, moment)
    if mistake == "snapshot_only":
        members = w.members_at({**data, "notices": [f for f in facts if f["kind"] not in ("index", "withdrawn")]}, moment)
    if mistake in ("all_changes", "other_indexes"):
        # every change in the notices, or also other indexes' changes (a non-member's removal skipped)
        members = list(data["members"])
        cap = datetime(2100, 1, 1) if mistake == "all_changes" else moment
        events = [(eff, 0, add, remove) for eff, add, remove in w.index_changes(data) if data["as_of"] < eff <= cap]
        events += [(w.market_open(first), 1, old, new) for first, old, new in w.renames(data) if w.market_open(first) <= cap]
        for _, rename, first, second in sorted(events):
            if rename:
                members = [second if x == first else x for x in members]
            else:
                if second in members:
                    members.remove(second)
                members.append(first)
    if mistake == "exclude_added":
        added = {add for eff, add, _ in w.index_changes(data) if eff > sessions[start][2]}
        members = [s for s in members if s not in added]
    renamed = {}
    for _, old, new in w.renames(data):
        renamed[new] = renamed.pop(old, old)
    if mistake == "drop_renamed":
        members = [s for s in members if s not in renamed]
    joined = w.joins(data, moment, sessions[start][2])
    out = []
    for symbol in members:
        own = start
        if symbol in joined and mistake != "join_from_week_start":
            own = w.last_closed(sessions, joined[symbol]) + (1 if mistake == "join_from_first_member_session" else 0)
            own = min(own, end)
        sd, ed = sessions[own][0], sessions[end][0]
        def close(i):
            if mistake == "close_any_trade_at_close_time":
                return last_trade(data, w.symbol_on(data, symbol, sessions[i][0]), sessions[i][2])
            if mistake == "close_at_1600":
                return last_trade(data, w.symbol_on(data, symbol, sessions[i][0]), datetime.strptime(sessions[i][0] + " 16:00", "%Y-%m-%d %H:%M"))
            return w.session_close(data, symbol, i)
        if mistake == "exclude_halted":
            if any(not [t for t, _ in data["trades"].get(w.symbol_on(data, symbol, sessions[i][0]), []) if sessions[i][1] <= t <= sessions[i][2]] for i in (own, end)):
                continue
        first = close(own)
        last = last_trade(data, symbol, moment) if mistake == "end_last_trade" else close(end)
        factor = Decimal(1)
        for f in data["notices"]:
            if f["kind"] != "split" or mistake == "no_split":
                continue
            ex = w.ex_date(data, f)
            if f["symbol"] != w.symbol_on(data, symbol, ex if mistake == "split_symbol_at_ex" else f["published"][:10]):
                continue
            lo_ok = sd <= ex if mistake == "split_from_start_inclusive" else sd < ex
            hi_ok = ex <= (moment.date().isoformat() if mistake == "split_until_moment" else ed)
            if lo_ok and hi_ok:
                new, old = w.ratio(f)
                factor *= Decimal(old) / Decimal(new)
        for f in data["notices"]:
            if f["kind"] == "spinoff" and f["symbol"] == w.symbol_on(data, symbol, f["published"][:10]):
                lo_ok = sd <= f["ex"] if mistake == "spinoff_inclusive" else sd < f["ex"]
                hi_ok = f["ex"] <= (moment.date().isoformat() if mistake == "spinoff_until_moment" else ed)
                if lo_ok and hi_ok:
                    factor *= Decimal(f["factor"])
        first *= factor
        if mistake == "adjust_dividends":
            for f in data["notices"]:
                if f["kind"] == "dividend" and f["symbol"] == symbol and sd < f["ex"] <= ed:
                    first -= Decimal(f["amount"])
        exact = (last - first) / first * 100
        change = w.rounded_change(first, last)
        if mistake == "truncate_change":
            change = exact.quantize(Decimal("0.01"), rounding="ROUND_DOWN")
        if mistake == "raw_threshold":
            hit = exact <= -5
        elif mistake == "strict_threshold":
            hit = change < Decimal("-5.00")
        else:
            hit = change <= Decimal("-5.00")
        if mistake is None:
            assert abs(abs(exact * 100) % 1 - Decimal("0.5")) > Decimal("1e-6"), (case, symbol, exact)
        if hit:
            out.append((renamed.get(symbol, symbol) if mistake == "old_symbol" else symbol, change))
    w.market_close = real_close
    return [f"{symbol} {change}%" for symbol, change in sorted(out)]


if __name__ == "__main__":
    for case in MOMENTS:
        right = solve(case)
        assert right == notices(case)[1]
        print(case, len(right), "drops:", " ".join(right))
        for mistake in MISTAKES:
            try:
                wrong = solve(case, mistake)
            except (ValueError, TypeError) as error:
                print(f"   {mistake:32} ERROR {error}")
                continue
            diff = sorted(set(wrong) ^ set(right))
            print(f"   {mistake:32} {'CHANGES ' + ' '.join(diff) if wrong != right else 'same'}")
