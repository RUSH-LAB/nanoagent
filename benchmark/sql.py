"""SQL for the simulated data warehouses (apps/google-cloud, apps/snowflake, apps/databricks): one small typed evaluator, no database.

sqlite3 answers without an error where these warehouses refuse or differ: 7 / 2, a DATE compared with a text, a sum of NUMERIC, a column that is
neither grouped nor aggregated, an unknown "name" read as a text. Here every expression has a type before a row is read, and what is not supported
is refused by name with the nearest thing that works (:class:`SqlError`), never approximated.

:func:`run` takes one statement, a :class:`Dialect` (BIGQUERY, SNOWFLAKE, DATABRICKS), and the app's ``catalog``, a function from the parts of a
table's name to its :class:`Table`. It changes nothing: for INSERT, UPDATE and DELETE the :class:`Result` holds the rows the table is to have, for
the app to keep. "Now" is given; work is counted in rows (LIMIT), never timed.

Supported: SELECT with WITH, joins with ON, WHERE, GROUP BY (also ALL), HAVING, QUALIFY, ORDER BY, LIMIT, OFFSET, DISTINCT, subqueries, UNION,
window functions without a frame, and the functions below. Not supported: the words in REFUSED and NEAREST, scripts, NaN and infinity.

Types are INT, FLOAT, STR, BOOL, DATE, DATETIME (without a zone), TIMESTAMP (UTC), ("DEC", precision, scale), and NULL. Their rules are the makers',
read on 2026-12-25:

  * BigQuery: github.com/google/googlesql, docs/, at 0a80a3b9: operators, conversion_rules, conversion_functions, query-syntax, lexical,
    window-function-calls, format-elements, date_, datetime_ and timestamp_functions, string_ and mathematical_functions.
  * Snowflake: docs.snowflake.com/en/sql-reference: operators-arithmetic, data-type-conversion, identifiers-syntax, constructs/order-by and group-by,
    operators-query, functions-date-time, date-time-input-output, functions/avg, datediff, greatest, listagg, substr, split_part, to_boolean.
  * Databricks: docs.databricks.com/aws/en/sql/language-manual: sql-ref-datatype-rules, sql-ref-name-resolution, functions/slashsign, avg, sum, round,
    datediff, datediff3, dateadd, date_trunc, trunc, extract, ltrim, split_part, data-types/decimal-type and string-type.

Ours, where those pages settle nothing: APPROX_ functions are exact, and rows without an order keep the table's; the sum of FLOATs is exact, rounded
once; every integer has the dialect's widest type, so no SMALLINT or TINYINT overflows; a FLOAT literal beside a NUMERIC is read as NUMERIC in
BigQuery; Databricks's decimal quotient is typed by Spark's rule; Snowflake's session parameters keep their defaults.
"""

import calendar
import decimal
import difflib
import math
import operator
import re
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_CEILING, ROUND_DOWN, ROUND_FLOOR, ROUND_HALF_UP, Decimal
from fractions import Fraction
from functools import partial, reduce
from itertools import groupby
from types import SimpleNamespace
from typing import Any, NamedTuple

LIMIT = 2_000_000  # rows read, joined, sorted or put in a window by one statement
LONGEST = 100_000  # characters of one text
RESERVED = set("""ALL AND AS ASC BETWEEN BY CASE CROSS DESC DISTINCT ELSE END EXCEPT EXISTS FALSE FETCH FROM FULL GROUP HAVING ILIKE IN INNER INTERSECT IS JOIN LATERAL LEFT LIKE
    LIMIT MINUS NATURAL NOT NULL OFFSET ON OR ORDER OUTER OVER PARTITION PIVOT QUALIFY RIGHT SELECT SET TABLESAMPLE THEN TRUE UNION UNPIVOT USING WHEN WHERE WINDOW WITH""".split())
NUMBERS, DATES = ("INT", "FLOAT", "DEC"), ("DATE", "DATETIME", "TIMESTAMP")
MICRO = timedelta(microseconds=1)
UNITS = {"MICROSECOND": 1, "MILLISECOND": 1000, "SECOND": 10**6, "MINUTE": 60 * 10**6, "HOUR": 3600 * 10**6, "DAY": 86400 * 10**6}
MONTHLY = {"YEAR": 12, "QUARTER": 3, "MONTH": 1}
WEEKDAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
SPANS = {**{unit: size * MICRO for unit, size in UNITS.items()}, **{f"WEEK {day}": timedelta(7) for day in WEEKDAYS}}  # a week's part names the day it begins on
STARTS = {f"WEEK {day}": datetime.min + timedelta(at) for at, day in enumerate(WEEKDAYS)}  # the first of them; January 1 of the year 1 was a Monday


class SqlError(Exception):
    """What is wrong with the statement, and what to write instead."""


class Unsupported(SqlError):
    """What the maker's own system can read and this one cannot, so that no TRY_CAST takes it for a NULL."""


class Space(SimpleNamespace):
    """A query or a statement, read or ready to run; equal only to itself, so that an expression with a subquery can be a key."""

    __eq__, __hash__ = object.__eq__, object.__hash__


class Name(str):
    """An identifier, equal to another without regard to case, or as Snowflake resolves it; ``shown`` is how it is written."""

    shown: str

    def __new__(cls, shown: str, key: str | None = None) -> "Name":
        name = super().__new__(cls, shown.casefold() if key is None else key)
        name.shown = shown
        return name


class Column(NamedTuple):
    name: Name
    type: Any
    required: bool = False


class Table(NamedTuple):
    columns: list[Column]
    rows: list[tuple]


class Result(NamedTuple):
    """``kind`` is SELECT, INSERT, UPDATE or DELETE; ``rows`` a SELECT's answer, or all that the table ``path`` is to hold, and ``affected`` how many of
    them are new, changed or gone."""

    kind: str
    columns: list[Column]
    rows: list[tuple]
    path: tuple = ()
    affected: int = 0


class E(NamedTuple):
    """An expression ready to run on an environment (row, outer environment, window values)."""

    fn: Callable
    type: Any
    literal: Any = None  # its value, when it is written out


class Dialect(NamedTuple):
    """Where the three differ."""

    name: str
    quote: str  # what quotes an identifier
    strings: str  # what quotes a text
    types: dict[str, Any]
    shown: dict[str, str]  # the types as an answer names them
    nulls_low: bool  # NULL sorts before every value
    loose: bool  # texts, numbers and dates convert by themselves
    alias_first: tuple  # clauses where a SELECT alias wins over a column of its name
    decimals: bool  # 1.5 is a DECIMAL, not a FLOAT
    widest: int  # the digits of an INT as a DECIMAL
    divide: str  # its division without an error
    names: dict[str, str]  # its functions, by the names used here; "" for one it does not have
    casts: dict[str, Any]  # its functions that are a cast
    formats: Callable  # a date format's text to a list of codes and literals


def refuse(wrong: Any, message: str) -> None:
    if wrong:
        raise SqlError(message)


# Values.
def kind(type_: Any) -> str:
    return type_[0] if isinstance(type_, tuple) else type_


def lift(function: Callable, type_: Any, *values: E) -> E:
    """The function of the values; NULL when one of them is."""
    fns = [value.fn for value in values]
    return E(lambda e: None if None in (given := [fn(e) for fn in fns]) else function(*given), type_)


def half_up(value: Any, scale: int, mode: str = ROUND_HALF_UP) -> Decimal:
    return Decimal(value).quantize(Decimal(1).scaleb(-scale), mode) + 0  # + 0 makes -0 a plain 0


def dec(value: Decimal, type_: tuple) -> Decimal:
    with decimal.localcontext(prec=100):  # an app calls it outside run()
        value = half_up(value, type_[2]) if value.adjusted() < 50 else value
    refuse(value and value.adjusted() + 1 > type_[1] - type_[2], f"Numeric value {str(value)[:50]} is out of range for a decimal of precision {type_[1]} and scale {type_[2]}")
    return value


def exact(value: Any) -> Decimal:
    """A number as it is written: 0.1, not the float nearest to it."""
    return Decimal(repr(value)) if isinstance(value, float) else Decimal(value)


def floating(value: Any) -> float:
    try:
        value = float(value)
    except OverflowError:  # of a whole number
        value = math.inf
    if not math.isfinite(value):
        raise SqlError("Floating point overflow, or a value that is not a finite number, which is not supported here")
    return value


def naive(value: date) -> datetime:
    """A DATE, DATETIME or TIMESTAMP as a datetime without a zone, in UTC."""
    return value.replace(tzinfo=None) if isinstance(value, datetime) else datetime(value.year, value.month, value.day)


def fitted(value: datetime, type_: str) -> date:
    return value.date() if type_ == "DATE" else value.replace(tzinfo=UTC) if type_ == "TIMESTAMP" else value


def text(value: Any, type_: Any, d: Dialect) -> str:
    """A value as a cast to text writes it."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return repr(value) if d.name == "databricks" else repr(value).removesuffix(".0")
    if isinstance(value, Decimal):
        plain = f"{value:f}"
        return plain.rstrip("0").rstrip(".") if d.name == "bigquery" and "." in plain else plain
    if isinstance(value, datetime):
        if d.name == "databricks":
            shown = naive(value).isoformat(" ")
            return shown.rstrip("0") if "." in shown else shown
        fine = "seconds" if not value.microsecond and d.name == "bigquery" else "milliseconds" if d.name == "snowflake" or value.microsecond % 1000 == 0 else "microseconds"
        return naive(value).isoformat(" ", fine) + ("+00" if type_ == "TIMESTAMP" and d.name == "bigquery" else "")
    return str(value)


def read_date(said: str, type_: str, d: Dialect) -> date:
    """A DATE, DATETIME or TIMESTAMP from its text: 2025-01-31, maybe with a time and, for a TIMESTAMP, an offset, which Snowflake's TIMESTAMP_NTZ drops."""
    found = re.fullmatch(r"\s*(\d{4})-(\d\d?)-(\d\d?)(?:[ Tt](\d\d?):(\d\d?)(?::(\d\d?)(?:\.(\d{1,9}))?)?)?\s*(UTC|[Zz]|([+-])(\d\d?)(?::?(\d\d))?)?\s*", said, re.ASCII)
    if not found and re.search({"snowflake": r"\d", "databricks": r"^\s*\d{4}(-\d\d?)?\s*$"}.get(d.name, "$^"), said):
        raise Unsupported(f"The date {said!r} is in a form that is not supported here; write it as 2025-01-31")
    try:
        *numbers, part, zone, sign, hours, minutes = found.groups() if found else ("0",) * 11
        value = datetime(*(int(number or 0) for number in numbers), int((part or "0")[:6].ljust(6, "0")))
        if type_ == "TIMESTAMP" and sign:
            value -= timedelta(hours=int(sign + hours), minutes=int(sign + (minutes or "0")))
        elif type_ == "DATETIME" and zone and d.name != "snowflake":
            raise ValueError
        return fitted(value, type_)
    except (ValueError, OverflowError):
        raise SqlError(f"Could not read {said!r} as a {type_}; write it as {'2025-01-31' if type_ == 'DATE' else '2025-01-31 10:00:00'}") from None


# Date parts.

SHORT = {short: part for part, names in {
    "YEAR": "Y YY YYY YYYY YR YEARS YRS", "QUARTER": "Q QTR QTRS QUARTERS", "MONTH": "MM MON MONS MONTHS", "WEEK": "W WK WEEKOFYEAR WOY WY WEEKS WEEK_ISO WEEKISO",
    "DAY": "D DD DAYS DAYOFMONTH", "HOUR": "H HH HR HOURS HRS", "MINUTE": "M MI MIN MINUTES MINS", "SECOND": "S SEC SECONDS SECS", "MILLISECOND": "MS MILLISECONDS",
    "MICROSECOND": "US MICROSECONDS", "DAYOFWEEK": "DOW DW WEEKDAY", "DAYOFWEEKISO": "DAYOFWEEK_ISO DOW_ISO", "DAYOFYEAR": "DOY DY YEARDAY", "ISOYEAR": "YEAROFWEEKISO YEAROFWEEK",
}.items() for short in names.split()}


def index(part: str, value: datetime) -> int:
    """The number of the year, month, week, hour ... that holds the moment, counted from the first."""
    if part in MONTHLY:
        return (value.year * 12 + value.month - 1) // MONTHLY[part]
    return (value - STARTS.get(part, datetime.min)) // SPANS[part]


def start_of(part: str, value: datetime) -> datetime:
    number = index(part, value)
    if part in MONTHLY:
        return datetime(number * MONTHLY[part] // 12, number * MONTHLY[part] % 12 + 1, 1)
    return STARTS.get(part, datetime.min) + number * SPANS[part]


def shifted(value: date, part: str, count: int) -> datetime:
    """``count`` parts later; a day the month does not have becomes its last."""
    value = naive(value)
    try:
        if part not in MONTHLY:
            return value + count * SPANS[part]
        year, month = divmod(value.year * 12 + value.month - 1 + count * MONTHLY[part], 12)
        return value.replace(year=year, month=month + 1, day=min(value.day, calendar.monthrange(year, month + 1)[1]))
    except (OverflowError, ValueError):
        raise SqlError(f"Adding {count} {part} to {value} leaves the range of dates, the years 1 to 9999") from None


def passed(part: str, later: datetime, earlier: datetime, whole: bool) -> int:
    """How many whole parts lie between; or how often one begins after ``earlier`` and up to ``later``."""
    if not whole:
        return index(part, later) - index(part, earlier)
    if later < earlier:
        return -passed(part, earlier, later, True)
    if part not in MONTHLY:
        return (later - earlier) // SPANS[part]
    return (index("MONTH", later) - index("MONTH", earlier) - ((later.day, later.time()) < (earlier.day, earlier.time()))) // MONTHLY[part]


EXTRACTS = {
    "YEAR": lambda v: v.year, "QUARTER": lambda v: (v.month + 2) // 3, "MONTH": lambda v: v.month, "DAY": lambda v: v.day, "HOUR": lambda v: v.hour, "MINUTE": lambda v: v.minute,
    "SECOND": lambda v: v.second, "MILLISECOND": lambda v: v.microsecond // 1000, "MICROSECOND": lambda v: v.microsecond, "DAYOFYEAR": lambda v: v.timetuple().tm_yday,
    "DAYOFWEEK": lambda v: v.isoweekday() % 7 + 1, "DAYOFWEEKISO": lambda v: v.isoweekday(), "ISOWEEK": lambda v: v.isocalendar()[1], "ISOYEAR": lambda v: v.isocalendar()[0],
    # The days before the year's first such weekday are in week 0.
    **{f"WEEK {day}": lambda v, first=first: (v.timetuple().tm_yday + 6 - (v.weekday() - first) % 7) // 7 for first, day in enumerate(WEEKDAYS)},
}

# Date formats: a list of codes, as strftime names them ("-" before one: without a leading zero), and (literal,).

MONTHS = "January February March April May June July August September October November December".split()
CODES = {
    "Y": lambda v: f"{v.year:04}", "y": lambda v: f"{v.year % 100:02}", "m": lambda v: f"{v.month:02}", "-m": lambda v: str(v.month), "B": lambda v: MONTHS[v.month - 1],
    "b": lambda v: MONTHS[v.month - 1][:3], "d": lambda v: f"{v.day:02}", "-d": lambda v: str(v.day), "j": lambda v: f"{EXTRACTS['DAYOFYEAR'](v):03}",
    "Q": lambda v: str((v.month + 2) // 3), "H": lambda v: f"{v.hour:02}", "I": lambda v: f"{(v.hour - 1) % 12 + 1:02}", "M": lambda v: f"{v.minute:02}", "S": lambda v: f"{v.second:02}",
    "p": lambda v: "AM" if v.hour < 12 else "PM", "A": lambda v: WEEKDAYS[v.weekday()].capitalize(), "a": lambda v: WEEKDAYS[v.weekday()][:3].capitalize(),
}
SNOWFLAKE_FORMAT = {"YYYY": "Y", "YY": "y", "MMMM": "B", "MON": "b", "MM": "m", "DD": "d", "DY": "a", "HH24": "H", "HH12": "I", "HH": "H", "AM": "p", "PM": "p", "MI": "M", "SS": "S"}
JAVA_FORMAT = {"yyyy": "Y", "y": "Y", "yy": "y", "MMMM": "B", "MMM": "b", "MM": "m", "M": "-m", "dd": "d", "d": "-d", "HH": "H", "hh": "I", "mm": "M", "ss": "S", "a": "p",
               "E": "a", "EEE": "a", "EEEE": "A", "q": "Q", "Q": "Q"}


def percent_format(pattern: str) -> list:
    whole = {"F": "%Y-%m-%d", "T": "%H:%M:%S", "X": "%H:%M:%S", "R": "%H:%M", "D": "%m/%d/%y", "x": "%m/%d/%y", "E4Y": "%Y", "h": "%b"}
    pattern = re.sub(r"%%|%(E4Y|.)", lambda found: whole.get(found[1], found[0]), pattern, flags=re.DOTALL)
    return [("%",) if token == "%%" else token[1:] if token[0] == "%" else (token,) for token in re.findall(r"%.?|[^%]+", pattern, re.DOTALL)]


def letter_format(table: dict[str, str], pattern: str, quote: str) -> list:
    """A format of letters: YYYY-MM-DD in any case, or Java's yyyy-MM-dd, where a run of one letter is one code; what is between quotes is itself."""
    fold = table is SNOWFLAKE_FORMAT
    codes = "|".join(sorted(table, key=len, reverse=True)) + "|[A-Z]" if fold else r"([A-Za-z])\3*"
    found = re.finditer(rf"{quote}([^{quote}]*){quote}|({codes})|.", pattern, re.DOTALL | (re.IGNORECASE if fold else 0))
    return [table.get(item[2].upper() if fold else item[2], "?" + item[2]) if item[2] else (item[0] if item[1] is None else item[1] or quote,) for item in found]


def written(value: date, codes: list) -> str:
    return "".join(code[0] if isinstance(code, tuple) else CODES[code](naive(value)) for code in codes)


# Texts.
def like(value: str, pattern: str, escape: str) -> bool:
    """LIKE, one sign of the pattern after the other; ``ends`` are the places in the text where the pattern so far can end."""
    ends, signs = {0}, iter(pattern)
    for sign in signs:
        if sign == "%":
            ends = set(range(min(ends), len(value) + 1))
        else:
            itself = sign == escape or sign != "_"
            sign = next(signs, sign) if sign == escape else sign
            ends = {at + 1 for at in ends if at < len(value) and (value[at] == sign or not itself)}
        if not ends:
            return False
    return len(value) in ends


def substring(value: str, start: int, length: int | None, dialect: str) -> str:
    refuse(dialect == "bigquery" and (length or 0) < 0, "Third argument in SUBSTR() cannot be negative")
    first = start - (start > 0) if start >= 0 else len(value) + start
    if first < 0 and dialect == "snowflake":
        return ""
    first = max(first, 0) if dialect == "bigquery" else first
    return value[max(first, 0):max(first + max(length, 0), 0) if length is not None else None]


def sized(value: str, size: int = 0) -> str:
    refuse(max(len(value), size) > LONGEST, f"A text of {max(len(value), size)} characters is above the limit of {LONGEST}")
    return value


def counted(count: int, each: int = 1) -> int:
    refuse(count < 0 or count * each > LONGEST, f"A length or a count must be 0 or more, for a text of up to {LONGEST} characters")
    return count


def padded(value: str, size: int, fill: str, left: bool) -> str:
    refuse(not fill, "LPAD and RPAD need a text to fill with")
    more = (fill * (counted(size) // len(fill) + 1))[:max(size - len(value), 0)]
    return (more + value if left else value + more)[:size]


def split_part(value: str, by: str, at: int, zero: bool = True) -> str:
    refuse(not at and not zero, "The index 0 is invalid; split_part counts from 1")
    parts = value.split(by) if by else [value]
    at = at - 1 if at > 0 else at
    return parts[at] if -len(parts) <= at < len(parts) else ""


def finite(function: Callable, *values: float) -> float:
    try:
        return floating(function(*values))
    except (ValueError, OverflowError):
        raise SqlError(f"{function.__name__.upper()}({', '.join(map(str, values))}) has no finite result") from None


TRIMS = {"TRIM": str.strip, "LTRIM": str.lstrip, "RTRIM": str.rstrip}
# The functions with a plain signature: the arguments' types (S text, I integer, F float, D date, Z timestamp, N any number, A any of the three moments; ? the rest may
# be left out, * the last repeats), the answer's ("=" the first argument's), and the function. A NULL argument makes a NULL answer.
FUNCTIONS: dict[str, tuple[str, Any, Callable]] = {
    "LENGTH": ("S", "INT", len), "LOWER": ("S", "STR", str.lower), "UPPER": ("S", "STR", str.upper), "REVERSE": ("S", "STR", lambda s: s[::-1]),
    "INITCAP": ("S", "STR", lambda s: re.sub(r"[^\s\[\](){}<>/|\\!?@\"^#$&~_,.:;*%+-]+", lambda word: word[0].capitalize(), s)), "CONCAT": ("S*", "STR", lambda *all_: sized("".join(all_))),
    **{name: ("S?S", "STR", lambda s, c=" ", trim=trim: trim(s, c)) for name, trim in TRIMS.items()},
    "REPLACE": ("SSS", "STR", lambda s, old, new: sized(s.replace(old, new)) if old else s), "STARTS_WITH": ("SS", "BOOL", str.startswith), "ENDS_WITH": ("SS", "BOOL", str.endswith),
    "CONTAINS": ("SS", "BOOL", str.__contains__), "CONTAINS_SUBSTR": ("SS", "BOOL", lambda s, t: t.casefold() in s.casefold()), "STRPOS": ("SS", "INT", lambda s, t: s.find(t) + 1),
    "POSITION": ("SS", "INT", lambda t, s: s.find(t) + 1), "LEFT": ("SI", "STR", lambda s, n: s[:counted(n)]), "RIGHT": ("SI", "STR", lambda s, n: s[max(len(s) - counted(n), 0):]),
    "LPAD": ("SI?S", "STR", lambda s, n, c=" ": padded(s, n, c, True)), "RPAD": ("SI?S", "STR", lambda s, n, c=" ": padded(s, n, c, False)),
    "REPEAT": ("SI", "STR", lambda s, n: s * counted(n, len(s))), "SPLIT_PART": ("SSI", "STR", split_part),
    "ABS": ("N", "=", abs), "SIGN": ("N", "INT", lambda v: (v > 0) - (v < 0)), "SQRT": ("F", "FLOAT", partial(finite, math.sqrt)),
    "EXP": ("F", "FLOAT", partial(finite, math.exp)), "LN": ("F", "FLOAT", partial(finite, math.log)), "LOG10": ("F", "FLOAT", partial(finite, math.log10)),
    "POW": ("FF", "FLOAT", partial(finite, math.pow)), "UNIX_SECONDS": ("Z", "INT", lambda v: (naive(v) - datetime(1970, 1, 1)) // timedelta(seconds=1)),
    "UNIX_DATE": ("D", "INT", lambda v: (v - date(1970, 1, 1)).days), "DAYNAME": ("A", "STR", lambda v: written(v, ["a"])), "MONTHNAME": ("A", "STR", lambda v: written(v, ["b"])),
}
# Where one dialect's function is another.
OWN: dict[tuple[str, str], tuple[str, Any, Callable]] = {
    **{(name, "SUBSTR"): ("SI?I", "STR", lambda s, at, n=None, name=name: substring(s, at, n, name)) for name in ("bigquery", "snowflake", "databricks")},
    **{("bigquery", name): ("S?S", "STR", trim) for name, trim in TRIMS.items()},  # without a second argument, any white space
    **{("databricks", name): ("S?S", "STR", lambda a, b=None, trim=trim: trim(a, " ") if b is None else trim(b, a)) for name, trim in TRIMS.items()},
    ("databricks", "TRIM"): ("S", "STR", lambda s: s.strip(" ")), ("databricks", "SPLIT_PART"): ("SSI", "STR", lambda s, by, at: split_part(s, by, at, False)),
    ("databricks", "INITCAP"): ("S", "STR", lambda s: re.sub(r"\S+", lambda word: word[0].capitalize(), s)),
}
SIGNS = {"S": "STR", "I": "INT", "F": "FLOAT", "D": "DATE", "Z": "TIMESTAMP"}
ONE, ZERO, NULL = ("lit", "INT", 1), ("lit", "INT", 0), ("lit", "NULL", None)


def call(name: str, *args: tuple) -> tuple:
    return ("call", name, args, ())


# The functions that are another expression: how many arguments, and what it is.
MACROS: dict[str, tuple[int, Callable]] = {
    "IF": (3, lambda c, a, b: ("case", ((c, a),), b)), "NULLIF": (2, lambda a, b: ("case", ((("bin", "=", a, b), NULL),), a)), "IFNULL": (2, lambda a, b: call("COALESCE", a, b)),
    "ZEROIFNULL": (1, lambda a: call("COALESCE", a, ZERO)), "NVL2": (3, lambda a, b, c: ("case", ((("is", a, "NULL", False), c),), b)),
    "SAFE_DIVIDE": (2, lambda a, b: ("case", ((("bin", "=", b, ZERO), NULL),), ("bin", "/", a, b))), "DIV0": (2, lambda a, b: ("case", ((("bin", "=", b, ZERO), ZERO),), ("bin", "/", a, b))),
    "DIV0NULL": (2, lambda a, b: ("case", ((("bin", "=", call("COALESCE", b, ZERO), ZERO), ZERO),), ("bin", "/", a, b))),
    "COUNTIF": (1, lambda c: call("COUNT", ("case", ((c, ONE),), NULL))), "MOD": (2, lambda a, b: ("bin", "%", a, b)), "DIV": (2, lambda a, b: ("bin", "DIV", a, b)),
    **{part: (1, lambda a, part=part: ("extract", part, a)) for part in ("YEAR", "QUARTER", "MONTH", "WEEK", "DAY", "HOUR", "MINUTE", "SECOND", "DAYOFWEEK", "DAYOFWEEKISO", "DAYOFYEAR")},
}
AGGREGATES = {"COUNT", "SUM", "AVG", "MIN", "MAX", "ANY_VALUE", "STRING_AGG", "LOGICAL_AND", "LOGICAL_OR", "APPROX_COUNT_DISTINCT"}
RANKINGS = {"ROW_NUMBER", "RANK", "DENSE_RANK", "LAG", "LEAD", "FIRST_VALUE", "LAST_VALUE"}
# The functions with a method of their own, which gets the name, the arguments and the scope.
METHODS = {name: method for method, names in {
    "rounded": "ROUND TRUNC CEIL FLOOR", "chosen": "COALESCE GREATEST LEAST", "made": "DATE DATETIME TIMESTAMP",
    "current": "CURRENT_DATE CURRENT_DATETIME CURRENT_TIMESTAMP CURRENT_USER CURRENT_CATALOG CURRENT_SCHEMA",
    "date_add": "DATE_ADD DATE_SUB", "date_diff": "DATE_DIFF", "date_trunc": "DATE_TRUNC", "last_day": "LAST_DAY", "format_date": "FORMAT_DATE",
}.items() for name in names.split()}
COMPARED = {"=": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
# How many arguments a function has when one is a date part, and which, by whether the dialect is loose.
PART_PLACES = {"DATE_ADD": {True: (3, 0)}, "DATE_DIFF": {True: (3, 0), False: (3, 2)}, "DATE_TRUNC": {True: (2, 0), False: (2, 1)}, "LAST_DAY": {True: (2, 1), False: (2, 1)}}
ROUNDS = {"ROUND": ROUND_HALF_UP, "TRUNC": ROUND_DOWN, "CEIL": ROUND_CEILING, "FLOOR": ROUND_FLOOR}
NO_ZONES = "Time zones are not supported here: every TIMESTAMP is in UTC; add or subtract an INTERVAL for another zone"
# What to write for a word or a sign that a statement cannot have here.
REFUSED = {
    "[": "use a table or UNION ALL of SELECTs for an array, and SPLIT_PART, or in BigQuery SUBSTR with STRPOS, for a part of a text", ":": "use plain columns, not paths into JSON",
    "RECURSIVE": "use plain WITH", "USING": "write ON a.x = b.x, or a subquery in WHERE", "GROUPING": "use one SELECT for each grouping, with UNION ALL", "TOP": "use LIMIT",
    "OVER": "write PARTITION BY and ORDER BY in each OVER (...), not the name of a window", "WINDOW": "write PARTITION BY and ORDER BY in each OVER (...)", "REPLACE": "name the columns",
    "RENAME": "name the columns", "NATURAL": "write JOIN ... ON", "PIVOT": "use CASE with GROUP BY", "UNPIVOT": "use UNION ALL", "LATERAL": "use JOIN ... ON", "TABLESAMPLE": "use LIMIT",
    "FILTER": "use CASE inside the aggregate", "IGNORE": "filter the rows in a subquery", "RESPECT": "leave it out", "UNNEST": "use IN (value, ...) or IN (SELECT ...)", "ESCAPE": "use SUBSTR",
    "AT": "every TIMESTAMP is in UTC; add or subtract an INTERVAL", "FORMAT": "use a date formatting function", "ALL": "use OR or AND", "ANY": "use OR", "RLIKE": "use LIKE", "REGEXP": "use LIKE",
    "ROWS": (frames := "with ORDER BY a window runs from its start to the current row, without it over all rows; for the last n rows join the table to itself, or add LAGs"), "RANGE": frames,
    "@": "write the value", "?": "write the value", "$": "write the value", "STRUCT": "use separate columns", "VALUES": "use SELECT ... UNION ALL SELECT ...", "FETCH": "use LIMIT",
    "EXCEPT": "use WHERE x NOT IN (SELECT ...)", "MINUS": "use WHERE x NOT IN (SELECT ...)", "INTERSECT": "use WHERE x IN (SELECT ...)",
}
# What to write for a function that is not there, by a part of its name.
NEAREST = {
    "REGEXP": "LIKE, SUBSTR or a comparison", "RLIKE": "LIKE", "ARRAY_AGG": "STRING_AGG or LISTAGG", "COLLECT_": "STRING_AGG", "STRUCT": "separate columns", "JSON": "plain columns",
    "UNNEST": "a table, or UNION ALL of SELECTs", "ROLLUP": "one SELECT for each grouping, with UNION ALL", "CUBE": "one SELECT for each grouping, with UNION ALL", "SAFE.": "SAFE_CAST or SAFE_DIVIDE",
    "TOP": "GROUP BY with ORDER BY and LIMIT", "GENERATE": "a table that has the values", "AI.": "plain SQL", "ML.": "plain SQL", "CORTEX": "plain SQL",
    "MEDIAN": "ROW_NUMBER() and COUNT(*) OVER () in a subquery, then AVG of the middle rows", "TILE": "ROW_NUMBER() and COUNT(*) OVER () in a subquery", "_BY": "ROW_NUMBER() in a subquery",
    "PERCENT_RANK": "RANK() and COUNT(*) OVER ()", "CUME_DIST": "RANK() and COUNT(*) OVER ()", "STDDEV": "SQRT(AVG(x * x) - AVG(x) * AVG(x)), which is of all rows, not of a sample",
    "VAR": "AVG(x * x) - AVG(x) * AVG(x), which is of all rows, not of a sample", "PARSE_": "CAST of a text such as 2025-01-31, or DATE(year, month, day)", "CONCAT_WS": "|| with COALESCE",
    "MONTHS": "DATEADD(month, n, date), or the difference of two dates in months", "TIMEZONE": "DATEADD(hour, n, timestamp)", "SPLIT": "SPLIT_PART, or in BigQuery SUBSTR with STRPOS",
    "TO_DATE": "CAST", "LOG": "LN or LOG10", "FORMAT": "ROUND, CAST or a date format",
}


def unknown(name: str, d: Dialect) -> SqlError:
    near = next((instead for start, instead in NEAREST.items() if start in name), None)
    if not near:
        every = {*FUNCTIONS, *MACROS, *AGGREGATES, *RANKINGS, *METHODS, *d.casts, *d.names} - {known for known, own in d.names.items() if not own}
        near = ", ".join(difflib.get_close_matches(name, sorted(every), 3)) or "another function, or CASE"
    return SqlError(f"Function not found, or not supported here: {name}. Nearest that works: {near}")


class Parser:
    """A statement as tuples: ("lit", type, value), ("col", names), ("bin", operator, a, b), ("call", name, arguments, modifiers)."""

    def __init__(self, source: str, d: Dialect) -> None:
        self.source, self.d, self.at, self.depth = source, d, 0, 0
        self.tokens = list(self.scan())

    def scan(self):
        comments = r"--[^\n]*|/\*.*?\*/" + (r"|\#[^\n]*" if self.d.name == "bigquery" else "")
        lexer = re.compile(rf"""(?P<space>(?:\s|{comments})+)|(?P<id>[^\W\d]\w*)|(?P<num>(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(?!\w)
            |(?P<op><=>|::|<>|!=|<=|>=|==|\|\||[-+*/%()\[\],.;=<>:&|^~?@${{}}!])""", re.DOTALL | re.VERBOSE)
        at = 0
        while at < len(self.source):
            sign, raw = self.source[at], self.d.name != "snowflake" and self.source[at:at + 2].lower() in ("r'", 'r"')
            if raw or sign in self.d.strings or sign == self.d.quote:
                end, value = self.quoted(at + raw, raw)
                yield Space(kind="str" if raw or sign in self.d.strings else "qid", value=value, at=at, end=end)
            else:
                found = lexer.match(self.source, at)
                refuse(not found, f"Syntax error: unexpected {self.source[at:at + 10]!r} at character {at + 1}")
                end = found.end()
                if found.lastgroup != "space":
                    yield Space(kind=found.lastgroup, value=found[0], at=at, end=end)
            at = end
        yield Space(kind="end", value="end of statement", at=at, end=at)

    def quoted(self, at: int, raw: bool) -> tuple[int, str]:
        """The end and the value of what the quote at ``at`` opens."""
        quote, out, end = self.source[at], [], at + 1
        plain = quote not in self.d.strings
        known = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "0": "\0", "\\": "\\", "'": "'", '"': '"', "`": "`"}
        while end < len(self.source):
            sign, two = self.source[end], self.source[end:end + 2]
            if two == quote * 2 and self.d.name != "bigquery" and not raw:
                out.append(quote)
                end += 2
            elif sign == quote:
                return end + 1, "".join(out)
            elif sign == "\\" and not raw and not plain and len(two) == 2:
                odd = two[1] in "uUxX01234567" and two[1:] != "0" or two[1] not in known and self.d.name == "bigquery"
                refuse(odd, f"The escape sequence {two} is not supported here; write the character itself")
                out.append(two if two[1] in "%_" and self.d.name == "databricks" else known.get(two[1], two[1]))
                end += 2
            else:
                out.append(sign)
                end += 1
        raise SqlError(f"Syntax error: the {quote} at character {at + 1} is not closed")

    # Reading tokens.
    @property
    def now(self) -> Space:
        return self.tokens[self.at]

    def sees(self, *words: str) -> bool:
        """Whether the next tokens are these words or signs."""
        tokens = self.tokens[self.at:self.at + len(words)]
        return len(tokens) == len(words) and all(token.kind in ("id", "op") and token.value.upper() == word for token, word in zip(tokens, words, strict=True))

    def takes(self, *words: str) -> bool:
        found = self.sees(*words)
        self.at += len(words) * found
        return found

    def one_of(self, *words: str) -> str | None:
        """Which of the words comes next, not taken."""
        return self.now.value.upper() if self.now.kind in ("id", "op") and self.now.value.upper() in words else None

    def need(self, *words: str) -> None:
        if not self.takes(*words):
            raise self.expected(" ".join(words))

    def expected(self, what: str) -> SqlError:
        """The syntax error, and what to write when the word here or the one before is a form that is not supported."""
        words = [token.value.upper() for token in self.tokens[max(self.at - 1, 0):self.at + 1][::-1] if token.kind != "str"]
        hint = next((f". {word} is not supported here as written; {REFUSED[word]}" for word in words if word in REFUSED), "")
        return SqlError(f"Syntax error: expected {what} but got {self.now.value!r} at character {self.now.at + 1}{hint}")

    def ident(self, what: str = "a name") -> Name:
        token = self.now
        if token.kind != "qid" and (token.kind != "id" or token.value.upper() in RESERVED):
            raise self.expected(what)
        self.at += 1
        if self.d.name != "snowflake":
            return Name(token.value)
        shown = token.value if token.kind == "qid" else token.value.upper()
        return Name(shown, shown)

    def many(self, one: Callable) -> tuple:
        found = [one()]
        while self.takes(","):
            found.append(one())
        return tuple(found)

    def subquery(self) -> Space | None:
        """The query in parentheses, when one is next."""
        return self.nested(lambda: self.inside(self.query)) if self.sees("(", "SELECT") or self.sees("(", "WITH") else None

    def inside(self, one: Callable) -> Any:
        self.need("(")
        found = one()
        self.need(")")
        return found

    def listed(self, one: Callable) -> tuple:
        return self.inside(lambda: self.many(one))

    def whole(self) -> int:
        if self.now.kind != "num" or not self.now.value.isdigit() or len(self.now.value) > 18:
            raise self.expected("a whole number")
        self.at += 1
        return int(self.tokens[self.at - 1].value)

    def string(self) -> str:
        if self.now.kind != "str":
            raise self.expected("a text in quotes")
        self.at += 1
        return self.tokens[self.at - 1].value

    def path(self) -> tuple[Name, ...]:
        """A table's name; in BigQuery `a.b.c` in one pair of quotes, and dashes and leading digits without them."""
        if self.d.name == "bigquery" and self.now.kind == "id" and self.now.value.upper() not in RESERVED:
            plain = re.compile(r"\w+(?:-\w+)*(?:\.(?:\w+(?:-\w+)*|`[^`]+`))*").match(self.source, self.now.at)
            while self.now.at < plain.end():
                self.at += 1
            return tuple(Name(part) for part in plain[0].replace("`", "").split("."))
        found = [self.ident("a table")]
        while self.takes("."):
            found.append(self.ident("a table"))
        return tuple(Name(part) for name in found for part in name.shown.split(".")) if self.d.name == "bigquery" else tuple(found)

    # Statements.
    def statement(self) -> Space:
        verb = self.now.value.upper()
        if verb in ("SELECT", "WITH", "("):
            made = Space(kind="SELECT", query=self.query())
        elif verb in ("INSERT", "UPDATE", "DELETE"):
            self.at += 1
            made = self.insert() if verb == "INSERT" else self.change(verb)
        else:
            nearest = {"MERGE": "UPDATE, then INSERT ... SELECT ... WHERE NOT EXISTS (...)", "TRUNCATE": "DELETE FROM the table WHERE true", "CREATE": "WITH name AS (SELECT ...) in a query"}
            raise SqlError(f"Statement not supported here: {self.now.value}. Use {nearest.get(verb, 'one SELECT, INSERT, UPDATE or DELETE')}")
        refuse(self.takes(";") and self.now.kind != "end", "One statement at a time is supported here")
        if self.now.kind != "end":
            raise self.expected("the end of the statement")
        return made

    def insert(self) -> Space:
        if not self.takes("INTO") and self.d.name == "snowflake":
            self.need("INTO")
        self.takes("TABLE") if self.d.name == "databricks" else None
        path = self.path()
        columns = self.listed(self.ident) if self.sees("(") and not self.sees("(", "SELECT") and not self.sees("(", "WITH") else None
        if self.takes("VALUES"):
            return Space(kind="INSERT", path=path, columns=columns, values=self.many(lambda: self.listed(self.expression)))
        return Space(kind="INSERT", path=path, columns=columns, values=None, query=self.query())

    def change(self, verb: str) -> Space:
        if verb == "DELETE" and not self.takes("FROM") and self.d.name != "bigquery":
            raise self.expected("FROM")
        def assignment() -> tuple:
            name = self.ident("a column")
            name = self.ident("a column") if self.takes(".") else name
            self.need("=")
            return name, self.expression()
        made = Space(kind=verb, path=self.path(), alias=self.alias())
        self.need("SET") if verb == "UPDATE" else None
        made.sets = self.many(assignment) if verb == "UPDATE" else ()
        made.where = self.expression() if self.takes("WHERE") else None
        refuse(self.one_of("FROM", "USING"), f"{verb} with {self.now.value} is not supported here; use a subquery in WHERE or SET")
        refuse(not made.where and self.d.name == "bigquery", f"{verb} must have a WHERE clause; use WHERE true for every row")
        return made

    def type(self) -> Any:
        name = self.now.value.upper()
        refuse(self.now.kind != "id" or name not in self.d.types, f"Type not supported here: {self.now.value}. The types are {', '.join(self.d.types)}")
        self.at += 1
        self.takes("PRECISION") if name == "DOUBLE" else None
        type_, sizes = self.d.types[name], self.listed(self.whole) if self.sees("(") else ()
        refuse(sizes and kind(type_) != "DEC", f"{name}({', '.join(map(str, sizes))}) is not supported here; write {name}" + (", and LEFT(text, n) for its first characters" if type_ == "STR" else ""))
        return self.decimal(*sizes) if sizes else "INT" if type_ == ("DEC", 38, 0) else type_

    def decimal(self, precision: int, scale: int = 0, *more: int) -> Any:
        refuse(more or not 1 <= precision <= 38 or not 0 <= scale <= min(precision, 37), "A decimal type has a precision of 1 to 38 digits, and a scale within it")
        return "INT" if self.d.name == "snowflake" and not scale else ("DEC", precision, scale)

    # Queries.
    def query(self) -> Space:
        def cte() -> tuple:
            name = self.ident()
            self.need("AS")
            return name, self.inside(self.query)
        ctes, body = self.many(cte) if self.takes("WITH") else (), self.union()
        order = self.order() if self.takes("ORDER", "BY") else ()
        limit = self.whole() if self.takes("LIMIT") else None
        return Space(ctes=ctes, body=body, order=order, limit=limit, offset=self.whole() if self.takes("OFFSET") else 0)

    def union(self) -> Space:
        parts, ways = [self.block()], set()
        while self.takes("UNION"):
            ways.add(self.takes("ALL"))
            refuse(not self.takes("DISTINCT") and False in ways and self.d.name == "bigquery" or len(ways) > 1, "UNION needs ALL or DISTINCT here, the same for every part")
            parts.append(self.block())
        return Space(kind="union", every=True in ways, parts=parts) if ways else parts[0]

    def block(self) -> Space:
        if self.sees("("):
            return Space(kind="query", query=self.nested(lambda: self.inside(self.query)))
        self.need("SELECT")
        made = Space(kind="select", distinct=self.takes("DISTINCT"), source=None, where=None, group=None, having=None, qualify=None)
        self.takes("ALL")
        made.items = [self.item()]
        while self.takes(",") and not (self.sees("FROM") and self.d.name != "snowflake"):
            made.items.append(self.item())
        made.source = self.joined() if self.takes("FROM") else None
        made.where = self.expression() if self.takes("WHERE") else None
        if self.takes("GROUP", "BY"):
            made.group = "ALL" if self.takes("ALL") else self.many(self.expression)
        made.having = self.expression() if self.takes("HAVING") else None
        made.qualify = self.expression() if self.takes("QUALIFY") else None
        return made

    def item(self) -> tuple:
        start = self.now.at
        if self.now.kind in ("id", "qid") and [token.value for token in self.tokens[self.at + 1:self.at + 3]] == [".", "*"]:
            name = self.ident()
            self.at += 2
            return ("star", name, self.excepted())
        if self.takes("*"):
            return ("star", None, self.excepted())
        value, end = self.expression(), self.tokens[self.at - 1].end
        return ("item", value, self.alias(), self.source[start:end])

    def excepted(self) -> tuple:
        there = self.takes("EXCLUDE" if self.d.name == "snowflake" else "EXCEPT")
        return () if not there else self.listed(self.ident) if self.sees("(") else (self.ident(),)

    def alias(self) -> Name | None:
        if self.takes("AS"):
            return self.ident("an alias")
        return self.ident() if self.now.kind == "qid" or self.now.kind == "id" and self.now.value.upper() not in RESERVED else None

    def joined(self, commas: bool = True) -> tuple:
        """What FROM holds, joined from left to right. After a comma, what BigQuery refuses is refused in all three, RIGHT and FULL JOIN, whose answer
        would depend on whether JOIN binds tighter; in Snowflake, whose pages do not say, so is an ON that names what is before the comma."""
        found, comma, sides = self.one_source(), not commas, ("INNER", "CROSS", "LEFT", "RIGHT", "FULL")
        while side := self.one_of(*"," * commas, "JOIN", *sides):
            comma = comma or side == ","
            refuse(comma and side in ("RIGHT", "FULL"), f"{side} JOIN cannot follow a comma; write CROSS JOIN for the comma")
            self.at += side in (*sides, ",")
            self.takes("OUTER") if side in sides[2:] else None
            self.need("JOIN") if side != "," else None
            right, plain = self.joined(False) if side == "," and self.d.name == "snowflake" else self.one_source(), side in (",", "CROSS")
            self.need("ON") if not plain else None
            found = ("join", "CROSS" if plain else side.replace("JOIN", "INNER"), found, right, None if plain else self.expression())
        return found

    def one_source(self) -> tuple:
        if self.sees("(", "SELECT") or self.sees("(", "WITH") or self.sees("(", "("):
            return ("query", self.nested(lambda: self.inside(self.query)), self.alias())
        if self.sees("("):
            return self.nested(lambda: self.inside(self.joined))
        path = self.path()
        refuse(self.sees("("), f"{shown(path)}(...) in FROM is not supported here; use a table, or UNION ALL of SELECTs")
        return ("table", path, self.alias())

    def order(self) -> tuple:
        def one() -> tuple:
            value, down = self.expression(), self.takes("DESC")
            self.takes("ASC")
            first = self.takes("NULLS", "FIRST") or down != self.d.nulls_low and not self.sees("NULLS", "LAST")
            self.takes("NULLS", "LAST")
            return value, down, first
        return self.many(one)

    # Expressions.
    def nested(self, one: Callable) -> Any:
        self.depth += 1
        refuse(self.depth > 40, "The statement is nested too deeply; use WITH for its parts")
        found = one()
        self.depth -= 1
        return found

    def expression(self) -> tuple:
        return self.nested(lambda: self.chain("OR", lambda: self.chain("AND", self.negated)))

    def chain(self, word: str, one: Callable) -> tuple:
        found = [one()]
        while self.takes(word):
            found.append(one())
        return found[0] if len(found) == 1 else ("logic", word, tuple(found))

    def negated(self) -> tuple:
        return ("not", self.nested(self.negated)) if self.takes("NOT") else self.compared()

    def compared(self) -> tuple:
        left = self.sum()
        if self.takes("IS"):
            no, word = self.takes("NOT"), self.one_of("NULL", "TRUE", "FALSE")
            refuse(not word, "IS takes NULL, TRUE or FALSE here; for IS DISTINCT FROM write a = b OR (a IS NULL AND b IS NULL)")
            self.at += 1
            return ("is", left, word, no)
        no = self.takes("NOT")
        if found := self.matched(left):
            return ("not", found) if no else found
        if no:
            raise self.expected("BETWEEN, IN or LIKE")
        if sign := self.one_of("=", "!=", "<>", "<", "<=", ">", ">=", *(["=="] if self.d.name == "databricks" else [])):
            self.at += 1
            return ("bin", {"==": "=", "<>": "!="}.get(sign, sign), left, self.sum())
        return left

    def matched(self, left: tuple) -> tuple | None:
        """BETWEEN, IN and LIKE."""
        if self.takes("BETWEEN"):
            low = self.sum()
            self.need("AND")
            return ("logic", "AND", (("bin", ">=", left, low), ("bin", "<=", left, self.sum())))
        if self.takes("IN"):
            return ("in", left, self.subquery() or self.listed(self.expression))
        if word := self.one_of("LIKE", *(["ILIKE"] if self.d.name != "bigquery" else [])):
            self.at += 1
            return ("like", left, self.sum(), word == "ILIKE")
        return None

    def left_to_right(self, signs: tuple, one: Callable) -> tuple:
        found, count = one(), 0
        while sign := self.one_of(*signs):
            count += 1
            refuse(count > 150, "The expression is too long; use WITH for its parts")
            self.at += 1
            found = call("CONCAT", found, one()) if sign == "||" else ("bin", sign, found, one())
        return found

    def sum(self) -> tuple:
        # In BigQuery || binds as * does, elsewhere as +.
        low, high = {"bigquery": (("+", "-"), ("*", "/", "||")), "snowflake": (("+", "-", "||"), ("*", "/", "%"))}.get(self.d.name, (("+", "-", "||"), ("*", "/", "%", "DIV")))
        return self.left_to_right(low, lambda: self.left_to_right(high, self.signed))

    def signed(self) -> tuple:
        if self.takes("-"):
            value = self.nested(self.signed)
            return ("lit", value[1], -value[2]) if value[0] == "lit" and kind(value[1]) in NUMBERS else ("minus", value)
        return self.nested(self.signed) if self.takes("+") else self.postfix()

    def postfix(self) -> tuple:
        found = self.primary()
        while self.d.name != "bigquery" and self.takes("::"):
            found = ("cast", found, self.type(), False)
        return found

    def primary(self) -> tuple:
        token, word, after = self.now, self.now.value.upper(), self.tokens[self.at + 1] if self.now.kind != "end" else None
        if token.kind == "num":
            self.at += 1
            return self.number(token.value)
        if token.kind == "str":
            said = self.string()
            while self.d.name == "databricks" and self.now.kind == "str":
                said += self.string()
            return ("lit", "STR", said)
        if self.sees("("):
            query = self.subquery()
            return ("subquery", query) if query else self.inside(self.expression)
        if token.kind in ("op", "end"):
            raise self.expected("an expression")
        if token.kind == "id" and word in ("TRUE", "FALSE", "NULL"):
            self.at += 1
            return NULL if word == "NULL" else ("lit", "BOOL", word == "TRUE")
        if token.kind == "id" and word in ("CASE", "INTERVAL", "EXISTS"):
            self.at += 1
            return ("exists", self.nested(lambda: self.inside(self.query))) if word == "EXISTS" else self.case() if word == "CASE" else self.interval()
        if token.kind == "id" and after.kind == "str" and (self.d.types.get(word) in DATES or kind(self.d.types.get(word)) == "DEC"):
            type_ = self.type()
            return ("cast", ("lit", "STR", self.string()), type_, False)
        if token.kind == "id" and after.value == "(" and word in ("CAST", "SAFE_CAST", "TRY_CAST", "EXTRACT"):
            self.at += 1
            return self.inside(self.extracted if word == "EXTRACT" else lambda: self.converted(word != "CAST"))
        if token.kind == "id" and after.value == "(" and word in ("LEFT", "RIGHT"):
            self.at += 1
            return self.called(word)
        names = [self.ident("an expression")]
        while self.takes("."):
            names.append(self.ident("a column"))
        return self.called(".".join(names).upper()) if self.sees("(") and token.kind == "id" else ("col", tuple(names))

    def number(self, said: str) -> tuple:
        if said.isdigit():
            return ("lit", "INT", int(said[:100]))
        if not self.d.decimals or "E" in said.upper():
            return ("lit", "FLOAT", floating(said))
        value, scale = Decimal(said), len(said.partition(".")[2])
        return ("lit", ("DEC", max(len(value.as_tuple().digits), scale), scale), value)

    def converted(self, safe: bool) -> tuple:
        value = self.expression()
        self.need("AS")
        return ("cast", value, self.type(), safe)

    def extracted(self) -> tuple:
        part = ("lit", "STR", self.string()) if self.now.kind == "str" else named(self.expression())
        self.need("FROM")
        return ("extract", part, self.expression())

    def interval(self) -> tuple:
        """INTERVAL 3 DAY, INTERVAL '3' DAY, INTERVAL '3 days'."""
        if self.now.kind != "str":
            return ("interval", self.signed(), self.ident("a date part").upper())
        found = re.fullmatch(r"\s*([+-]?\d{1,12})(?:\s+([A-Za-z]+))?\s*", said := self.string(), re.ASCII)
        refuse(not found, f"INTERVAL {said!r} is not supported here; write one number and one part, such as INTERVAL 3 DAY")
        return ("interval", ("lit", "INT", int(found[1])), (found[2] or self.ident("a date part")).upper())

    def case(self) -> tuple:
        what, whens = None if self.sees("WHEN") else self.expression(), []
        while self.takes("WHEN"):
            test = self.expression()
            self.need("THEN")
            whens.append((test if what is None else ("bin", "=", what, test), self.expression()))
        other = self.expression() if self.takes("ELSE") else NULL
        self.need("END")
        return ("case", tuple(whens), other)

    def called(self, name: str) -> tuple:
        """A function's call, its modifiers in this order: distinct, order, window."""
        def inner() -> tuple:
            distinct, args = self.takes("DISTINCT"), ()
            if self.takes("*"):
                args = (("star",),)
            elif name == "POSITION":
                args = (self.sum(), *((self.expression(),) if self.takes("IN") or self.takes(",") else ()))
            elif not self.sees(")"):
                args = self.many(self.expression)
            return distinct, args, self.order() if self.takes("ORDER", "BY") else ()
        distinct, args, order = self.inside(inner)
        if self.takes("WITHIN", "GROUP"):
            order = self.inside(lambda: self.need("ORDER", "BY") or self.order())
        modifiers = (distinct, order, self.over() if self.takes("OVER") else None)
        if name in self.d.casts and not any(modifiers):
            return ("read", self.d.casts[name], name.startswith("TRY_"), args)
        known = self.d.names.get(name, name)
        if not known:
            raise unknown(name, self.d)
        count, at = PART_PLACES.get(known, {}).get(self.d.loose, (0, 0))
        args = tuple(named(value) if len(args) == count and place == at else value for place, value in enumerate(args))
        return ("call", known, args, modifiers if any(modifiers) else ())

    def over(self) -> tuple:
        return self.inside(lambda: (self.many(self.expression) if self.takes("PARTITION", "BY") else (), self.order() if self.takes("ORDER", "BY") else ()))


def named(node: tuple) -> tuple:
    """A date part's name, no longer a column's, which an alias could replace."""
    return ("part", node[1][0].upper()) if node[0] == "col" and len(node[1]) == 1 else node


def totals(node: tuple) -> bool:
    """Whether it is an aggregate's call, and no window function's."""
    return node[0] == "call" and (node[1] in AGGREGATES or node[1] == "COUNTIF") and not (node[3] and node[3][2])


def conditions(node: tuple | None) -> tuple:
    """The conditions that must all be true."""
    return () if node is None else node[2] if node[:2] == ("logic", "AND") else (node,)


def shown(names: Any, by: str = ".") -> str:
    return by.join(name.shown for name in names)


def takes(name: str, args: tuple, least: int, most: int) -> None:
    refuse(not least <= len(args) <= most, f"{name} takes {least if least == most else f'{least} to {most}'} arguments, not {len(args)}")


class Scope:
    """The columns an expression can name: (table's alias, name, type)."""

    def __init__(self, columns: list[tuple], outer: "Scope | None") -> None:
        self.columns, self.outer, self.level = columns, outer, outer.level + 1 if outer else 0
        self.base: Scope | None = None  # after GROUP BY: the scope of the rows before it
        self.keys: dict = {}  # after GROUP BY: each grouped expression, and its place in the row
        self.sums: list = []  # after GROUP BY: the aggregates, whose values follow the keys
        self.windows: list | None = None  # the window functions, where they are allowed

    def find(self, names: tuple) -> int | None:
        columns = self.base.columns if self.base else self.columns
        found = [at for at, (alias, name, _) in enumerate(columns) if name == names[-1] and (len(names) == 1 or alias == names[-2])]
        refuse(len(found) > 1, f"Column name {shown(names)} is ambiguous; write it with its table's alias")
        return found[0] if found else None


class Evaluator:
    def __init__(self, d: Dialect, catalog: Callable, now: datetime, session: dict) -> None:
        self.d, self.catalog, self.today, self.session = d, catalog, now, session
        self.steps, self.level = 0, 0  # level: the outermost scope an expression reached out to
        self.ctes, self.seen = {}, ()  # seen: the names in the last FROM, for a hint

    def tick(self, count: int) -> None:
        self.steps += count
        if self.steps > LIMIT:
            raise SqlError(f"Resources exceeded: the statement reads or joins more than {LIMIT:,} rows. Join with ON a.x = b.x, and filter earlier")

    # Types.
    def wrong(self, what: str, *types: Any) -> SqlError:
        return SqlError(f"No matching signature for {what} for argument types: {', '.join(map(self.shown, types))}. Use CAST where a type differs")

    def among(self, what: str, value: E, *kinds: str) -> E:
        """The value, when its type is one of these, or NULL, which counts as the first."""
        if kind(value.type) not in (*kinds, "NULL"):
            raise self.wrong(what, value.type)
        return value._replace(type=kinds[0]) if value.type == "NULL" else value

    def shown(self, type_: Any) -> str:
        return self.d.shown[kind(type_)] + (f"({type_[1]},{type_[2]})" if kind(type_) == "DEC" and self.d.name != "bigquery" else "")

    def common(self, what: str, *values: E) -> Any:
        """The one type the values convert to by themselves."""
        types = list(dict.fromkeys(value.type for value in values if value.type != "NULL"))
        kinds, others = {kind(type_) for type_ in types}, [type_ for type_ in types if type_ != "STR"]
        if len(types) < 2:
            return types[0] if types else "NULL"
        if kinds <= {*NUMBERS}:
            written_out = self.d.name == "bigquery" and "DEC" in kinds and all(value.literal is not None for value in values if value.type == "FLOAT")
            return "FLOAT" if "FLOAT" in kinds and not written_out else reduce(partial(self.decimal, "max"), others)
        if "STR" in kinds and (self.d.loose or {*others} <= {*DATES} and all(value.literal is not None for value in values if value.type == "STR")):
            found = self.common(what, *(value for value in values if value.type != "STR"))
            return ("DEC", 38, 12) if found == "INT" else found
        if kinds <= {*DATES} and (self.d.loose or kinds == {"DATE", "DATETIME"}):
            return max(types, key=DATES.index)
        raise self.wrong(what, *(value.type for value in values))

    def decimal(self, sign: str, a: Any, b: Any) -> tuple:
        """The type of a result of two numbers, at least one a DECIMAL."""
        if self.d.name == "bigquery":
            return ("DEC", 38, 9)
        (_, p, s), (_, q, t) = (type_ if kind(type_) == "DEC" else ("DEC", self.d.widest, 0) for type_ in (a, b))
        left, right, snow = p - s, q - t, self.d.name == "snowflake"
        scale = {"*": min(s + t, max(s, t, 12)) if snow else s + t, "/": max(s, min(s + 6, 12)) if snow else max(6, s + q + 1)}.get(sign, max(s, t))
        whole = {"*": left + right + (not snow), "/": left + t, "max": max(left, right), "%": max(left, right)}.get(sign, max(left, right) + 1)
        if whole + scale > 38 and not snow:
            scale = max(38 - whole, min(scale, 6))
        return ("DEC", min(whole + scale, 38), scale)

    def convert(self, value: E, type_: Any, what: str) -> E:
        """The value as ``type_``, when it converts by itself."""
        from_, to = kind(value.type), kind(type_)
        if value.type == type_ or from_ == "NULL":
            return E(value.fn, type_, value.literal)
        plain = (from_, to) in {("INT", "FLOAT"), ("INT", "DEC"), ("DEC", "FLOAT"), ("DEC", "DEC"), ("DATE", "DATETIME")}
        written_out = value.literal is not None and (from_ == "STR" and to in DATES or (from_, to) == ("FLOAT", "DEC"))
        if not plain and not written_out and not (self.d.loose and ("STR" in (from_, to) or from_ in DATES and to in DATES)):
            raise self.wrong(what, value.type)
        return self.cast(value, type_)

    def cast(self, value: E, type_: Any, safe: bool = False) -> E:
        from_, to = kind(value.type), kind(type_)
        groups = [{*NUMBERS}, {"INT", "BOOL"} if self.d.name == "bigquery" else {*NUMBERS, "BOOL"}, {*DATES}]
        refuse("NULL" != from_ != to and "STR" not in (from_, to) and not any({from_, to} <= group for group in groups), f"Invalid cast from {self.shown(value.type)} to {self.shown(type_)}")
        def run(e: tuple) -> Any:
            if (v := value.fn(e)) is None or to == from_ != "DEC":
                return v
            try:
                return self.changed(v, from_, to, type_)
            except (SqlError, decimal.InvalidOperation) as error:
                if safe and not isinstance(error, Unsupported):
                    return None
                raise error if isinstance(error, SqlError) else SqlError(f"{v} is out of range for {self.shown(type_)}") from None
        if value.literal is None:
            return E(run, type_)
        literal = run(((), None, []))
        return E(lambda e: literal, type_, literal)

    def changed(self, v: Any, from_: str, to: str, type_: Any) -> Any:
        """The value cast from one kind to another."""
        if to == "STR":
            return text(v, from_, self.d)
        if to in DATES:
            return read_date(v, to, self.d) if from_ == "STR" else fitted(naive(v), to)
        if to == "BOOL" and from_ != "STR":
            return v != 0
        if to == "BOOL":
            yes, no = (words.split()[:{"bigquery": 1, "databricks": 5}.get(self.d.name)] for words in ("true t yes y 1 on", "false f no n 0 off"))
            if (said := v.strip().lower()) not in yes + no:
                raise SqlError(f"Bad bool value: {v!r}")
            return said in yes
        if from_ == "STR":
            whole = to == "INT" and self.d.name != "snowflake"
            if not re.fullmatch(r"\s*[+-]?\d{1,60}\s*" if whole else r"\s*[+-]?(\d{1,60}(\.\d*)?|\.\d+)([eE][+-]?\d{1,3})?\s*", v, re.ASCII):
                raise SqlError(f"Bad {self.shown(type_)} value: {v!r}")
            v = Decimal(v.strip())
        if to == "INT":
            return self.integer(int(half_up(exact(v), 0, ROUND_DOWN if self.d.name == "databricks" else ROUND_HALF_UP)))
        return floating(v) if to == "FLOAT" else dec(exact(v), type_)

    def integer(self, value: int) -> int:
        limit = 10**38 if self.d.name == "snowflake" else 2**63
        if not -limit <= value < limit:
            raise SqlError(f"Integer overflow: {value} is out of range")
        return value

    # Expressions. Each method x_... compiles one kind of tuple.
    def canon(self, node: Any, scope: Scope) -> Any:
        """The expression with its columns by their place, so that amount and o.amount are one."""
        if not isinstance(node, tuple) or not node:
            return node
        if node[0] == "col":
            return node if (at := scope.find(node[1])) is None else ("place", at)
        return tuple(self.canon(item, scope) for item in node)

    def compile(self, node: tuple, scope: Scope) -> E:
        if scope.base and (known := scope.keys.get(self.canon(node, scope.base))):
            at, type_ = known
            return E(lambda e: e[0][at], type_)
        return getattr(self, f"x_{node[0]}")(node, scope)

    def truth(self, node: tuple, scope: Scope, clause: str) -> Callable:
        value = self.compile(node, scope)
        refuse(value.type not in ("BOOL", "NULL"), f"{clause} should be a condition, of type {self.shown('BOOL')}, but has type {self.shown(value.type)}")
        return value.fn

    def x_lit(self, node: tuple, scope: Scope) -> E:
        value = self.integer(node[2]) if node[1] == "INT" else node[2]
        return E(lambda e: value, node[1], value)

    def x_place(self, node: tuple, scope: Scope) -> E:
        """A column by its place in the row, which after GROUP BY is there only when it is a key; compile() has found those."""
        _, name, type_ = (scope.base or scope).columns[node[1]]
        if scope.base:
            raise SqlError(f"SELECT, HAVING or ORDER BY uses the column {name.shown}, which is neither grouped nor aggregated; add it to GROUP BY or use an aggregate such as MAX")
        return E(lambda e: e[0][node[1]], type_)

    def x_col(self, node: tuple, scope: Scope) -> E:
        names, up = node[1], 0
        while scope is not None and (at := scope.find(names)) is None:
            scope, up = scope.outer, up + 1
        if scope is None:
            if len(names) == 1 and METHODS.get(word := names[0].upper()) == "current" and self.d.names.get(word, word) and word not in ("CURRENT_CATALOG", "CURRENT_SCHEMA"):
                return self.x_call(call(word), Scope([], None))
            near = difflib.get_close_matches(names[-1], self.seen, 1)
            raise SqlError(f"Unrecognized name: {shown(names)}" + (f"; did you mean {near[0].shown}?" if near else f"; the columns are {shown(dict.fromkeys(self.seen), ', ')}" if self.seen else ""))
        self.level = min(self.level, scope.level)
        found = self.compile(("place", at), scope)
        return E(reduce(lambda fn, _: lambda e: fn(e[1]), range(up), found.fn), found.type)

    def x_logic(self, node: tuple, scope: Scope) -> E:
        tests, stop = [self.truth(item, scope, node[1]) for item in node[2]], node[1] == "OR"
        def run(e: tuple) -> bool | None:
            unknown = False
            for test in tests:
                if (found := test(e)) is stop:
                    return stop
                unknown = unknown or found is None
            return None if unknown else not stop
        return E(run, "BOOL")

    def x_not(self, node: tuple, scope: Scope) -> E:
        return lift(lambda v: not v, "BOOL", E(self.truth(node[1], scope, "NOT"), "BOOL"))

    def x_is(self, node: tuple, scope: Scope) -> E:
        value = self.compile(node[1], scope)
        value = value if node[2] == "NULL" else self.among(f"IS {node[2]}", value, "BOOL")
        wanted, no = {"NULL": None, "TRUE": True, "FALSE": False}[node[2]], node[3]
        return E(lambda e: (value.fn(e) is wanted) is not no, "BOOL")

    def alike(self, what: str, scope: Scope, *nodes: tuple) -> list[E]:
        """The expressions, all as the one type they share."""
        values = [self.compile(node, scope) for node in nodes]
        type_ = self.common(what, *values)
        return [self.convert(value, type_, what) for value in values]

    def x_minus(self, node: tuple, scope: Scope) -> E:
        value = self.argument("operator -", "N", node[1], scope)
        return lift(lambda v: -v, value.type, value)

    def x_bin(self, node: tuple, scope: Scope) -> E:
        _, sign, a, b = node
        if sign in COMPARED:
            return lift(COMPARED[sign], "BOOL", *self.alike(f"operator {sign}", scope, a, b))
        if a[0] == "interval" and sign == "+":
            a, b = b, a
        if b[0] == "interval" and sign in "+-":
            return self.shift(a, b[2], b[1], scope, sign == "-")
        x, y = self.compile(a, scope), self.compile(b, scope)
        if x.type == "DATE" and y.type == "INT" and sign in "+-":
            return self.shift(a, "DAY", b, scope, sign == "-")
        if x.type in DATES and y.type in DATES and sign == "-":
            right = "DATEDIFF(day, start, end)" if self.d.loose else "DATE_DIFF(end, start, DAY)"
            refuse(self.d.name != "snowflake" or {x.type, y.type} != {"DATE"}, f"The difference of two dates is an INTERVAL, which is not supported here; use {right}")
            return lift(lambda v, w: (v - w).days, "INT", x, y)
        if not {kind(x.type), kind(y.type)} <= {*NUMBERS, "NULL"}:
            raise self.wrong(f"operator {sign}", x.type, y.type)
        type_ = self.numeric(sign, x, y)
        refuse(sign == "DIV" and type_ != "INT", "DIV takes whole numbers here; use TRUNC(a / b)")
        def run(v: Any, w: Any) -> Any:
            if sign in ("/", "%", "DIV") and w == 0:
                raise SqlError(f"Division by zero: {text(v, x.type, self.d)} {sign} 0. Use {self.d.divide} or NULLIF(divisor, 0)")
            if type_ != "INT":
                v, w = (floating(v), floating(w)) if type_ == "FLOAT" else (exact(v), exact(w))
            if sign == "%":
                found = math.fmod(v, w) if type_ == "FLOAT" else v % w if type_ != "INT" else abs(v) % abs(w) * (-1 if v < 0 else 1)
            elif sign == "DIV":
                found = abs(v) // abs(w) * (1 if (v < 0) == (w < 0) else -1)
            else:
                found = v + w if sign == "+" else v - w if sign == "-" else v * w if sign == "*" else v / w
            return self.integer(found) if type_ == "INT" else floating(found) if type_ == "FLOAT" else dec(found, type_)
        return lift(run, type_, x, y)

    def numeric(self, sign: str, x: E, y: E) -> Any:
        """The type of an arithmetic result."""
        kinds = {kind(x.type), kind(y.type)} - {"NULL"}
        if self.d.name == "bigquery" and kinds == {"DEC", "FLOAT"} and any(v.type == "FLOAT" and v.literal is not None for v in (x, y)):
            return ("DEC", 38, 9)
        if "FLOAT" in kinds or sign == "/" and kinds <= {"INT"} and self.d.name != "snowflake":
            return "FLOAT"
        if kinds <= {"INT"} and sign != "/":
            return "INT"
        return self.decimal(sign, *(("DEC", len(str(abs(v.literal))), 0) if v.type == "INT" and v.literal is not None else v.type for v in (x, y)))

    def x_star(self, node: tuple, scope: Scope) -> E:
        raise SqlError("* is only for SELECT * and COUNT(*), and an INTERVAL only to add to a date or take from it")
    x_interval = x_star

    def x_in(self, node: tuple, scope: Scope) -> E:
        if isinstance(node[2], tuple):
            value, *items = self.alike("IN", scope, node[1], *node[2])
            def values(e: tuple) -> list:
                return [item.fn(e) for item in items]
        else:
            value, (plan, rows) = self.compile(node[1], scope), self.subquery(node[2], scope, "IN")
            one, cache = E(lambda e: e[0][0], plan.columns[0][1]), {}
            type_ = self.common("IN", value, one)
            value, one = self.convert(value, type_, "IN"), self.convert(one, type_, "IN")
            def values(e: tuple) -> set:
                if cache.get("rows") is not (found := rows(e)):
                    cache.update(rows=found, values={one.fn((row, None, ())) for row in found})
                return cache["values"]
        def run(e: tuple) -> bool | None:
            v, found = value.fn(e), values(e)
            return False if not found else None if v is None else True if v in found else None if None in found else False
        return E(run, "BOOL")

    def x_like(self, node: tuple, scope: Scope) -> E:
        _, a, b, fold = node
        escape = "" if self.d.name == "snowflake" else "\\"
        def run(value: str, pattern: str) -> bool:
            self.tick(1 + len(value) * len(pattern) // 1000)
            return like(value.lower(), pattern.lower(), escape) if fold else like(value, pattern, escape)
        return lift(run, "BOOL", *(self.convert(self.compile(item, scope), "STR", "operator LIKE") for item in (a, b)))

    def x_case(self, node: tuple, scope: Scope) -> E:
        tests = [self.truth(test, scope, "WHEN") for test, _ in node[1]]
        chosen = self.alike("CASE", scope, *(value for _, value in node[1]), node[2])
        return E(lambda e: next((value for test, value in zip(tests, chosen, strict=False) if test(e)), chosen[-1]).fn(e), chosen[-1].type)

    def x_cast(self, node: tuple, scope: Scope) -> E:
        return self.cast(self.compile(node[1], scope), node[2], node[3])

    def x_subquery(self, node: tuple, scope: Scope) -> E:
        plan, rows = self.subquery(node[1], scope, "A subquery used as a value")
        def run(e: tuple) -> Any:
            refuse(len(found := rows(e)) > 1, "Scalar subquery produced more than one element; use IN, an aggregate or LIMIT 1")
            return found[0][0] if found else None
        return E(run, plan.columns[0][1])

    def x_exists(self, node: tuple, scope: Scope) -> E:
        rows = self.subquery(node[1], scope, None)[1]
        return E(lambda e: bool(rows(e)), "BOOL")

    def subquery(self, query: Space, scope: Scope, what: str | None) -> tuple[Space, Callable]:
        """A subquery's plan and its rows, computed once when it does not use the outer row."""
        before, self.level = self.level, math.inf
        plan, cache = self.query(query, scope), []
        alone, self.level = self.level > scope.level, min(before, self.level)
        refuse(what and len(plan.columns) != 1, f"{what} must have one column, not {len(plan.columns)}")
        def rows(e: tuple) -> list[tuple]:
            if not alone:
                return plan.run(e)
            if not cache:
                cache.append(plan.run(e))
            return cache[0]
        return plan, rows

    # Functions.
    def x_call(self, node: tuple, scope: Scope) -> E:
        _, name, args, modifiers = node
        window = modifiers and modifiers[2]
        if name in MACROS and len(args) == MACROS[name][0]:
            made = MACROS[name][1](*args)
            return self.compile((*made[:3], modifiers) if modifiers and made[0] == "call" else made, scope)
        if window:
            return self.window(name, args, modifiers, scope)
        refuse(name in RANKINGS, f"{name} needs an OVER clause")
        if name in AGGREGATES:
            refuse(not scope.base, f"Aggregate function {name} is not allowed here; use it in SELECT or HAVING, or in a subquery")
            at, (type_, fold) = len(scope.keys) + len(scope.sums), self.aggregate(name, args, modifiers, scope.base)
            scope.sums.append(fold)
            return E(lambda e: e[0][at], type_)
        refuse(modifiers, f"{name} takes no DISTINCT or ORDER BY; only an aggregate does")
        if name in METHODS:
            return getattr(self, METHODS[name])(name, args, scope)
        if name not in FUNCTIONS and (self.d.name, name) not in OWN:
            raise unknown(name, self.d)
        signs, type_, function = OWN.get((self.d.name, name)) or FUNCTIONS[name]
        signs = signs[0] * max(len(args), 1) if "*" in signs else signs
        least, signs = len(signs.partition("?")[0]), signs.replace("?", "")
        takes(name, args, least, len(signs))
        values = [self.argument(f"function {name}", sign, arg, scope) for arg, sign in zip(args, signs, strict=False)]
        return lift(function, values[0].type if type_ == "=" else type_, *values)

    def current(self, name: str, args: tuple, scope: Scope) -> E:
        refuse(args, NO_ZONES)
        type_ = "DATETIME" if name == "CURRENT_TIMESTAMP" and self.d.name == "snowflake" else name.removeprefix("CURRENT_")
        value = self.session[type_] if type_ in self.session else fitted(self.today, type_)
        return E(lambda e: value, "STR" if type_ in self.session else type_)

    def argument(self, what: str, sign: str, node: tuple, scope: Scope) -> E:
        """An argument as its letter in FUNCTIONS says."""
        if sign == "A":
            return self.moment(what, node, scope)
        value = self.compile(node, scope)
        return self.among(what, value, *NUMBERS) if sign == "N" else self.convert(value, SIGNS[sign], what)

    def chosen(self, name: str, args: tuple, scope: Scope) -> E:
        """COALESCE, GREATEST and LEAST; a NULL makes the last two NULL, but not in Databricks."""
        takes(name, args, 1, 1000)
        values = self.alike(f"function {name}", scope, *args)
        def run(e: tuple) -> Any:
            if name == "COALESCE":
                return next((v for value in values if (v := value.fn(e)) is not None), None)
            there = [v for value in values if (v := value.fn(e)) is not None]
            return (max if name == "GREATEST" else min)(there) if there and (len(there) == len(values) or self.d.name == "databricks") else None
        return E(run, values[0].type)

    def rounded(self, name: str, args: tuple, scope: Scope) -> E:
        takes(name, args, 1, 1 + (name in ("ROUND", "TRUNC")))
        value, digits = self.compile(args[0], scope), 0
        if self.d.loose and len(args) == 2 and value.type in (*DATES, "STR"):  # TRUNC(date, 'month')
            return self.date_trunc(name, (args[1], ("cast", args[0], "DATE", False)), scope, "DATE")
        value = self.argument(f"function {name}", "N", args[0], scope)
        if len(args) > 1:
            places = self.compile(args[1], scope)
            refuse(places.type != "INT" or places.literal is None or not -38 <= (digits := places.literal) <= 20, f"The second argument of {name} must be a whole number written out, from -38 to 20")
        type_ = value.type
        if kind(type_) == "DEC" and self.d.name != "bigquery":
            scale = max(min(digits, type_[2]), 0)
            type_ = ("DEC", min(type_[1] - type_[2] + scale + 1, 38), scale)
        elif type_ == "INT" and self.d.name == "bigquery":
            type_ = "FLOAT"
        elif type_ == "FLOAT" and name in ("CEIL", "FLOOR") and self.d.name == "databricks":
            type_ = "INT"
        def run(v: Any) -> Any:
            if type_ == value.type == "FLOAT" and self.d.name != "databricks":  # the double itself, not as it is written: ROUND(1.005, 2) is 1
                v = Decimal(v) if self.d.name == "bigquery" else Decimal(floating(v * 10.0**digits)).scaleb(-digits)
            found = half_up(exact(v), digits, ROUNDS[name])
            return floating(found) if type_ == "FLOAT" else self.integer(int(found)) if type_ == "INT" else dec(found, type_)
        return lift(run, type_, value)

    # Dates.
    def part(self, node: Any, extracting: bool = False) -> str:
        """The date part an argument names, a week with the day it begins on."""
        loose, said, day = self.d.loose, node if isinstance(node, str) else None, "" if self.d.loose else " SUNDAY"
        if node[0] == "part" or node[:2] == ("lit", "STR") and loose:
            said = node[-1].upper()
        elif node[:2] == ("call", "WEEK") and node[2] and node[2][0][0] == "col" and not loose:  # WEEK(MONDAY)
            said, day = "WEEK", f" {node[2][0][1][-1].upper()}"
        said = SHORT.get(said, said) if loose else said
        said = (f"WEEK{day}" if day else "ISOWEEK") if said == "WEEK" else said
        said = "WEEK MONDAY" if said == "ISOWEEK" and not extracting else said
        if said not in (EXTRACTS if extracting else {*SPANS, *MONTHLY}) and said not in SPANS:
            raise SqlError(f"A valid date part is required, such as YEAR, QUARTER, MONTH, WEEK, DAY, HOUR, MINUTE or SECOND{f', not {said}' if said else ''}")
        return said

    def moment(self, name: str, node: tuple, scope: Scope) -> E:
        """A date argument; a text converts by itself where the dialect says so, or when it is written out."""
        value = self.compile(node, scope)
        if value.type == "STR":
            timed = value.literal is None or len(value.literal.strip()) > 10
            value = self.convert(value, "DATE" if not timed else "DATETIME" if self.d.name == "snowflake" else "TIMESTAMP", name)
        return self.among(name, value, *DATES)

    def strict(self, type_: str, part: str, what: str) -> None:
        """BigQuery has no hours in a DATE, and no months in a TIMESTAMP's arithmetic."""
        wrong = type_ == "DATE" and part in UNITS and part != "DAY" or type_ == "TIMESTAMP" and part not in UNITS
        refuse(wrong and self.d.name == "bigquery", f"{what} of a {type_} by {part.split()[0]} is not supported; CAST it to DATETIME first")

    def shift(self, node: tuple, part: Any, count: tuple, scope: Scope, back: bool = False) -> E:
        value, n, part = self.moment("date arithmetic", node, scope), self.convert(self.compile(count, scope), "INT", "an INTERVAL"), self.part(part)
        self.strict(value.type, part, "Adding")
        wider = value.type == "DATE" and part in UNITS and part != "DAY"
        type_ = value.type if not wider else "TIMESTAMP" if self.d.name == "databricks" else "DATETIME"
        return lift(lambda v, by: fitted(shifted(v, part, -by if back else by), type_), type_, value, n)

    def date_add(self, name: str, args: tuple, scope: Scope) -> E:
        """BigQuery's (date, INTERVAL n part), Snowflake's and Databricks's (part, n, date), Databricks's (date, n)."""
        back = name == "DATE_SUB"
        if len(args) == 2 and args[1][0] == "interval":
            return self.shift(args[0], args[1][2], args[1][1], scope, back)
        if len(args) == 3 and self.d.loose:
            return self.shift(args[2], args[0], args[1], scope, back)
        if len(args) == 2 and self.d.name == "databricks":
            return self.shift(("cast", args[0], "DATE", False), "DAY", args[1], scope, back)
        raise SqlError("Write it as " + {"bigquery": "DATE_ADD(date, INTERVAL n DAY)", "snowflake": "DATEADD(day, n, date)", "databricks": "date_add(date, n)"}[self.d.name])

    def date_diff(self, name: str, args: tuple, scope: Scope) -> E:
        """BigQuery's (end, start, part), Snowflake's and Databricks's (part, start, end), Databricks's (end, start)."""
        if len(args) == 2 and self.d.name == "databricks":
            args = ("DAY", ("cast", args[1], "DATE", False), ("cast", args[0], "DATE", False))
        refuse(len(args) != 3, "Write it as " + ("DATE_DIFF(end, start, DAY)" if not self.d.loose else "DATEDIFF(day, start, end)"))
        part, start, end = args if self.d.loose else args[::-1]
        part, start, end = self.part(part), self.moment(f"function {name}", start, scope), self.moment(f"function {name}", end, scope)
        type_ = self.common(f"function {name}", start, end)
        self.strict(type_, part, "The difference")
        whole = self.d.name == "databricks" or type_ == "TIMESTAMP" and self.d.name == "bigquery"
        return lift(lambda v, w: passed(part, naive(w), naive(v), whole), "INT", start, end)

    def date_trunc(self, name: str, args: tuple, scope: Scope, type_: str | None = None) -> E:
        refuse(len(args) != 2, f"DATE_TRUNC takes a date and a part. {NO_ZONES}")
        node, part = args[::-1] if self.d.loose else args
        value, part = self.moment("function DATE_TRUNC", node, scope), self.part(part)
        self.strict(value.type if value.type == "DATE" else "", part, "The start")
        type_ = type_ or ("TIMESTAMP" if self.d.name == "databricks" and value.type == "DATE" else value.type)
        return lift(lambda v: fitted(start_of(part, naive(v)), type_), type_, value)

    def last_day(self, name: str, args: tuple, scope: Scope) -> E:
        part = self.part(args[1]) if len(args) == 2 else "MONTH"
        refuse(not 1 <= len(args) <= 2 or part in UNITS, "LAST_DAY takes a date and maybe WEEK, MONTH, QUARTER or YEAR")
        return lift(lambda v: (shifted(start_of(part, naive(v)), part, 1) - timedelta(1)).date(), "DATE", self.moment("function LAST_DAY", args[0], scope))

    def x_extract(self, node: tuple, scope: Scope) -> E:
        value, whole = self.moment("function EXTRACT", node[2], scope), isinstance(node[1], str)
        if node[1] == ("part", "DATE") and not self.d.loose:
            return self.cast(value, "DATE")
        part = self.part(node[1], True)
        self.strict(value.type if value.type == "DATE" and part in UNITS else "", part, "A part")
        if part == "SECOND" and not whole and self.d.name == "databricks":  # there with its fraction, but not in second()
            return lift(lambda v: half_up(Decimal(naive(v).second * 10**6 + naive(v).microsecond) / 10**6, 6), ("DEC", 8, 6), value)
        less = part == "DAYOFWEEK" and self.d.name == "snowflake"  # Sunday is 0 there, 1 elsewhere
        return lift(lambda v: EXTRACTS[part](naive(v)) - less, "INT", value)

    def made(self, type_: str, args: tuple, scope: Scope) -> E:
        """DATE(...), DATETIME(...) and TIMESTAMP(...): of another moment, or of whole numbers."""
        if len(args) == 1:
            return self.cast(self.among(f"function {type_}", self.compile(args[0], scope), *DATES, "STR"), type_)
        refuse(len(args) != {"DATE": 3, "DATETIME": 6}.get(type_), f"{type_} takes one value, or whole numbers from the year on. {NO_ZONES}")
        def build(*given: int) -> date:
            try:
                return (date if type_ == "DATE" else datetime)(*given)
            except (ValueError, OverflowError):
                raise SqlError(f"{type_}{given} is not a date") from None
        return lift(build, type_, *(self.convert(self.compile(arg, scope), "INT", f"function {type_}") for arg in args))

    def format_date(self, name: str, args: tuple, scope: Scope) -> E:
        """BigQuery's (format, date), elsewhere (date, format), where one argument is a cast to text."""
        if len(args) == 1 and self.d.loose:
            return self.cast(self.compile(args[0], scope), "STR")
        refuse(len(args) != 2, f"A date formatting function takes a date and a format. {NO_ZONES}")
        node, pattern = args if self.d.loose else args[::-1]
        value, pattern = self.moment("date formatting", node, scope), self.compile(pattern, scope)
        refuse(pattern.type != "STR" or pattern.literal is None, "The date format must be a text written out")
        codes = self.d.formats(pattern.literal)
        if odd := [code for code in codes if isinstance(code, str) and code not in CODES]:
            raise SqlError(f"The date format {pattern.literal!r} has {odd[0].lstrip('?')!r}, which is not supported here")
        return lift(lambda v: sized(written(v, codes)), "STR", value)

    def x_read(self, node: tuple, scope: Scope) -> E:
        """TO_DATE(text) and TO_NUMBER(text, precision, scale), which are casts; TRY_ makes NULL of what cannot be read."""
        _, type_, safe, args = node
        if kind(type_) == "DEC" and len(args) in (2, 3) and all(arg[:2] == ("lit", "INT") for arg in args[1:]):
            type_, args = ("DEC", args[1][2], args[2][2] if len(args) > 2 else 0), args[:1]
            refuse(not 0 <= type_[2] < type_[1] <= 38, "A number has 1 to 38 digits, and its scale is within them")
        refuse(len(args) != 1, "Reading a text by a format is not supported here; make it 2025-01-31 with SUBSTR and ||, then CAST it")
        return self.cast(self.compile(args[0], scope), type_ if type_ != ("DEC", 38, 0) else "INT", safe)

    # Aggregates and windows.
    def aggregate(self, name: str, args: tuple, modifiers: tuple, scope: Scope, windowed: bool = False) -> tuple[Any, Callable]:
        """The type, and a function that gives a new fold: add(environment) and get(). ``scope`` is of the rows before grouping."""
        distinct, order, _ = modifiers or (False, (), None)
        joins, star = name == "STRING_AGG", args[:1] == (("star",),)
        takes(name, args, 1, 1 + joins)
        refuse(star and (name != "COUNT" or distinct), "* is only for COUNT(*)")
        refuse(order and not joins, f"{name} takes no ORDER BY; order the query")
        refuse(distinct and any(self.canon(item[0], scope) != self.canon(args[0], scope) for item in order), f"{name}(DISTINCT x) can be ordered only by x")
        value, sign = E(lambda e: 1, "INT") if star else self.compile(args[0], scope), "," if self.d.name == "bigquery" else ""
        type_, size, total, average = value.type, kind(value.type), value.type, "FLOAT"
        if name in ("SUM", "AVG", "LOGICAL_AND", "LOGICAL_OR"):
            self.among(f"aggregate function {name}", value, *(NUMBERS if name in ("SUM", "AVG") else ("BOOL",)))
        if joins:
            value, by = self.convert(value, "STR", "aggregate function STRING_AGG"), self.keys(order, scope)
            refuse(len(args) == 2 and not isinstance(sign := self.compile(args[1], scope).literal, str), "The separator of STRING_AGG must be a text written out")
        if size == "DEC" or size == "INT" and self.d.name == "snowflake":
            _, p, s = type_ if size == "DEC" else ("DEC", 38, 0)
            total = type_ if size == "INT" else ("DEC", min(p + 10, 38) if self.d.name == "databricks" else 38, s)
            average = {"bigquery": ("DEC", 38, 9), "snowflake": ("DEC", 38, max(s, min(s + (3 if windowed else 6), 12)))}.get(self.d.name) or ("DEC", min(p + 4, 38), min(s + 4, max(38 - (p - s), 6)))
        type_ = {"COUNT": "INT", "APPROX_COUNT_DISTINCT": "INT", "SUM": total, "AVG": average, "STRING_AGG": "STR", "LOGICAL_AND": "BOOL", "LOGICAL_OR": "BOOL"}.get(name, type_)
        type_ = "INT" if type_ == "NULL" else type_
        step = {"SUM": operator.add, "AVG": operator.add, "MAX": max, "LOGICAL_OR": max, "MIN": min, "LOGICAL_AND": min}.get(name, lambda first, other: first)
        unique, sums = distinct or name == "APPROX_COUNT_DISTINCT", name in ("SUM", "AVG")
        def finish(v: Any) -> Any:
            """A sum or an average, exact until here, as the answer's type."""
            if type_ in ("FLOAT", "INT"):
                return floating(v) if type_ == "FLOAT" else self.integer(int(v))
            return dec(Decimal(v.numerator) / Decimal(v.denominator) if isinstance(v, Fraction) else v, type_)
        class Fold:
            def __init__(fold) -> None:
                fold.count, fold.total, fold.texts, fold.seen = 0, None, [], set()
            def add(fold, e: tuple) -> None:
                if (v := value.fn(e)) is None or v in fold.seen:
                    return
                if unique:
                    fold.seen.add(v)
                fold.count += 1
                if joins:
                    fold.texts.append((e, v))
                v = Fraction(v) if sums and isinstance(v, float) else v
                fold.total = v if fold.count == 1 else step(fold.total, v)
            def get(fold) -> Any:
                if name in ("COUNT", "APPROX_COUNT_DISTINCT"):
                    return fold.count
                if not fold.count:
                    return "" if joins and self.d.name == "snowflake" else None
                if joins:
                    sized("", sum(len(v) + len(sign) for _, v in fold.texts))
                    return sign.join(v for _, v in self.sorted(fold.texts, by, lambda item: item[0]))
                return finish(Fraction(fold.total) / fold.count if name == "AVG" else fold.total) if sums else fold.total
        return type_, Fold

    def keys(self, order: tuple, scope: Scope) -> list[tuple]:
        """ORDER BY's items: a function, whether downwards, whether NULLs come first."""
        return [(self.compile(node, scope).fn, down, first) for node, down, first in order]

    def sorted(self, items: list, keys: list[tuple], env: Callable) -> list:
        self.tick(len(items) if keys else 0)
        for fn, down, first in reversed(keys):
            known = [(fn(env(item)), item) for item in items]
            nulls = [item for v, item in known if v is None]
            rest = [item for _, item in sorted((pair for pair in known if pair[0] is not None), key=lambda pair: pair[0], reverse=down)]
            items = nulls + rest if first else rest + nulls
        return items

    def window(self, name: str, args: tuple, modifiers: tuple, scope: Scope) -> E:
        refuse(scope.windows is None, f"The window function {name} is not allowed here; use it in SELECT, QUALIFY or ORDER BY, or in a subquery that you filter")
        refuse(name not in AGGREGATES | RANKINGS, f"{name} is not a window function here; {unknown(name, self.d)}")
        distinct, inner, (parts, order) = modifiers
        refuse(name in RANKINGS and not order and not (self.d.name == "bigquery" and name in ("ROW_NUMBER", "FIRST_VALUE", "LAST_VALUE")), f"{name} OVER needs an ORDER BY in its window")
        refuse(distinct and (order or name in RANKINGS) or name in RANKINGS and inner, f"{name} OVER (...) takes no DISTINCT or ORDER BY of its own here")
        windows, scope.windows = scope.windows, None  # a window's own arguments hold none
        by, groups = self.keys(order, scope), [self.compile(part, scope).fn for part in parts]
        type_, rows = self.ranking(name, args, scope) if name in RANKINGS else self.aggregate(name, args, (distinct, inner, None), scope, True)
        scope.windows = windows
        def running(own: list[tuple], first: list[int], last: list[int]) -> list:
            """An aggregate of the rows up to each one's last peer; without an order that is all of them."""
            state, done, found = rows(), 0, []
            for end in last:
                if end >= done:
                    for e in own[done:end + 1]:
                        state.add(e)
                    done, value = end + 1, state.get()
                found.append(value)
            return found
        def values(envs: list[tuple]) -> list:
            found, places = [None] * len(envs), {}
            for at, e in enumerate(envs):
                places.setdefault(tuple(fn(e) for fn in groups), []).append(at)
            for members in places.values():
                members = self.sorted(members, by, lambda at: envs[at])
                own = [envs[at] for at in members]
                ranks = [tuple(fn(e) for fn, _, _ in by) for e in own]
                peers = [(run[0], run[-1]) for _, same in groupby(range(len(own)), ranks.__getitem__) for run in [list(same)] for _ in run]  # each row's first and last peer
                for at, v in zip(members, (rows if name in RANKINGS else running)(own, *zip(*peers, strict=True)), strict=True):
                    found[at] = v
            return found
        scope.windows.append(values)
        slot = len(scope.windows) - 1
        return E(lambda e: e[2][slot], type_)

    def ranking(self, name: str, args: tuple, scope: Scope) -> tuple[Any, Callable]:
        """The type, and a function from a partition's sorted rows, with each one's first and last peer, to their values."""
        least, most = {"LAG": (1, 3), "LEAD": (1, 3), "FIRST_VALUE": (1, 1), "LAST_VALUE": (1, 1)}.get(name, (0, 0))
        takes(name, args, least, most)
        if name in ("LAG", "LEAD"):
            by = self.compile(args[1], scope).literal if len(args) > 1 else 1
            refuse(not isinstance(by, int) or by < 0, f"The second argument of {name} must be a whole number written out")
            value, other = self.alike(f"function {name}", scope, args[0], args[2] if len(args) > 2 else NULL)
            by = by if name == "LEAD" else -by
            return value.type, lambda rows, first, last: [value.fn(rows[n + by]) if 0 <= n + by < len(rows) else other.fn(e) for n, e in enumerate(rows)]
        if args:  # the last value is of the whole window in Snowflake, up to the current row's peers elsewhere
            value = self.compile(args[0], scope)
            whole = self.d.name == "snowflake"
            return value.type, lambda rows, first, last: [value.fn(rows[0 if name == "FIRST_VALUE" else -1 if whole else at]) for at in last]
        def ranks(rows: list, first: list, last: list) -> list:
            order = {at: n for n, at in enumerate(sorted(set(first)), 1)}
            return [n + 1 if name == "ROW_NUMBER" else at + 1 if name == "RANK" else order[at] for n, at in enumerate(first)]
        return "INT", ranks

    # Queries. A plan has its columns, (name, type), and run(outer environment), its rows.
    def query(self, node: Space, outer: Scope | None) -> Space:
        before, self.ctes = self.ctes, dict(self.ctes)
        for at, (name, inner) in enumerate(node.ctes):
            refuse(name in [other for other, _ in node.ctes[:at]], f"WITH defines {name.shown} twice")
            plan, rows = self.subquery(inner, Scope([], None), None)
            self.ctes[name] = Space(columns=plan.columns, run=lambda e, rows=rows: rows(None))
        plan = self.body(node.body, outer, node.order)
        self.ctes, end = before, None if node.limit is None else node.offset + node.limit
        return Space(columns=plan.columns, run=lambda e: plan.run(e)[node.offset:end])

    def body(self, node: Space, outer: Scope | None, order: tuple) -> Space:
        if node.kind == "select":
            return self.select(node, outer, order)
        plan = self.query(node.query, outer) if node.kind == "query" else self.united(node, outer)
        if not order:
            return plan
        scope = Scope([(None, *column) for column in plan.columns], outer)
        keys = self.keys(tuple((self.ordinal(item, [("place", at) for at in range(len(plan.columns))], "ORDER BY"), down, first) for item, down, first in order), scope)
        return Space(columns=plan.columns, run=lambda e: self.sorted(plan.run(e), keys, lambda row: (row, e, [])))

    def united(self, node: Space, outer: Scope | None) -> Space:
        plans = [self.body(part, outer, ()) for part in node.parts]
        refuse(len({len(plan.columns) for plan in plans}) > 1, f"UNION: the queries have different numbers of columns: {', '.join(str(len(plan.columns)) for plan in plans)}")
        columns = [[E(lambda e, at=at: e[0][at], type_) for at, (_, type_) in enumerate(plan.columns)] for plan in plans]
        types = [self.common("UNION", *same) for same in zip(*columns, strict=True)]
        fns = [[self.convert(value, type_, "UNION").fn for value, type_ in zip(own, types, strict=True)] for own in columns]
        def run(e: tuple) -> list[tuple]:
            rows = [tuple(fn((row, None, ())) for fn in own) for plan, own in zip(plans, fns, strict=True) for row in plan.run(e)]
            self.tick(len(rows))
            return rows if node.every else list(dict.fromkeys(rows))
        return Space(columns=[(name, type_) for (name, _), type_ in zip(plans[0].columns, types, strict=True)], run=run)

    def ordinal(self, node: tuple, items: list, clause: str) -> tuple:
        """GROUP BY 1 and ORDER BY 1 are of the first item selected."""
        if node[:2] != ("lit", "INT"):
            return node
        refuse(not 1 <= node[2] <= len(items), f"{clause} position {node[2]} is not in the SELECT list, which has {len(items)} items")
        return items[node[2] - 1]

    def source(self, node: tuple, outer: Scope | None, hints: list) -> tuple[list[tuple], Callable]:
        """The columns of a FROM, and a function from the outer environment to its rows; ``hints`` are WHERE's conditions."""
        if node[0] == "join":
            return self.join(node, outer, hints)
        if node[0] == "query":
            plan, alias = self.query(node[1], outer), node[2]
        else:
            path, alias = node[1], node[2] or node[1][-1]
            plan = self.ctes.get(path[0]) if len(path) == 1 else None
            if plan is None:
                table = self.catalog(path)
                plan = Space(columns=[(column.name, column.type) for column in table.columns], run=lambda e: self.tick(len(table.rows)) or table.rows)
        return [(alias, *column) for column in plan.columns], plan.run

    def join(self, node: tuple, outer: Scope | None, hints: list) -> tuple[list[tuple], Callable]:
        _, side, a, b, on = node
        (left, lrows), (right, rrows) = self.source(a, outer, hints), self.source(b, outer, hints)
        if both := {alias for alias, *_ in left if alias} & {alias for alias, *_ in right if alias}:
            raise SqlError(f"Duplicate table alias {min(both).shown} in the FROM clause; give each table its own alias")
        joint, ours, theirs = Scope(left + right, outer), Scope(left, outer), Scope(right, outer)
        # What must be equal on both sides, found by a dictionary instead of by trying every pair.
        equal: list[tuple] = []
        for test in [*conditions(on), *(hints if side in ("CROSS", "INNER") else [])]:
            for one, two in ((test[2], test[3]), (test[3], test[2])) if test[:2] == ("bin", "=") else ():
                if self.within(one, ours, joint) and self.within(two, theirs, joint):
                    x, y = self.compile(one, ours), self.compile(two, theirs)
                    type_ = self.common("operator =", x, y)
                    equal.append((self.convert(x, type_, "operator =").fn, self.convert(y, type_, "operator =").fn))
                    break
        test, blank_l, blank_r = self.truth(on, joint, "ON") if on else None, (None,) * len(left), (None,) * len(right)
        def run(e: tuple) -> list[tuple]:
            twos, out, used, places = rrows(e), [], set(), {}
            for at, row in enumerate(twos):
                places.setdefault(tuple(g((row, e, ())) for _, g in equal), []).append(at)
            for row in lrows(e):
                key = tuple(f((row, e, ())) for f, _ in equal)
                near = places.get(key, ()) if None not in key else ()
                self.tick(1 + len(near))
                hits = [at for at in near if test is None or test((row + twos[at], e, ()))]
                used.update(hits)
                out += [row + twos[at] for at in hits] or ([row + blank_r] if side in ("LEFT", "FULL") else [])
            if side in ("RIGHT", "FULL"):
                out += [blank_l + row for at, row in enumerate(twos) if at not in used]
            return out
        return left + right, run

    def within(self, node: Any, scope: Scope, joint: Scope) -> bool:
        """Whether an expression has columns, all of this side alone, and no subquery and no aggregate."""
        columns: list[tuple] = []
        def walk(item: Any) -> bool:
            if isinstance(item, tuple) and item[:1] == ("col",):
                columns.append(item[1])
                return True
            return not isinstance(item, Space) and (not isinstance(item, tuple) or item[1:2] != () and item[1] not in AGGREGATES | RANKINGS and all(map(walk, item)) if item else True)
        return walk(node) and bool(columns) and all(joint.find(names) is not None and scope.find(names) is not None for names in columns)

    def renamed(self, node: Any, aliases: dict, scope: Scope, first: bool, within: bool = False) -> Any:
        """The expression with SELECT's aliases put in; ``first``: also where a column has the name; ``within``: inside an aggregate too."""
        if not isinstance(node, tuple) or not node or totals(node) and not within:
            return node
        if totals(node):
            node = tuple(self.renamed(item, aliases, scope, first) for item in node)
            refuse(self.summing(node[2]), f"{node[1]} is of an alias that is itself an aggregate. An alias wins over a column of its name here; write the column as table.column")
            return node
        if node[0] == "col":
            if len(node[1]) > 1 or node[1][0] not in aliases or not first and scope.find(node[1]) is not None:
                return node
            refuse(aliases[node[1][0]] is None, f"Name {node[1][0].shown} is ambiguous: two selected columns have it")
            return aliases[node[1][0]]
        return tuple(self.renamed(item, aliases, scope, first, within) for item in node)

    def summing(self, node: Any) -> bool:
        """Whether an expression has an aggregate, in no subquery."""
        if not isinstance(node, tuple) or not node or node[0] == "col":
            return False
        return totals(node) or any(map(self.summing, node))

    def items(self, node: Space, columns: list[tuple]) -> list[tuple]:
        """What SELECT lists, * written out: (expression, name)."""
        found = []
        for item in node.items:
            if item[0] == "star":
                own = [(("place", at), name) for at, (alias, name, _) in enumerate(columns) if item[1] in (None, alias)]
                if gone := [name for name in item[2] if name not in [known for _, known in own]]:
                    raise SqlError(f"Column {gone[0].shown} after SELECT * EXCEPT is not there")
                refuse(not own, "SELECT * must have a FROM clause" if item[1] is None else f"Unrecognized name: {item[1].shown}")
                found += [(value, name) for value, name in own if name not in item[2]]
                continue
            shown = " ".join(item[3].split())  # a column without a name is f0_ in BigQuery, elsewhere the expression as written
            made = {"bigquery": Name(f"f{len(found)}_"), "snowflake": Name(shown.upper(), shown.upper())}.get(self.d.name, Name(shown))
            found.append((item[1], item[2] or (item[1][1][-1] if item[1][0] == "col" else made)))
        return found

    def select(self, node: Space, outer: Scope | None, order: tuple) -> Space:
        columns, rows = self.source(node.source, outer, conditions(node.where)) if node.source else ([], lambda e: [()])
        scope, items, aliases = Scope(columns, outer), self.items(node, columns), {}
        self.seen = tuple(name for _, name, _ in columns) or self.seen
        for at, (value, name) in enumerate(items):
            if self.d.loose:  # an alias to the left can be used
                value = self.renamed(value, aliases, scope, False)
                items[at] = value, name
            aliases[name] = value if name not in aliases or self.canon(aliases[name], scope) == self.canon(value, scope) else None
        exprs = [value for value, _ in items]
        def clause(value: tuple | None, word: str) -> tuple | None:
            if value and value[:2] == ("lit", "INT") and word in ("GROUP BY", "ORDER BY"):
                return self.ordinal(value, exprs, word)
            # Within an expression a column wins, but in BigQuery's and Databricks's ORDER BY and in BigQuery's HAVING.
            first = word in self.d.alias_first and (value and value[0] == "col" or self.d.name != "snowflake" and word != "GROUP BY")
            return self.renamed(value, aliases, scope, first, self.d.name == "bigquery" and word != "GROUP BY")
        where = self.truth(clause(node.where, "WHERE") if self.d.name == "snowflake" else node.where, scope, "WHERE") if node.where else None
        having, qualify = clause(node.having, "HAVING"), clause(node.qualify, "QUALIFY")
        order = tuple((clause(value, "ORDER BY"), down, first) for value, down, first in order)
        group = [value for value in exprs if not self.summing(value)] if node.group == "ALL" else [clause(value, "GROUP BY") for value in node.group or ()]
        grouped = node.group is not None or any(map(self.summing, [*exprs, having, qualify, *(value for value, _, _ in order)]))
        refuse(having and not grouped or any(map(self.summing, group)), "GROUP BY cannot hold an aggregate" if grouped else "HAVING needs GROUP BY or an aggregate; use WHERE to filter rows")
        inner = Scope([], outer) if grouped else scope
        keys = list({self.canon(value, scope): self.compile(value, scope) for value in group}.items())
        if grouped:
            inner.base, inner.keys = scope, {key: (at, value.type) for at, (key, value) in enumerate(keys)}
        keep = self.truth(having, inner, "HAVING") if having else None
        inner.windows = []
        chosen = [self.compile(value, inner) for value in exprs]
        passes = self.truth(qualify, inner, "QUALIFY") if qualify else None
        refuse(qualify and not inner.windows, "QUALIFY needs a window function; use HAVING or WHERE")
        sorting = self.keys(order, inner)
        known = [self.canon(item, scope) for item in exprs]
        refuse(node.distinct and any(self.canon(value, scope) not in known for value, _, _ in order), "ORDER BY after SELECT DISTINCT can use only what is selected")
        def run(e: tuple) -> list[tuple]:
            envs = [env for row in rows(e) if not where or where((row, e, ())) for env in [(row, e, [])]]
            self.tick(len(envs))
            if grouped:
                groups: dict = {} if group else {(): [fold() for fold in inner.sums]}
                for env in envs:
                    key = tuple(value.fn(env) for _, value in keys)
                    for fold in groups.get(key) or groups.setdefault(key, [fold() for fold in inner.sums]):
                        fold.add(env)
                envs = [((*key, *(fold.get() for fold in folds)), e, []) for key, folds in groups.items()]
                envs = [env for env in envs if keep(env)] if keep else envs
            for window in inner.windows:
                for env, value in zip(envs, window(envs), strict=True):
                    env[2].append(value)
            envs = [env for env in envs if passes(env)] if passes else envs
            self.tick(len(envs) * len(chosen) // 8)
            if node.distinct:
                first: dict = {}
                for env in envs:
                    first.setdefault(tuple(value.fn(env) for value in chosen), env)
                envs = list(first.values())
            return [tuple(value.fn(env) for value in chosen) for env in self.sorted(envs, sorting, lambda env: env)]
        return Space(columns=[(name, value.type) for value, (_, name) in zip(chosen, items, strict=True)], run=run)

    # Statements.
    def statement(self, node: Space) -> Result:
        if node.kind == "SELECT":
            plan = self.query(node.query, None)
            return Result("SELECT", [Column(name, "INT" if type_ == "NULL" else type_) for name, type_ in plan.columns], plan.run(None))
        table = self.catalog(node.path)
        if node.kind == "INSERT":
            return self.insert(node, table)
        scope = Scope([(node.alias or node.path[-1], column.name, column.type) for column in table.columns], None)
        self.seen, names, changes = tuple(column.name for column in table.columns), [column.name for column in table.columns], {}
        test = self.truth(node.where, scope, "WHERE") if node.where else lambda e: True
        self.tick(len(table.rows))
        hits = [test((row, None, [])) for row in table.rows]
        if node.kind == "DELETE":
            return Result(node.kind, table.columns, [row for row, hit in zip(table.rows, hits, strict=True) if not hit], node.path, sum(map(bool, hits)))
        for name, value in node.sets:
            refuse(name not in names or names.index(name) in changes, f"Column {name.shown} is {'set twice' if name in names else f'not in {node.path[-1].shown}'}")
            changes[names.index(name)] = self.assigned(self.compile(value, scope), table.columns[names.index(name)])
        rows = [tuple(changes[at]((row, None, [])) if at in changes else v for at, v in enumerate(row)) if hit else row for row, hit in zip(table.rows, hits, strict=True)]
        return Result(node.kind, table.columns, rows, node.path, sum(map(bool, hits)))

    def assigned(self, value: E, column: Column) -> Callable:
        """The value as the column's type, by the rules of an INSERT."""
        fn = self.convert(value, column.type, f"a value for the column {column.name.shown}, of type {self.shown(column.type)},").fn
        def run(e: tuple) -> Any:
            if (v := fn(e)) is None and column.required:
                raise SqlError(f"Column {column.name.shown} is required and cannot be NULL")
            return v
        return run

    def insert(self, node: Space, table: Table) -> Result:
        names = [column.name for column in table.columns]
        given = list(node.columns or names)
        if odd := next((name for at, name in enumerate(given) if name not in names or name in given[:at]), None):
            raise SqlError(f"Column {odd.shown} is not in {node.path[-1].shown}, or is named twice; its columns are {shown(names, ', ')}")
        if node.values is None:
            plan = self.query(node.query, None)
            rows, lines = plan.run(None), [[E(lambda e, at=at: e[0][at], type_) for at, (_, type_) in enumerate(plan.columns)]]
        else:
            rows, lines = [()] * len(node.values), [[self.compile(value, Scope([], None)) for value in line] for line in node.values]
        if wrong := next((line for line in lines if len(line) != len(given)), None):
            raise SqlError(f"The row has {len(wrong)} values; {len(given)} are expected, for {shown(given, ', ')}")
        nothing = E(lambda e: None, "NULL")
        fns = [[self.assigned(line[given.index(column.name)] if column.name in given else nothing, column) for column in table.columns] for line in lines]
        fresh = [tuple(fn((row, None, [])) for fn in fns[at if node.values else 0]) for at, row in enumerate(rows)]
        self.tick(len(fresh))
        return Result(node.kind, table.columns, table.rows + fresh, node.path, len(fresh))


def run(source: str, d: Dialect, catalog: Callable[[tuple[Name, ...]], Table], now: datetime, user: str = "", here: tuple = (None, None)) -> Result:
    """The statement's result; a SqlError when it is wrong or not supported. ``now`` is UTC, without a zone; ``here`` the current database or catalog, and schema."""
    with decimal.localcontext(prec=100):
        try:
            return Evaluator(d, catalog, now, {"USER": user, "CATALOG": here[0], "SCHEMA": here[1]}).statement(Parser(source, d).statement())
        except RecursionError:
            raise SqlError("The statement is nested too deeply; use WITH for its parts") from None
        except (decimal.InvalidOperation, OverflowError):
            raise SqlError("A value is out of range") from None


def words(types: dict) -> dict[str, Any]:
    """The names of types, each with what it is, from {"INT": "INT BIGINT"}."""
    return {name: type_ for type_, names in types.items() for name in names.split()}


SHARED = {"CHAR_LENGTH": "LENGTH", "LEN": "LENGTH", "SUBSTRING": "SUBSTR", "CEILING": "CEIL", "POWER": "POW", "SESSION_USER": "CURRENT_USER"}
LOOSE = SHARED | {
    "NVL": "IFNULL", "DATEADD": "DATE_ADD", "TIMESTAMPADD": "DATE_ADD", "DATEDIFF": "DATE_DIFF", "TIMESTAMPDIFF": "DATE_DIFF", "DAYOFMONTH": "DAY", "WEEKOFYEAR": "WEEK", "LISTAGG": "STRING_AGG",
    "STARTSWITH": "STARTS_WITH", "ENDSWITH": "ENDS_WITH", "BOOL_AND": "LOGICAL_AND", "BOOL_OR": "LOGICAL_OR", "CHARINDEX": "POSITION", "COUNT_IF": "COUNTIF", "COUNTIF": "", "SAFE_DIVIDE": "",
}
BIGQUERY = Dialect(
    name="bigquery", quote="`", strings="'\"",
    types=words({"INT": "INT64 INTEGER INT", "FLOAT": "FLOAT64", ("DEC", 38, 9): "NUMERIC", "STR": "STRING", "BOOL": "BOOL BOOLEAN", **{type_: type_ for type_ in DATES}}),
    shown={"INT": "INT64", "FLOAT": "FLOAT64", "DEC": "NUMERIC", "STR": "STRING", "BOOL": "BOOL", "DATE": "DATE", "DATETIME": "DATETIME", "TIMESTAMP": "TIMESTAMP", "NULL": "NULL"},
    nulls_low=True, loose=False, alias_first=("GROUP BY", "ORDER BY", "HAVING", "QUALIFY"), decimals=False, widest=38, divide="SAFE_DIVIDE",
    names=SHARED | dict.fromkeys(("TRUNCATE", "LEN", "CURRENT_USER", "CURRENT_CATALOG", "CURRENT_SCHEMA", "CONTAINS", "DAYNAME", "MONTHNAME", "NVL2",
                                  "DIV0", "DIV0NULL", "ZEROIFNULL", "SPLIT_PART"), "") | {"INSTR": "STRPOS"}
    | {f"{type_}_{verb}": f"DATE_{verb}" for type_ in ("DATETIME", "TIMESTAMP") for verb in ("ADD", "SUB", "DIFF", "TRUNC")} | {"FORMAT_DATETIME": "FORMAT_DATE", "FORMAT_TIMESTAMP": "FORMAT_DATE"},
    casts={}, formats=percent_format,
)
SNOWFLAKE = Dialect(
    name="snowflake", quote='"', strings="'",
    types=words({("DEC", 38, 0): "NUMBER DECIMAL NUMERIC DEC", "INT": "INT INTEGER BIGINT SMALLINT TINYINT", "FLOAT": "FLOAT DOUBLE REAL", "STR": "VARCHAR STRING TEXT CHAR",
                 "BOOL": "BOOLEAN", "DATE": "DATE", "DATETIME": "TIMESTAMP_NTZ TIMESTAMP DATETIME"}),
    shown={"INT": "NUMBER(38,0)", "FLOAT": "FLOAT", "DEC": "NUMBER", "STR": "VARCHAR", "BOOL": "BOOLEAN", "DATE": "DATE", "DATETIME": "TIMESTAMP_NTZ", "TIMESTAMP": "TIMESTAMP_LTZ", "NULL": "NULL"},
    nulls_low=False, loose=True, alias_first=("ORDER BY",), decimals=True, widest=38, divide="DIV0",
    names=LOOSE | {"CURRENT_DATABASE": "CURRENT_CATALOG", "CURRENT_CATALOG": "", "IFF": "IF", "IF": "", "TO_CHAR": "FORMAT_DATE", "TO_VARCHAR": "FORMAT_DATE",
                   "GETDATE": "CURRENT_TIMESTAMP", "BOOLAND_AGG": "LOGICAL_AND", "BOOLOR_AGG": "LOGICAL_OR"},
    casts={way + name: type_ for way in ("TO_", "TRY_TO_") for name, type_ in
           words({"DATE": "DATE", "DATETIME": "TIMESTAMP TIMESTAMP_NTZ", "FLOAT": "DOUBLE", "BOOL": "BOOLEAN", ("DEC", 38, 0): "NUMBER DECIMAL NUMERIC"}).items()},
    formats=lambda pattern: letter_format(SNOWFLAKE_FORMAT, pattern, '"'),
)
DATABRICKS = Dialect(
    name="databricks", quote="`", strings="'\"",
    types=words({"INT": "INT INTEGER BIGINT LONG SMALLINT TINYINT", "FLOAT": "DOUBLE FLOAT REAL", ("DEC", 10, 0): "DECIMAL NUMERIC DEC", "STR": "STRING VARCHAR CHAR",
                 "BOOL": "BOOLEAN", "DATE": "DATE", "TIMESTAMP": "TIMESTAMP", "DATETIME": "TIMESTAMP_NTZ"}),
    shown={"INT": "BIGINT", "FLOAT": "DOUBLE", "DEC": "DECIMAL", "STR": "STRING", "BOOL": "BOOLEAN", "DATE": "DATE", "DATETIME": "TIMESTAMP_NTZ", "TIMESTAMP": "TIMESTAMP", "NULL": "VOID"},
    nulls_low=True, loose=True, alias_first=("ORDER BY",), decimals=True, widest=20, divide="try_divide",
    names=LOOSE | {"CURRENT_DATABASE": "CURRENT_SCHEMA", "DATE_FORMAT": "FORMAT_DATE", "TRY_DIVIDE": "SAFE_DIVIDE", "INSTR": "STRPOS", "IFF": "IF", "NOW": "CURRENT_TIMESTAMP", "MEAN": "AVG",
                   "DIV0": "", "DIV0NULL": ""},
    casts=words({"DATE": "TO_DATE TRY_TO_DATE", "TIMESTAMP": "TO_TIMESTAMP TRY_TO_TIMESTAMP"}), formats=lambda pattern: letter_format(JAVA_FORMAT, pattern, "'"),
)
