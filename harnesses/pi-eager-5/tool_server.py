"""Lazy tool loading experiment: one MCP server, two ways of offering the same tool catalog. Standard library only.

    python3 tool_server.py --mode eager --n 20   offers the first 20 catalog tools, each with its full JSON schema,
                                                 so every model call carries all 20 schemas.
    python3 tool_server.py --mode lazy  --n 20   offers two tools: load_tool, whose description is a compact index
                                                 (name + one line) of the same 20 tools, and call_tool. A tool's full
                                                 schema enters the context only when the model loads it.

Both modes run the same implementations, so a run differs between modes only in how the tools are presented.
MCP over stdio is JSON-RPC 2.0, one message per line: answers initialize, tools/list, tools/call and ping, and
ignores notifications (messages with no id). Every log line goes to stderr; stdout carries only protocol messages.
"""

import ast
import base64
import csv
import difflib
import glob
import hashlib
import ipaddress
import json
import math
import operator
import os
import re
import statistics
import sys
import unicodedata
import urllib.parse
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from fractions import Fraction
from zoneinfo import ZoneInfo

# ---------------------------------------------------------------------------------------------------------------
# Helpers


def _num(value):
    """A number from a JSON value or a string such as '$1,234.50' or '12%'."""
    if isinstance(value, bool):
        raise ValueError("expected a number, got a boolean")
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip().replace(",", "").replace("$", "").replace("€", "").replace("£", "")
    if text.endswith("%"):
        return float(text[:-1]) / 100
    return float(text) if re.search(r"[.eE]", text) else int(text)


def _path(path):
    if not isinstance(path, str) or not path:
        raise ValueError("path must be a non-empty string")
    return os.path.expanduser(path)


def _read_csv(path, delimiter=None):
    with open(_path(path), newline="", encoding="utf-8-sig") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        if delimiter is None:
            try:
                delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
            except csv.Error:
                delimiter = ","
        return list(csv.DictReader(handle, delimiter=delimiter))


def _coerce(cell):
    try:
        return _num(cell)
    except (ValueError, TypeError):
        return cell


_OPS = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    "contains": lambda a, b: str(b).lower() in str(a).lower(),
    "startswith": lambda a, b: str(a).lower().startswith(str(b).lower()),
}


def _matches(row, where):
    for condition in where or []:
        column, op, value = condition.get("column"), condition.get("op", "=="), condition.get("value")
        if column not in row:
            raise ValueError(f"no column {column!r}; columns are {list(row)}")
        if op not in _OPS:
            raise ValueError(f"op must be one of {list(_OPS)}")
        left, right = _coerce(row[column]), _coerce(value)
        if isinstance(left, (int, float)) != isinstance(right, (int, float)) and op not in ("contains", "startswith"):
            left, right = str(row[column]), str(value)
        if not _OPS[op](left, right):
            return False
    return True


def _date(text):
    return date.fromisoformat(str(text)[:10])


def _fmt(value):
    if isinstance(value, Fraction):
        exact = Decimal(value.numerator) / Decimal(value.denominator)
        text = format(exact.quantize(Decimal("1e-12")) if exact.as_tuple().exponent < -12 else exact, "f")
        return text.rstrip("0").rstrip(".") if "." in text else text
    if isinstance(value, float):
        return repr(round(value, 10))
    return value


WHERE_SCHEMA = {
    "type": "array",
    "description": "Conditions that must all hold, e.g. [{\"column\": \"status\", \"op\": \"==\", \"value\": \"paid\"}]. "
    "Numeric cells are compared as numbers ('$1,200' and '15%' are parsed), others as text.",
    "items": {
        "type": "object",
        "properties": {
            "column": {"type": "string", "description": "Header name of the column to test."},
            "op": {"type": "string", "enum": list(_OPS), "description": "Comparison operator; default ==."},
            "value": {"description": "Value to compare against (string or number)."},
        },
        "required": ["column", "value"],
    },
}

# ---------------------------------------------------------------------------------------------------------------
# Tool implementations


def t_calc(a):
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv}

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return Fraction(str(node.value))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return -ev(node.operand) if isinstance(node.op, ast.USub) else ev(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and right.denominator != 1:
                raise ValueError("only whole-number powers are exact")
            return Fraction(ops[type(node.op)](left, right))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("round", "abs", "min", "max") and not node.keywords:
            args = [ev(arg) for arg in node.args]
            if node.func.id == "abs":
                return abs(args[0])
            if node.func.id in ("min", "max"):
                return min(args) if node.func.id == "min" else max(args)
            places = int(args[1]) if len(args) == 2 else 0
            value = Decimal(args[0].numerator) / Decimal(args[0].denominator)
            return Fraction(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))
        raise ValueError(f"not supported: {ast.unparse(node)}")

    return _fmt(ev(ast.parse(str(a["expression"]), mode="eval")))


def t_csv_query(a):
    rows = _read_csv(a["path"], a.get("delimiter"))
    rows = [row for row in rows if _matches(row, a.get("where"))]
    if a.get("sort_by"):
        rows.sort(key=lambda row: (isinstance(_coerce(row[a["sort_by"]]), str), _coerce(row[a["sort_by"]])), reverse=bool(a.get("descending")))
    if a.get("columns"):
        rows = [{column: row.get(column) for column in a["columns"]} for row in rows]
    limit = int(a.get("limit", 50))
    return {"matched": len(rows), "rows": rows[:limit]}


def t_csv_aggregate(a):
    rows = [row for row in _read_csv(a["path"], a.get("delimiter")) if _matches(row, a.get("where"))]
    op, column, group = a["op"], a.get("column"), a.get("group_by")
    groups = {}
    for row in rows:
        groups.setdefault(row.get(group) if group else "(all)", []).append(row)
    out = {}
    for key, members in groups.items():
        if op == "count":
            out[key] = len(members)
            continue
        values = [Fraction(str(_num(row[column]))) for row in members if str(row.get(column, "")).strip() != ""]
        if not values:
            out[key] = None
        elif op == "sum":
            out[key] = _fmt(sum(values))
        elif op == "mean":
            out[key] = _fmt(sum(values) / len(values))
        elif op == "min":
            out[key] = _fmt(min(values))
        elif op == "max":
            out[key] = _fmt(max(values))
        else:
            raise ValueError("op must be sum, mean, min, max or count")
    return out


def t_csv_describe(a):
    rows = _read_csv(a["path"], a.get("delimiter"))
    columns = list(rows[0]) if rows else []
    info = {}
    for column in columns:
        cells = [row[column] for row in rows]
        numeric = sum(1 for cell in cells if isinstance(_coerce(cell), (int, float)))
        info[column] = {"numeric": numeric == len([c for c in cells if c.strip()]), "blank": sum(1 for c in cells if not c.strip()), "distinct": len(set(cells)), "example": cells[0] if cells else None}
    return {"rows": len(rows), "columns": info}


def t_date_math(a):
    op = a["op"]
    start = _date(a["date"])
    if op == "add_days":
        return (start + timedelta(days=int(a["days"]))).isoformat()
    if op == "diff_days":
        return (_date(a["other_date"]) - start).days
    if op == "weekday":
        return start.strftime("%A")
    if op == "business_days":
        end, holidays = _date(a["other_date"]), {_date(h) for h in a.get("holidays", [])}
        step = 1 if end >= start else -1
        count, day = 0, start
        while day != end:
            day += timedelta(days=step)
            if day.weekday() < 5 and day not in holidays:
                count += step
        return count
    if op == "add_business_days":
        holidays, day, left = {_date(h) for h in a.get("holidays", [])}, start, int(a["days"])
        while left:
            day += timedelta(days=1 if left > 0 else -1)
            if day.weekday() < 5 and day not in holidays:
                left += -1 if left > 0 else 1
        return day.isoformat()
    if op == "add_months":
        months = start.month - 1 + int(a["months"])
        year, month = start.year + months // 12, months % 12 + 1
        last = (date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)).day
        return date(year, month, min(start.day, last)).isoformat()
    raise ValueError("op must be add_days, diff_days, weekday, business_days, add_business_days or add_months")


def t_json_query(a):
    with open(_path(a["path"]), encoding="utf-8") as handle:
        data = json.load(handle)
    for part in [p for p in re.split(r"\.|\[(\d+)\]", a.get("query", "")) if p]:
        if part == "*":
            break
        data = data[int(part)] if isinstance(data, list) else data[part]
    return data


def t_file_search(a):
    pattern = re.compile(a["pattern"], 0 if a.get("case_sensitive") else re.IGNORECASE)
    hits = []
    for name in sorted(glob.glob(a.get("glob", "**/*"), recursive=True)):
        if not os.path.isfile(name) or os.path.getsize(name) > 5_000_000:
            continue
        try:
            with open(name, encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    if pattern.search(line):
                        hits.append(f"{name}:{number}: {line.rstrip()[:300]}")
        except UnicodeDecodeError:
            continue
        if len(hits) >= int(a.get("max_hits", 100)):
            break
    return hits


def t_stats_summary(a):
    values = [float(_num(v)) for v in a["values"]]
    out = {"count": len(values), "sum": sum(values), "mean": statistics.fmean(values), "median": statistics.median(values), "min": min(values), "max": max(values)}
    if len(values) > 1:
        out["stdev_sample"] = statistics.stdev(values)
        out["stdev_population"] = statistics.pstdev(values)
    return {k: round(v, 10) for k, v in out.items()}


_UNITS = {
    "length": {"m": 1, "km": 1000, "cm": 0.01, "mm": 0.001, "mi": 1609.344, "yd": 0.9144, "ft": 0.3048, "in": 0.0254, "nmi": 1852},
    "mass": {"kg": 1, "g": 0.001, "mg": 1e-6, "lb": 0.45359237, "oz": 0.028349523125, "t": 1000, "st": 6.35029318},
    "volume": {"l": 1, "ml": 0.001, "gal": 3.785411784, "qt": 0.946352946, "pt": 0.473176473, "cup": 0.2365882365, "floz": 0.0295735295625, "m3": 1000},
    "area": {"m2": 1, "km2": 1e6, "ft2": 0.09290304, "acre": 4046.8564224, "ha": 10000, "mi2": 2589988.110336},
    "speed": {"m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704, "kn": 1852 / 3600},
    "data": {"b": 1, "kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12, "kib": 1024, "mib": 1024**2, "gib": 1024**3, "tib": 1024**4},
}


def t_unit_convert(a):
    value, src, dst = float(_num(a["value"])), str(a["from"]).lower(), str(a["to"]).lower()
    temps = {"c", "f", "k"}
    if src in temps and dst in temps:
        celsius = value if src == "c" else (value - 32) * 5 / 9 if src == "f" else value - 273.15
        return round(celsius if dst == "c" else celsius * 9 / 5 + 32 if dst == "f" else celsius + 273.15, 10)
    for table in _UNITS.values():
        if src in table and dst in table:
            return round(value * table[src] / table[dst], 10)
    raise ValueError(f"cannot convert {src} to {dst}")


def t_percent_change(a):
    old, new = Fraction(str(_num(a["old"]))), Fraction(str(_num(a["new"])))
    if old == 0:
        raise ValueError("old value is zero")
    return _fmt(round((new - old) / abs(old) * 100, int(a.get("places", 4))))


def t_regex_extract(a):
    text = a.get("text")
    if text is None:
        with open(_path(a["path"]), encoding="utf-8") as handle:
            text = handle.read()
    flags = re.IGNORECASE if a.get("ignore_case") else 0
    return [m.groupdict() or (m.groups() if m.groups() else m.group(0)) for m in re.finditer(a["pattern"], text, flags | re.MULTILINE)][: int(a.get("limit", 200))]


def t_sort_records(a):
    records = list(a["records"])
    for key in reversed(a["keys"]):
        records.sort(key=lambda r: (_coerce(r.get(key["field"])) is None, _coerce(r.get(key["field"]))), reverse=bool(key.get("descending")))
    return records


def t_loan_payment(a):
    principal, rate, n = float(_num(a["principal"])), float(_num(a["annual_rate"])) / int(a.get("periods_per_year", 12)), int(a["periods"])
    payment = principal / n if rate == 0 else principal * rate / (1 - (1 + rate) ** -n)
    return {"payment": round(payment, 2), "total_paid": round(payment * n, 2), "total_interest": round(payment * n - principal, 2)}


def t_compound_growth(a):
    p, r, m, years = float(_num(a["principal"])), float(_num(a["annual_rate"])), int(a.get("compounds_per_year", 12)), float(_num(a["years"]))
    contribution = float(_num(a.get("contribution_per_period", 0)))
    balance = p * (1 + r / m) ** (m * years)
    if contribution:
        balance += contribution * (((1 + r / m) ** (m * years) - 1) / (r / m) if r else m * years)
    return round(balance, 2)


def t_round_money(a):
    mode = ROUND_HALF_EVEN if a.get("mode") == "half_even" else ROUND_HALF_UP
    return [str(Decimal(str(_num(v))).quantize(Decimal(1).scaleb(-int(a.get("places", 2))), rounding=mode)) for v in a["amounts"]]


def t_timezone_convert(a):
    moment = datetime.fromisoformat(a["datetime"])
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=ZoneInfo(a["from_zone"]))
    return moment.astimezone(ZoneInfo(a["to_zone"])).isoformat()


def t_haversine(a):
    lat1, lon1, lat2, lon2 = (math.radians(float(_num(a[k]))) for k in ("lat1", "lon1", "lat2", "lon2"))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    km = 2 * 6371.0088 * math.asin(math.sqrt(h))
    return {"km": round(km, 3), "mi": round(km / 1.609344, 3)}


def t_dedupe_lines(a):
    seen, out = set(), []
    for line in a["lines"]:
        key = line.strip().lower() if a.get("ignore_case_and_space") else line
        if key not in seen:
            seen.add(key)
            out.append(line)
    return {"kept": out, "removed": len(a["lines"]) - len(out)}


def t_text_stats(a):
    text = a.get("text")
    if text is None:
        with open(_path(a["path"]), encoding="utf-8") as handle:
            text = handle.read()
    words = re.findall(r"\b[\w'-]+\b", text)
    return {"characters": len(text), "words": len(words), "lines": text.count("\n") + (1 if text and not text.endswith("\n") else 0), "sentences": len(re.findall(r"[.!?]+(\s|$)", text))}


def t_diff_text(a):
    def lines(key):
        if a.get(key) is not None:
            return a[key].splitlines()
        with open(_path(a[key + "_path"]), encoding="utf-8") as handle:
            return handle.read().splitlines()

    return "\n".join(difflib.unified_diff(lines("old"), lines("new"), "old", "new", lineterm="", n=int(a.get("context", 2))))


def t_base64(a):
    if a["op"] == "encode":
        return base64.b64encode(a["text"].encode()).decode()
    return base64.b64decode(a["text"]).decode("utf-8", "replace")


def t_hash_text(a):
    algorithm = a.get("algorithm", "sha256")
    if algorithm not in ("md5", "sha1", "sha256", "sha512"):
        raise ValueError("algorithm must be md5, sha1, sha256 or sha512")
    data = a["text"].encode() if a.get("text") is not None else open(_path(a["path"]), "rb").read()
    return hashlib.new(algorithm, data).hexdigest()


def t_base_convert(a):
    return format(int(str(a["number"]), int(a.get("from_base", 10))), {2: "b", 8: "o", 10: "d", 16: "x"}[int(a.get("to_base", 10))])


def t_roman(a):
    pairs = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    value = a["value"]
    if isinstance(value, int) or str(value).isdigit():
        n, out = int(value), ""
        for number, letters in pairs:
            while n >= number:
                out, n = out + letters, n - number
        return out
    total, text = 0, str(value).upper()
    for number, letters in pairs:
        while text.startswith(letters):
            total, text = total + number, text[len(letters):]
    if text:
        raise ValueError("not a roman numeral")
    return total


def t_edit_distance(a):
    s, t = a["a"], a["b"]
    previous = list(range(len(t) + 1))
    for i, cs in enumerate(s, 1):
        current = [i]
        for j, ct in enumerate(t, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (cs != ct)))
        previous = current
    return {"distance": previous[-1], "similarity": round(difflib.SequenceMatcher(None, s, t).ratio(), 6)}


def t_list_files(a):
    out = []
    for name in sorted(glob.glob(a.get("glob", "**/*"), recursive=True)):
        if os.path.isfile(name):
            out.append({"path": name, "bytes": os.path.getsize(name)})
    return out[: int(a.get("limit", 500))]


def t_read_lines(a):
    with open(_path(a["path"]), encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    start, end = int(a.get("start", 1)), int(a.get("end", len(lines)))
    return {"total_lines": len(lines), "lines": {n: lines[n - 1] for n in range(max(start, 1), min(end, len(lines)) + 1)}}


def t_csv_join(a):
    left, right = _read_csv(a["left_path"]), _read_csv(a["right_path"])
    lk, rk = a["left_key"], a.get("right_key", a["left_key"])
    index = {}
    for row in right:
        index.setdefault(row[rk].strip(), []).append(row)
    out = []
    for row in left:
        matches = index.get(row[lk].strip(), [])
        if not matches and a.get("how", "inner") == "left":
            out.append(dict(row))
        for match in matches:
            out.append({**row, **{(k if k not in row else f"right_{k}"): v for k, v in match.items() if k != rk}})
    return {"rows": len(out), "data": out[: int(a.get("limit", 100))]}


def t_csv_pivot(a):
    rows = _read_csv(a["path"])
    table = {}
    for row in rows:
        cell = table.setdefault(row[a["row"]], {}).setdefault(row[a["column"]], Fraction(0))
        table[row[a["row"]]][row[a["column"]]] = cell + Fraction(str(_num(row[a["value"]])))
    return {r: {c: _fmt(v) for c, v in cols.items()} for r, cols in table.items()}


def t_json_to_csv(a):
    with open(_path(a["path"]), encoding="utf-8") as handle:
        data = json.load(handle)
    if a.get("query"):
        for part in a["query"].split("."):
            data = data[part]
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise ValueError("the JSON value must be an array of objects")
    columns = list(dict.fromkeys(k for item in data for k in item))
    with open(_path(a["output_path"]), "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(data)
    return f"wrote {len(data)} rows, columns {columns}"


def t_percentile(a):
    values = sorted(float(_num(v)) for v in a["values"])
    out = {}
    for p in a["percentiles"]:
        k = (len(values) - 1) * float(p) / 100
        f, c = math.floor(k), math.ceil(k)
        out[str(p)] = round(values[f] + (values[c] - values[f]) * (k - f), 10)
    return out


def t_correlation(a):
    x, y = [float(_num(v)) for v in a["x"]], [float(_num(v)) for v in a["y"]]
    return round(statistics.correlation(x, y), 10)


def t_linear_regression(a):
    x, y = [float(_num(v)) for v in a["x"]], [float(_num(v)) for v in a["y"]]
    fit = statistics.linear_regression(x, y)
    out = {"slope": round(fit.slope, 10), "intercept": round(fit.intercept, 10)}
    if a.get("predict_at") is not None:
        out["prediction"] = round(fit.slope * float(_num(a["predict_at"])) + fit.intercept, 10)
    return out


def t_moving_average(a):
    values, window = [float(_num(v)) for v in a["values"]], int(a["window"])
    return [round(sum(values[i - window + 1 : i + 1]) / window, 10) for i in range(window - 1, len(values))]


def t_histogram(a):
    values, bins = [float(_num(v)) for v in a["values"]], int(a.get("bins", 10))
    low, high = min(values), max(values)
    width = (high - low) / bins or 1
    counts = [0] * bins
    for v in values:
        counts[min(int((v - low) / width), bins - 1)] += 1
    return [{"from": round(low + i * width, 6), "to": round(low + (i + 1) * width, 6), "count": c} for i, c in enumerate(counts)]


def t_normalize_text(a):
    text = unicodedata.normalize(a.get("form", "NFKC"), a["text"])
    if a.get("strip_invisible", True):
        text = "".join(ch for ch in text if unicodedata.category(ch) not in ("Cf", "Cc") or ch in "\n\t")
    if a.get("collapse_whitespace", True):
        text = re.sub(r"[ \t]+", " ", text).strip()
    return text


def t_slugify(a):
    text = unicodedata.normalize("NFKD", a["text"]).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", a.get("separator", "-"), text.lower()).strip(a.get("separator", "-"))


def t_url_parse(a):
    parts = urllib.parse.urlsplit(a["url"])
    return {"scheme": parts.scheme, "host": parts.hostname, "port": parts.port, "path": parts.path, "query": urllib.parse.parse_qs(parts.query), "fragment": parts.fragment}


def t_validate_email(a):
    pattern = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
    return {e: bool(pattern.match(e)) and ".." not in e.split("@")[0] for e in a["emails"]}


def t_iban_check(a):
    out = {}
    for iban in a["ibans"]:
        s = re.sub(r"\s", "", iban).upper()
        digits = "".join(str(int(ch, 36)) for ch in s[4:] + s[:4]) if re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", s) else ""
        out[iban] = bool(digits) and int(digits) % 97 == 1
    return out


def t_luhn_check(a):
    out = {}
    for number in a["numbers"]:
        digits = [int(d) for d in re.sub(r"\D", "", str(number))]
        total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(reversed(digits)))
        out[str(number)] = bool(digits) and total % 10 == 0
    return out


def t_isbn_check(a):
    out = {}
    for isbn in a["isbns"]:
        s = re.sub(r"[-\s]", "", str(isbn)).upper()
        if re.fullmatch(r"\d{9}[\dX]", s):
            ok = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(s)) % 11 == 0
        elif re.fullmatch(r"\d{13}", s):
            ok = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(s)) % 10 == 0
        else:
            ok = False
        out[str(isbn)] = ok
    return out


def t_ip_cidr(a):
    network = ipaddress.ip_network(a["cidr"], strict=False)
    out = {"network": str(network.network_address), "broadcast": str(network.broadcast_address), "prefix": network.prefixlen, "addresses": network.num_addresses}
    if a.get("contains"):
        out["contains"] = {ip: ipaddress.ip_address(ip) in network for ip in a["contains"]}
    return out


def t_semver_compare(a):
    def key(v):
        core, _, pre = str(v).lstrip("vV").partition("-")
        nums = [int(x) for x in core.split("+")[0].split(".")]
        return (nums + [0] * (3 - len(nums)), not pre, [(0, int(p)) if p.isdigit() else (1, p) for p in pre.split(".")] if pre else [])

    return sorted(a["versions"], key=key, reverse=bool(a.get("descending")))


def t_gcd_lcm(a):
    values = [int(_num(v)) for v in a["values"]]
    return {"gcd": math.gcd(*values), "lcm": math.lcm(*values)}


def t_prime_factors(a):
    n, out, d = int(_num(a["n"])), [], 2
    if n < 2:
        raise ValueError("n must be at least 2")
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    return out + ([n] if n > 1 else [])


def t_matrix_multiply(a):
    x, y = a["a"], a["b"]
    if len(x[0]) != len(y):
        raise ValueError("inner dimensions differ")
    return [[_fmt(sum(Fraction(str(x[i][k])) * Fraction(str(y[k][j])) for k in range(len(y)))) for j in range(len(y[0]))] for i in range(len(x))]


def t_solve_linear(a):
    m = [[Fraction(str(v)) for v in row] + [Fraction(str(b))] for row, b in zip(a["coefficients"], a["constants"])]
    n = len(m)
    for col in range(n):
        pivot = next((r for r in range(col, n) if m[r][col] != 0), None)
        if pivot is None:
            raise ValueError("the system has no unique solution")
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(n):
            if r != col and m[r][col] != 0:
                factor = m[r][col] / m[col][col]
                m[r] = [rv - factor * cv for rv, cv in zip(m[r], m[col])]
    return [_fmt(m[i][n] / m[i][i]) for i in range(n)]


def t_amortization(a):
    principal, rate, n = Decimal(str(_num(a["principal"]))), Decimal(str(_num(a["annual_rate"]))) / 12, int(a["months"])
    payment = (principal / n if rate == 0 else principal * rate / (1 - (1 + rate) ** -n)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    rows, balance = [], principal
    for month in range(1, n + 1):
        interest = (balance * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)
        pay = balance + interest if month == n else payment
        balance -= pay - interest
        rows.append({"month": month, "payment": str(pay), "interest": str(interest), "principal": str(pay - interest), "balance": str(balance)})
    return rows[: int(a.get("limit", n))]


def t_progressive_tax(a):
    income, tax, rows = Fraction(str(_num(a["income"]))), Fraction(0), []
    brackets = sorted(a["brackets"], key=lambda b: _num(b["from"]))
    for i, bracket in enumerate(brackets):
        low = Fraction(str(_num(bracket["from"])))
        high = Fraction(str(_num(brackets[i + 1]["from"]))) if i + 1 < len(brackets) else None
        portion = max(Fraction(0), (min(income, high) if high is not None else income) - low)
        tax += portion * Fraction(str(_num(bracket["rate"])))
        rows.append({"from": _fmt(low), "taxed": _fmt(portion)})
    return {"tax": _fmt(round(tax, 2)), "effective_rate": _fmt(round(tax / income, 6)) if income else "0", "brackets": rows}


def t_split_bill(a):
    total = Decimal(str(_num(a["total"])))
    weights = {name: Decimal(str(_num(w))) for name, w in a["weights"].items()}
    shares = {name: (total * w / sum(weights.values())).quantize(Decimal("0.01"), ROUND_HALF_UP) for name, w in weights.items()}
    drift = total - sum(shares.values())
    first = next(iter(shares))
    shares[first] += drift
    return {name: str(v) for name, v in shares.items()}


def t_word_frequency(a):
    text = a.get("text")
    if text is None:
        with open(_path(a["path"]), encoding="utf-8") as handle:
            text = handle.read()
    words = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'-]*", text)]
    stop = set(a.get("stopwords", []))
    counts = {}
    for w in words:
        if w not in stop:
            counts[w] = counts.get(w, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[: int(a.get("top", 20))]


# ---------------------------------------------------------------------------------------------------------------
# The catalog: (name, one-line summary for the lazy index, full description, input schema, implementation).
# Order matters: --n N offers the first N, so the general data tools come first and the specialised ones later.

PATH = {"type": "string", "description": "Path to the file, relative to the working directory or absolute."}
NUMS = {"type": "array", "items": {"type": ["number", "string"]}, "description": "The numbers; strings like '$1,200.50' or '12%' are parsed."}

CATALOG = [
    ("calc", "Exact arithmetic on an expression (no float error).",
     "Evaluate an arithmetic expression exactly with rational arithmetic, so there is no floating-point error. Supports numbers, + - * / // % **, parentheses, abs(x), min(...), max(...) and round(x, places) with halves rounded up. Returns the exact decimal value (to 12 places if it does not terminate). Use for any money, ratio or unit arithmetic. Example: round(1249.99 * 0.0825 + 15, 2).",
     {"type": "object", "properties": {"expression": {"type": "string", "description": "The arithmetic expression to evaluate."}}, "required": ["expression"]}, t_calc),
    ("csv_query", "Filter, sort and select rows of a CSV file.",
     "Read a CSV (or TSV/semicolon/pipe-delimited) file with a header row and return the rows that satisfy every condition in `where`, optionally sorted and restricted to some columns. Numbers formatted like '$1,200.50' or '15%' compare numerically. Returns {matched, rows} with at most `limit` rows.",
     {"type": "object", "properties": {"path": PATH, "where": WHERE_SCHEMA, "columns": {"type": "array", "items": {"type": "string"}, "description": "Columns to return; all when omitted."},
      "sort_by": {"type": "string", "description": "Column to sort by."}, "descending": {"type": "boolean", "description": "Sort descending; default false."},
      "limit": {"type": "integer", "description": "Maximum rows returned; default 50."}, "delimiter": {"type": "string", "description": "Field delimiter; sniffed when omitted."}}, "required": ["path"]}, t_csv_query),
    ("csv_aggregate", "Sum/mean/min/max/count a CSV column, optionally grouped.",
     "Aggregate one column of a CSV file exactly (rational arithmetic), optionally only over rows matching `where` and grouped by another column. Blank cells are skipped. Returns a mapping from group value (or '(all)') to the result.",
     {"type": "object", "properties": {"path": PATH, "op": {"type": "string", "enum": ["sum", "mean", "min", "max", "count"], "description": "The aggregate to compute."},
      "column": {"type": "string", "description": "Column to aggregate (not needed for count)."}, "group_by": {"type": "string", "description": "Column whose values define the groups."},
      "where": WHERE_SCHEMA, "delimiter": {"type": "string", "description": "Field delimiter; sniffed when omitted."}}, "required": ["path", "op"]}, t_csv_aggregate),
    ("date_math", "Add days/months, diff dates, weekdays, business days.",
     "Calendar arithmetic on ISO dates (YYYY-MM-DD). Operations: add_days (date + days), diff_days (other_date - date, in days), weekday (name of the day), business_days (signed count of weekdays after date up to and including other_date, skipping holidays), add_business_days (move date forward/back by `days` weekdays, skipping holidays), add_months (same day number, clamped to the month's last day).",
     {"type": "object", "properties": {"op": {"type": "string", "enum": ["add_days", "diff_days", "weekday", "business_days", "add_business_days", "add_months"]},
      "date": {"type": "string", "description": "Start date, YYYY-MM-DD."}, "other_date": {"type": "string", "description": "End date for diff_days and business_days."},
      "days": {"type": "integer", "description": "Days to add (may be negative)."}, "months": {"type": "integer", "description": "Months to add (may be negative)."},
      "holidays": {"type": "array", "items": {"type": "string"}, "description": "Dates (YYYY-MM-DD) that are not business days."}}, "required": ["op", "date"]}, t_date_math),
    ("json_query", "Read a value from a JSON file by a dotted path.",
     "Load a JSON file and return the value at a dotted path such as `orders[3].items` or `config.limits.daily`. Array elements are addressed with [index]. An empty query returns the whole document.",
     {"type": "object", "properties": {"path": PATH, "query": {"type": "string", "description": "Dotted path, e.g. 'accounts[0].balance'. Empty for the whole file."}}, "required": ["path"]}, t_json_query),
    ("file_search", "Regex search across files (like grep -rn).",
     "Search text files matching a glob for lines that match a regular expression and return 'file:line: text' hits, in file order. Binary files and files over 5 MB are skipped.",
     {"type": "object", "properties": {"pattern": {"type": "string", "description": "Python regular expression."}, "glob": {"type": "string", "description": "Files to search, e.g. '**/*.csv'; default every file."},
      "case_sensitive": {"type": "boolean", "description": "Default false."}, "max_hits": {"type": "integer", "description": "Stop after this many hits; default 100."}}, "required": ["pattern"]}, t_file_search),
    ("csv_describe", "Row count, columns and column types of a CSV.",
     "Profile a CSV file: number of rows and, per column, whether it is numeric, how many blank cells and distinct values it has, and an example value. Use before querying an unfamiliar file.",
     {"type": "object", "properties": {"path": PATH, "delimiter": {"type": "string", "description": "Field delimiter; sniffed when omitted."}}, "required": ["path"]}, t_csv_describe),
    ("stats_summary", "Count, sum, mean, median, min, max, stdev of numbers.",
     "Descriptive statistics of a list of numbers: count, sum, mean, median, min, max, and sample and population standard deviation (when there are at least two values).",
     {"type": "object", "properties": {"values": NUMS}, "required": ["values"]}, t_stats_summary),
    ("unit_convert", "Convert length, mass, volume, area, speed, data, temperature.",
     "Convert a value between units of the same kind. Units: length m km cm mm mi yd ft in nmi; mass kg g mg lb oz t st; volume l ml gal qt pt cup floz m3 (US customary); area m2 km2 ft2 acre ha mi2; speed m/s km/h mph kn; data b kb mb gb tb kib mib gib tib; temperature c f k.",
     {"type": "object", "properties": {"value": {"type": ["number", "string"]}, "from": {"type": "string", "description": "Source unit symbol."}, "to": {"type": "string", "description": "Target unit symbol."}}, "required": ["value", "from", "to"]}, t_unit_convert),
    ("percent_change", "Exact percent change from an old to a new value.",
     "Percent change from `old` to `new`, (new - old) / |old| * 100, computed exactly and rounded half-up to `places` decimals.",
     {"type": "object", "properties": {"old": {"type": ["number", "string"]}, "new": {"type": ["number", "string"]}, "places": {"type": "integer", "description": "Decimal places; default 4."}}, "required": ["old", "new"]}, t_percent_change),
    ("regex_extract", "Extract all regex matches/groups from text or a file.",
     "Return every match of a regular expression in a text or a file (multiline mode). With named groups each match is a mapping, with plain groups a list, otherwise the matched text.",
     {"type": "object", "properties": {"pattern": {"type": "string"}, "text": {"type": "string", "description": "Text to search; give this or path."}, "path": PATH,
      "ignore_case": {"type": "boolean"}, "limit": {"type": "integer", "description": "Maximum matches; default 200."}}, "required": ["pattern"]}, t_regex_extract),
    ("sort_records", "Stable multi-key sort of a list of records.",
     "Sort a list of JSON objects by one or more keys, each ascending or descending, with numeric-looking values compared as numbers and missing values last. The sort is stable.",
     {"type": "object", "properties": {"records": {"type": "array", "items": {"type": "object"}}, "keys": {"type": "array", "description": "Sort keys in priority order.",
      "items": {"type": "object", "properties": {"field": {"type": "string"}, "descending": {"type": "boolean"}}, "required": ["field"]}}}, "required": ["records", "keys"]}, t_sort_records),
    ("loan_payment", "Level payment, total paid and interest for a loan.",
     "Payment per period of a fully amortising loan, with total paid and total interest, rounded to cents.",
     {"type": "object", "properties": {"principal": {"type": ["number", "string"]}, "annual_rate": {"type": ["number", "string"], "description": "Annual rate as a fraction (0.065) or percent string ('6.5%')."},
      "periods": {"type": "integer", "description": "Number of payments."}, "periods_per_year": {"type": "integer", "description": "Default 12."}}, "required": ["principal", "annual_rate", "periods"]}, t_loan_payment),
    ("compound_growth", "Future value with compounding and contributions.",
     "Future value of a principal compounded `compounds_per_year` times a year for `years` years, plus an optional contribution at the end of every period. Rounded to cents.",
     {"type": "object", "properties": {"principal": {"type": ["number", "string"]}, "annual_rate": {"type": ["number", "string"]}, "years": {"type": ["number", "string"]},
      "compounds_per_year": {"type": "integer", "description": "Default 12."}, "contribution_per_period": {"type": ["number", "string"], "description": "Default 0."}}, "required": ["principal", "annual_rate", "years"]}, t_compound_growth),
    ("round_money", "Round amounts half-up or half-even (banker's).",
     "Round each amount to `places` decimals with an explicit rule: half_up (0.125 -> 0.13) or half_even, banker's rounding (0.125 -> 0.12). Exact decimal arithmetic; returns strings.",
     {"type": "object", "properties": {"amounts": NUMS, "places": {"type": "integer", "description": "Default 2."}, "mode": {"type": "string", "enum": ["half_up", "half_even"], "description": "Default half_up."}}, "required": ["amounts"]}, t_round_money),
    ("timezone_convert", "Convert a datetime between IANA time zones (DST-aware).",
     "Convert an ISO datetime from one IANA time zone (e.g. America/Chicago) to another, applying daylight saving rules. A datetime that already carries an offset ignores from_zone.",
     {"type": "object", "properties": {"datetime": {"type": "string", "description": "ISO datetime, e.g. 2026-03-08T01:30:00."}, "from_zone": {"type": "string"}, "to_zone": {"type": "string"}}, "required": ["datetime", "to_zone"]}, t_timezone_convert),
    ("haversine_distance", "Great-circle distance between two lat/lon points.",
     "Great-circle distance between two points given in decimal degrees, in kilometres and statute miles (mean Earth radius 6371.0088 km).",
     {"type": "object", "properties": {k: {"type": ["number", "string"]} for k in ("lat1", "lon1", "lat2", "lon2")}, "required": ["lat1", "lon1", "lat2", "lon2"]}, t_haversine),
    ("dedupe_lines", "Remove duplicate lines, keeping first occurrences.",
     "Remove repeated lines from a list, keeping the first occurrence of each and the original order; optionally compare ignoring case and surrounding whitespace.",
     {"type": "object", "properties": {"lines": {"type": "array", "items": {"type": "string"}}, "ignore_case_and_space": {"type": "boolean"}}, "required": ["lines"]}, t_dedupe_lines),
    ("text_stats", "Character, word, line and sentence counts.",
     "Count characters, words, lines and sentences in a text or a file.",
     {"type": "object", "properties": {"text": {"type": "string"}, "path": PATH}}, t_text_stats),
    ("diff_text", "Unified diff between two texts or files.",
     "Unified diff of two texts (old, new) or two files (old_path, new_path), with `context` lines of context.",
     {"type": "object", "properties": {"old": {"type": "string"}, "new": {"type": "string"}, "old_path": PATH, "new_path": PATH, "context": {"type": "integer", "description": "Default 2."}}}, t_diff_text),
    ("base64", "Base64 encode or decode text.",
     "Encode UTF-8 text as base64, or decode base64 to UTF-8 text.",
     {"type": "object", "properties": {"op": {"type": "string", "enum": ["encode", "decode"]}, "text": {"type": "string"}}, "required": ["op", "text"]}, t_base64),
    ("hash_text", "MD5/SHA-1/SHA-256/SHA-512 digest of text or a file.",
     "Hex digest of a UTF-8 text or of a file's bytes.",
     {"type": "object", "properties": {"text": {"type": "string"}, "path": PATH, "algorithm": {"type": "string", "enum": ["md5", "sha1", "sha256", "sha512"], "description": "Default sha256."}}}, t_hash_text),
    ("base_convert", "Convert an integer between bases 2, 8, 10, 16.",
     "Convert an integer written in `from_base` (2-36) to base 2, 8, 10 or 16.",
     {"type": "object", "properties": {"number": {"type": "string"}, "from_base": {"type": "integer"}, "to_base": {"type": "integer", "enum": [2, 8, 10, 16]}}, "required": ["number"]}, t_base_convert),
    ("roman_numeral", "Convert to or from Roman numerals.",
     "Convert a positive integer to a Roman numeral, or a Roman numeral to an integer.",
     {"type": "object", "properties": {"value": {"type": ["integer", "string"]}}, "required": ["value"]}, t_roman),
    ("edit_distance", "Levenshtein distance and similarity of two strings.",
     "Levenshtein edit distance between two strings, and difflib's similarity ratio (0-1).",
     {"type": "object", "properties": {"a": {"type": "string"}, "b": {"type": "string"}}, "required": ["a", "b"]}, t_edit_distance),
    ("list_files", "List files matching a glob, with sizes.",
     "List the files matching a glob pattern (recursive with **), sorted, with their sizes in bytes.",
     {"type": "object", "properties": {"glob": {"type": "string", "description": "Default '**/*'."}, "limit": {"type": "integer", "description": "Default 500."}}}, t_list_files),
    ("read_lines", "Read a numbered range of lines from a file.",
     "Return lines start..end (1-based, inclusive) of a text file, keyed by line number, with the file's total line count.",
     {"type": "object", "properties": {"path": PATH, "start": {"type": "integer"}, "end": {"type": "integer"}}, "required": ["path"]}, t_read_lines),
    ("csv_join", "Join two CSV files on a key column.",
     "Inner or left join of two CSV files on a key column (whitespace-trimmed). Right-side columns that clash are prefixed with right_.",
     {"type": "object", "properties": {"left_path": PATH, "right_path": PATH, "left_key": {"type": "string"}, "right_key": {"type": "string", "description": "Default: same as left_key."},
      "how": {"type": "string", "enum": ["inner", "left"]}, "limit": {"type": "integer", "description": "Default 100."}}, "required": ["left_path", "right_path", "left_key"]}, t_csv_join),
    ("csv_pivot", "Pivot-table sum of a CSV value by row and column keys.",
     "Sum a numeric CSV column into a table keyed by the values of one column (rows) and another (columns), exactly.",
     {"type": "object", "properties": {"path": PATH, "row": {"type": "string"}, "column": {"type": "string"}, "value": {"type": "string"}}, "required": ["path", "row", "column", "value"]}, t_csv_pivot),
    ("json_to_csv", "Write a JSON array of objects to a CSV file.",
     "Convert a JSON array of objects (optionally at a dotted key) to a CSV file with the union of keys as columns.",
     {"type": "object", "properties": {"path": PATH, "output_path": {"type": "string"}, "query": {"type": "string"}}, "required": ["path", "output_path"]}, t_json_to_csv),
    ("percentile", "Percentiles of numbers (linear interpolation).",
     "Percentiles of a list of numbers with linear interpolation between closest ranks.",
     {"type": "object", "properties": {"values": NUMS, "percentiles": {"type": "array", "items": {"type": "number"}, "description": "e.g. [25, 50, 90]."}}, "required": ["values", "percentiles"]}, t_percentile),
    ("correlation", "Pearson correlation of two number lists.",
     "Pearson correlation coefficient of two equal-length lists.",
     {"type": "object", "properties": {"x": NUMS, "y": NUMS}, "required": ["x", "y"]}, t_correlation),
    ("linear_regression", "Least-squares line fit, with optional prediction.",
     "Ordinary least-squares fit y = slope * x + intercept, and optionally the fitted value at predict_at.",
     {"type": "object", "properties": {"x": NUMS, "y": NUMS, "predict_at": {"type": ["number", "string"]}}, "required": ["x", "y"]}, t_linear_regression),
    ("moving_average", "Trailing moving average of a series.",
     "Trailing simple moving average with the given window; the result has len(values) - window + 1 entries.",
     {"type": "object", "properties": {"values": NUMS, "window": {"type": "integer"}}, "required": ["values", "window"]}, t_moving_average),
    ("histogram", "Equal-width histogram counts.",
     "Count values into `bins` equal-width bins between the minimum and maximum (the maximum falls in the last bin).",
     {"type": "object", "properties": {"values": NUMS, "bins": {"type": "integer", "description": "Default 10."}}, "required": ["values"]}, t_histogram),
    ("normalize_text", "Unicode-normalise text, strip invisible chars.",
     "Unicode normalisation (NFC/NFD/NFKC/NFKD), removal of invisible format and control characters (keeping newlines and tabs), and whitespace collapsing.",
     {"type": "object", "properties": {"text": {"type": "string"}, "form": {"type": "string", "enum": ["NFC", "NFD", "NFKC", "NFKD"]}, "strip_invisible": {"type": "boolean"}, "collapse_whitespace": {"type": "boolean"}}, "required": ["text"]}, t_normalize_text),
    ("slugify", "Make a lowercase ASCII URL slug.",
     "Turn text into a lowercase ASCII slug: accents removed, runs of other characters replaced by the separator.",
     {"type": "object", "properties": {"text": {"type": "string"}, "separator": {"type": "string", "description": "Default '-'."}}, "required": ["text"]}, t_slugify),
    ("url_parse", "Split a URL into scheme, host, path, query.",
     "Parse a URL into scheme, host, port, path, query parameters (as lists) and fragment.",
     {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}, t_url_parse),
    ("validate_email", "Check email address syntax.",
     "Check whether each address is syntactically valid (local part and dotted domain). Does not check that the mailbox exists.",
     {"type": "object", "properties": {"emails": {"type": "array", "items": {"type": "string"}}}, "required": ["emails"]}, t_validate_email),
    ("iban_check", "Validate IBAN checksums (mod 97).",
     "Validate the ISO 13616 mod-97 checksum of each IBAN (spaces allowed).",
     {"type": "object", "properties": {"ibans": {"type": "array", "items": {"type": "string"}}}, "required": ["ibans"]}, t_iban_check),
    ("luhn_check", "Validate Luhn checksums (cards, IMEIs).",
     "Validate the Luhn checksum of each number (non-digits ignored).",
     {"type": "object", "properties": {"numbers": {"type": "array", "items": {"type": ["string", "integer"]}}}, "required": ["numbers"]}, t_luhn_check),
    ("isbn_check", "Validate ISBN-10 and ISBN-13 check digits.",
     "Validate the check digit of each ISBN-10 or ISBN-13 (hyphens and spaces allowed).",
     {"type": "object", "properties": {"isbns": {"type": "array", "items": {"type": "string"}}}, "required": ["isbns"]}, t_isbn_check),
    ("ip_cidr", "CIDR range details and IP membership.",
     "Network address, broadcast address, prefix length and size of an IPv4/IPv6 CIDR block, and whether given addresses fall inside it.",
     {"type": "object", "properties": {"cidr": {"type": "string"}, "contains": {"type": "array", "items": {"type": "string"}}}, "required": ["cidr"]}, t_ip_cidr),
    ("semver_sort", "Sort version strings by semantic versioning.",
     "Sort version strings by SemVer precedence (pre-releases before their release; build metadata ignored).",
     {"type": "object", "properties": {"versions": {"type": "array", "items": {"type": "string"}}, "descending": {"type": "boolean"}}, "required": ["versions"]}, t_semver_compare),
    ("gcd_lcm", "Greatest common divisor and least common multiple.",
     "GCD and LCM of a list of integers.",
     {"type": "object", "properties": {"values": NUMS}, "required": ["values"]}, t_gcd_lcm),
    ("prime_factors", "Prime factorisation of an integer.",
     "Prime factors of an integer n >= 2, with multiplicity, ascending.",
     {"type": "object", "properties": {"n": {"type": ["integer", "string"]}}, "required": ["n"]}, t_prime_factors),
    ("matrix_multiply", "Exact product of two matrices.",
     "Exact product of two matrices given as lists of rows.",
     {"type": "object", "properties": {"a": {"type": "array", "items": {"type": "array"}}, "b": {"type": "array", "items": {"type": "array"}}}, "required": ["a", "b"]}, t_matrix_multiply),
    ("solve_linear_system", "Exactly solve a square linear system Ax = b.",
     "Solve a square system of linear equations exactly by Gauss-Jordan elimination over the rationals.",
     {"type": "object", "properties": {"coefficients": {"type": "array", "items": {"type": "array"}}, "constants": {"type": "array"}}, "required": ["coefficients", "constants"]}, t_solve_linear),
    ("amortization_schedule", "Month-by-month loan amortization table.",
     "Monthly amortization schedule (payment, interest, principal, balance) rounded to cents each month, with the last payment absorbing rounding.",
     {"type": "object", "properties": {"principal": {"type": ["number", "string"]}, "annual_rate": {"type": ["number", "string"]}, "months": {"type": "integer"}, "limit": {"type": "integer"}}, "required": ["principal", "annual_rate", "months"]}, t_amortization),
    ("progressive_tax", "Tax owed under marginal brackets.",
     "Tax on an income under marginal brackets, each {from, rate}: the rate applies to the part of income from that bracket's start up to the next bracket's start.",
     {"type": "object", "properties": {"income": {"type": ["number", "string"]}, "brackets": {"type": "array", "items": {"type": "object", "properties": {"from": {"type": ["number", "string"]}, "rate": {"type": ["number", "string"]}}, "required": ["from", "rate"]}}}, "required": ["income", "brackets"]}, t_progressive_tax),
    ("split_amount", "Split a total by weights, cents summing exactly.",
     "Split a total among people by weights, rounding each share to cents half-up and giving any rounding remainder to the first person so the shares sum to the total.",
     {"type": "object", "properties": {"total": {"type": ["number", "string"]}, "weights": {"type": "object", "description": "Name -> weight, e.g. {\"Ana\": 2, \"Ben\": 1}."}}, "required": ["total", "weights"]}, t_split_bill),
    ("word_frequency", "Most frequent words in a text or file.",
     "Count word occurrences (case-insensitive) in a text or a file, excluding stopwords, and return the top ones.",
     {"type": "object", "properties": {"text": {"type": "string"}, "path": PATH, "stopwords": {"type": "array", "items": {"type": "string"}}, "top": {"type": "integer", "description": "Default 20."}}}, t_word_frequency),
]

# ---------------------------------------------------------------------------------------------------------------
# MCP


def schema_of(entry):
    name, _summary, description, input_schema, _fn = entry
    return {"name": name, "description": description, "inputSchema": input_schema}


def run_tool(entry, arguments):
    name, _s, _d, input_schema, fn = entry
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be an object")
    missing = [key for key in input_schema.get("required", []) if key not in arguments]
    if missing:
        raise ValueError(f"missing required argument(s) {missing}; schema: {json.dumps(input_schema)}")
    result = fn(arguments)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, default=str)


def lazy_tools(tools):
    index = "\n".join(f"- {name}: {summary}" for name, summary, _d, _s, _f in tools)
    return [
        {"name": "load_tool",
         "description": "Load the full description and parameter schema of one of these tools, so you can call it with call_tool. Load a tool before its first call_tool. Available tools:\n" + index,
         "inputSchema": {"type": "object", "properties": {"name": {"type": "string", "description": "Tool name from the list."}}, "required": ["name"]}},
        {"name": "call_tool",
         "description": "Run a tool you have loaded with load_tool, passing its arguments as described in its schema.",
         "inputSchema": {"type": "object", "properties": {"name": {"type": "string", "description": "Tool name."}, "arguments": {"type": "object", "description": "The tool's arguments."}}, "required": ["name", "arguments"]}},
    ]


def main():
    args = sys.argv[1:]
    if len(args) != 4 or args[0] != "--mode" or args[1] not in ("eager", "lazy") or args[2] != "--n" or not args[3].isdigit() or not 1 <= int(args[3]) <= len(CATALOG):
        sys.exit(f"usage: tool_server.py --mode eager|lazy --n <1 to {len(CATALOG)}>, not {' '.join(args)!r}")
    mode, n = args[1], int(args[3])
    tools = CATALOG[:n]
    by_name = {entry[0]: entry for entry in tools}
    loaded = set()

    def call(params):
        name, arguments = params.get("name"), params.get("arguments") or {}
        if mode == "eager":
            if name not in by_name:
                raise ValueError(f"no tool {name!r}")
            return run_tool(by_name[name], arguments)
        if name == "load_tool":
            target = arguments.get("name")
            if target not in by_name:
                raise ValueError(f"no tool {target!r}; available: {', '.join(by_name)}")
            loaded.add(target)
            return json.dumps(schema_of(by_name[target]), ensure_ascii=False)
        if name == "call_tool":
            target = arguments.get("name")
            if target not in by_name:
                raise ValueError(f"no tool {target!r}; available: {', '.join(by_name)}")
            if target not in loaded:
                raise ValueError(f"load {target} with load_tool before calling it")
            return run_tool(by_name[target], arguments.get("arguments") or {})
        raise ValueError(f"no tool {name!r}")

    def answer(request):
        method, params = request["method"], request.get("params") or {}
        if method == "initialize":
            return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "tools", "version": "1.0.0"}}
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": [schema_of(e) for e in tools] if mode == "eager" else lazy_tools(tools)}
        if method == "tools/call":
            try:
                text, failed = call(params), False
            except Exception as error:  # a tool error goes back to the model, never crashes the server
                text, failed = f"error: {type(error).__name__}: {error}", True
            return {"content": [{"type": "text", "text": text}], "isError": failed}
        raise LookupError(method)

    for line in sys.stdin:
        if not line.strip():
            continue
        request = json.loads(line)
        if "id" not in request:
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
        except LookupError as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
        print(json.dumps(reply, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
