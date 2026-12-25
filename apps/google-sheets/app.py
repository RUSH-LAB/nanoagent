"""Google Sheets, through Google's own MCP server.

The tools, their schemas and descriptions (connector.json, its tools/list, as anyone may read it) are those of
https://sheetsmcp.googleapis.com/mcp/v1 on 24 December 2026; Google publishes no source and no licence for them. What they
do follows Google's documentation, under https://developers.google.com/workspace/sheets/api/:

  * reference/rest/v4: the requests, the replies and the resources (TYPES holds their fields); requests run in order, and
    one that is not valid undoes them all;
  * guides/concepts: A1 and R1C1 ranges; guides/values: how a table is found to append to; guides/field-masks; guides/tables;
  * guides/formats: dates as numbers, and how a pattern shows a number;
  * developers.google.com/workspace/guides/mcp-elicitation: a change to a file others can open needs the person's approval,
    which no agent can ask for here, so it is refused unless the data's ``approved`` names the tool.

It has no formulas: a cell holds its finished value, and a formula is refused, in the data and by every tool,
update_formulas too, which stays listed as Google's server lists it. It has no kind of request that needs what a case
cannot have, that no person's task needs, or whose rule is written nowhere: REFUSED. A part it lacks of the others is
refused by its name too: conditions of type CUSTOM_FORMULA and ONE_OF_RANGE, pivot tables, smart chips, developer
metadata, filters and sorts by color, regular expressions in findReplace, HTML, AUTODETECT, locales but en_US.

Undocumented, so no answer should depend on them: update_values and append_values read a text as if typed, our choice,
as get_values gives every value as one; the forms of a typed date or number that are read, but in a cell of plain text,
which keeps what is typed or pasted; how a number without a format looks (ten digits), and one that no date is, as a
date (###); that findReplace looks at what a cell shows, and reads what it makes of a number as if typed; that a value
for a cell a merge hides is refused; that a table under a merge ends below it, for append_values; that a commenter
cannot write; what a requiredRevisionId is, which no answer gives; that a comment moves with its row in a sort; the
words of the errors; ``status``.

The data is Drive's, which this app must share: a spreadsheet is a file there, and its ``content`` a CSV text, or the
object {timeZone, sheets, maybe namedRanges and comments}. A sheet has its ``id``, ``title`` and ``rows``, lists of
cells, and maybe rowCount and columnCount (1000 and 26 unless it holds more), columns [{format, pixelSize,
hiddenByUser}], rowProperties {"0": {...}} counted from 0, and the rest of DATA, in the API's own form. A cell is a
number, true, false, a text, null, or {value or text, format, note, dataValidation, textFormatRuns}, where ``text`` is
never read as a formula or a date. A ``format`` is a number pattern ("$#,##0.00") or a CellFormat; a column's is that of
its cells without one. Where the format is a date's, the value is written 2026-10-05, 2026-10-05T09:30:00 or 09:30:00,
and any other text with a digit as {"text": ...}. A column whose texts look like numbers, such as the id 000412, needs
the format "@": in any other, one written there becomes the number 412, as when typed. A table's columnProperties name
each of its columns as its header does. A comment is {id, cell, maybe quote and resolved, posts [{id, author, text,
time, maybe action and assignee}]}, its authors among the data's people.
"""
import copy
import csv
import functools
import hashlib
import io
import json
import math
import re
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Any
from zoneinfo import available_timezones

from apps import THREADS, App, Requests, ToolError, assign, bad, check_threads, difference, field_paths, problem, same, schemas, shown_thread

SHEET = "application/vnd.google-apps.spreadsheet"
EPOCH = datetime(1899, 12, 30)
# A new sheet's grid.
ROWS, COLUMNS = 1000, 26


def csv_rows(text: str, delimiter: str = ",") -> list[list[str]]:
    try:
        return list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter))
    except csv.Error as error:
        raise bad(f"the text cannot be read as rows of cells: {error}") from None


# ----------------------------------------------------------------------------------------------------
# Numbers, dates and how they are shown (guides/formats), in en_US.

# The pattern a number format of a type has when it names none. Undocumented but for CURRENCY's.
PATTERNS = {
    "NUMBER": "#,##0.00", "PERCENT": "0.00%", "CURRENCY": "$#,##0.00", "DATE": "m/d/yyyy", "TIME": "h:mm:ss am/pm", "DATE_TIME": "m/d/yyyy h:mm:ss",
    "SCIENTIFIC": "0.00E+00", "TEXT": "@",
}
CURRENCIES = "$€£¥₹₩"
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
COLORS = r"\[(?:black|blue|cyan|green|magenta|red|white|yellow|color\s*\d+)\]"
LITERAL = r'"[^"]*"|\\.'
CONDITION = r"\[(<=|>=|<>|<|>|=)\s*(-?\d+(?:\.\d+)?)\]"
# What a number format may be made of (guides/formats), at most four sections of it.
PATTERN = re.compile(rf"(?:{LITERAL}|{COLORS}|{CONDITION}|\[\$[^\]\"]*\]|\[(?:h+|m+|s+)\]|_.|[^\"\\\[\]_])*", re.I | re.S)
DATE_TOKEN = re.compile(rf"({LITERAL}|\[h+\]|\[m+\]|\[s+\]|am/pm|a/p|[ap]m|h+|m+|s+(?:\.0+)?|d+|y+|.)", re.I | re.S)


def tidy(number: float) -> float | int:
    """A number as the data holds it: a whole one as an integer, and no more of it than a spreadsheet keeps."""
    number = float(number)
    return int(number) if number.is_integer() and abs(number) < 1e15 else number


def serial(at: datetime) -> float | int:
    """A time as Sheets counts it: days since 30 December 1899."""
    since = at - EPOCH
    return tidy(since.days + since.seconds / 86400 + since.microseconds / 86400e6)


def moment(number: float) -> datetime:
    """The time a serial number is, to the millisecond."""
    return EPOCH + timedelta(milliseconds=round(number * 86400000))


@functools.cache
def pattern_kind(pattern: str) -> str:
    """The type of number format a pattern is."""
    bare = re.sub(rf"{LITERAL}|{COLORS}|\[\$[^\]]*\]", "", pattern.lower())
    tokens = set(re.sub(r"am/pm|a/p|[ap]m", "h", bare))
    if "0" not in re.sub(r"s+\.0+", "", bare) and "#" not in bare and "?" not in bare and tokens & set("ymdhs"):
        # With hours or seconds beside it, m is minutes.
        day, clock = tokens & set("yd") or "m" in tokens and not tokens & set("hs"), tokens & set("hs") or "[m" in bare
        return "DATE_TIME" if day and clock else "DATE" if day else "TIME"
    if "%" in bare:
        return "PERCENT"
    if "[$" in pattern or any(sign in pattern for sign in CURRENCIES):
        return "CURRENCY"
    return "SCIENTIFIC" if re.search(r"[0#?]e[+-]", bare) else "TEXT" if bare == "@" else "NUMBER"


NO_FORMULAS = "formulas are not supported by this connector: work the value out and write it"


@functools.cache
def is_pattern(pattern: str) -> bool:
    """Whether a number format is one the app can show a number in."""
    return len(pattern) <= 200 and PATTERN.fullmatch(pattern) is not None and len(re.findall(rf"(?:{LITERAL}|_.|[^;])*(?:;|$)", pattern)) <= 5 and pattern.count("%") <= 5


def number_format(pattern: str) -> dict:
    return {"numberFormat": {"type": pattern_kind(pattern), "pattern": pattern}}


def is_date(form: dict | None) -> bool:
    """Whether a cell format shows a number as a date or a time."""
    return form is not None and form.get("numberFormat", {}).get("type") in ("DATE", "TIME", "DATE_TIME")


def general(number: float) -> str:
    """A number with no format. Undocumented: ten significant digits, all of a whole number up to 15 digits."""
    if number == 0:
        return "0"
    if float(number).is_integer() and abs(number) < 1e15:
        return str(int(number))
    text = f"{number:.10g}"
    if "e" in text:
        digits, _, power = text.partition("e")
        return f"{Decimal(text):f}" if -10 < int(power) < 0 else f"{digits}E{int(power):+03d}"
    return text


def rounded(number: float | Decimal, places: int) -> Decimal:
    """``number`` to at most ``places`` decimals, by the 15 digits a spreadsheet keeps of it."""
    exact = Decimal(f"{number:.15g}")
    return exact if -exact.as_tuple().exponent <= places else exact.quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)


def shown(value, form: dict | None) -> str:
    """What a cell of the value and format shows."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    pattern = (form or {}).get("numberFormat", {})
    pattern = pattern.get("pattern") or PATTERNS.get(pattern.get("type"), "")
    if not pattern:
        return value if isinstance(value, str) else general(value)
    return by_pattern(value, pattern)


def by_pattern(value: float | str, pattern: str) -> str:
    sections = [part for part in re.findall(rf"((?:{LITERAL}|\[[^\]]*\]|[^;])*)(?:;|$)", pattern)]
    sections = sections[:-1] if len(sections) > 1 and not sections[-1] and not pattern.endswith(";") else sections
    texts = sections.pop() if len(sections) == 4 or "@" in re.sub(LITERAL, "", sections[-1]) else None
    if isinstance(value, str):
        return value if texts is None else literal(re.sub(COLORS, "", texts, flags=re.I), value)
    if not sections:
        return general(value)
    value = float(value)
    conditions = [re.search(CONDITION, section) for section in sections]
    sign = value
    if any(conditions):
        tests = {"<": value.__lt__, ">": value.__gt__, "<=": value.__le__, ">=": value.__ge__, "=": value.__eq__, "<>": value.__ne__}
        at = next((at for at, found in enumerate(conditions) if found and tests[found[1]](float(found[2]))), len(sections) - 1 if not conditions[-1] else None)
        if at is None:
            return "###"
        section = re.sub(r"\[(<=|>=|<>|<|>|=)[^\]]*\]", "", sections[at])
        value = abs(value) if conditions[at] else value
    elif len(sections) == 1:
        section = sections[0]
    else:
        section = sections[2] if value == 0 and len(sections) > 2 else sections[1] if value < 0 else sections[0]
        value = abs(value)
    section = re.sub(r"\[\$([^\]-]*)[^\]]*\]", lambda found: '"' + found[1] + '"', re.sub(COLORS, "", section, flags=re.I))
    if pattern_kind(section) in ("DATE", "TIME", "DATE_TIME"):
        return by_clock(sign, section)
    return by_digits(value, section)


def literal(section: str, text: str) -> str:
    """A section with no digits: its quoted and plain characters, ``@`` the text."""
    out = []
    for token in re.findall(rf"{LITERAL}|_.|\*|.", section):
        out.append(token[1:-1] if token[0] == '"' else token[1] if token[0] == "\\" else " " if token[0] == "_" else "" if token == "*" else text if token == "@" else token)
    return "".join(out)


def by_clock(number: float, section: str) -> str:
    tokens = DATE_TOKEN.findall(section)
    places = max((len(token.partition(".")[2]) for token in tokens if token[0] in "sS"), default=0)
    if abs(number) < 1e7:  # Seconds are rounded to what is shown.
        number = float(rounded(number * 86400, places)) / 86400
    if not -693593 <= number < 2958466:  # Undocumented: a number no date is.
        return "###"
    at = moment(number)
    half, last, out = any(re.fullmatch(r"am/pm|a/p|[ap]m", token, re.I) for token in tokens), "", []
    for index, token in enumerate(tokens):
        low = token.lower()
        if token[0] in '"\\':
            out.append(token[1:-1] if token[0] == '"' else token[1])
            continue
        if low[0] == "[" and len(low) > 1:
            unit = {"h": 24, "m": 1440, "s": 86400}[low[1]]
            out.append(f"{math.floor(round(number * unit, 6)):0{len(low) - 2}d}")
        elif low in ("am/pm", "a/p", "am", "pm"):
            mark = "PM" if at.hour > 11 else "AM"
            out.append(mark if low != "a/p" else mark[0] if token[0] == "A" else mark[0].lower())
        elif low[0] == "h":
            hour = (at.hour % 12 or 12) if half else at.hour
            out.append(f"{hour:02d}" if len(low) > 1 else str(hour))
        elif low[0] == "s":
            whole, _, part = low.partition(".")
            out.append((f"{at.second:02d}" if len(whole) > 1 else str(at.second)) + (f".{at.microsecond // 1000:03d}"[:len(part) + 1] if part else ""))
        elif low[0] == "m":
            following = next((other.lower() for other in tokens[index + 1:] if re.match(r"\[?[hmsdy]", other, re.I)), "")
            if len(low) < 3 and (last[:1] == "h" or last[:2] == "[h" or following[:1] == "s"):
                out.append(f"{at.minute:02d}" if len(low) > 1 else str(at.minute))
            else:
                name = MONTHS[at.month - 1]
                out.append({1: str(at.month), 2: f"{at.month:02d}", 3: name[:3], 5: name[0]}.get(len(low), name))
        elif low[0] == "d":
            name = WEEKDAYS[at.weekday()]
            out.append({1: str(at.day), 2: f"{at.day:02d}", 3: name[:3]}.get(len(low), name))
        elif low[0] == "y":
            out.append(f"{at.year % 100:02d}" if len(low) < 3 else f"{at.year:04d}")
        else:
            out.append(token)
            continue
        last = low
    return "".join(out)


def by_digits(number: float, section: str) -> str:
    """A number in a section of 0, # and ?."""
    tokens = re.findall(rf"{LITERAL}|_.|\*|[eE][+-]|.", section)
    places = [at for at, token in enumerate(tokens) if token in ("0", "#", "?")]
    if not places:
        return literal(section, general(number)) if "@" in tokens else ("-" if number < 0 else "") + literal(section, "")
    if "%" in tokens:
        number = Decimal(f"{number:.15g}").scaleb(2 * tokens.count("%"))
    # The characters of the number itself, from its first digit to its last; commas after it scale it.
    first, end = places[0], places[-1] + 1
    while tokens[end:end + 1] == [","]:
        end += 1
    if tokens[end:end + 1] == ["/"] and re.match("[1-9]", "".join(tokens[end + 1:end + 2])):  # A denominator that is a number of its own.
        end += 1
        while tokens[end:end + 1] and tokens[end].isdigit():
            end += 1
    if tokens[first - 1:first] == ["."]:
        first -= 1
    head, body, tail = tokens[:first], tokens[first:end], tokens[end:]
    while body[-1] == ",":
        body.pop()
        number /= 1000
    if tail[:1] == ["."] and "." not in body:
        body.append(tail.pop(0))
    if "/" in body and re.fullmatch(r"[0#?]+|[1-9]\d*", "".join(body[body.index("/") + 1:])):
        digits = fraction(abs(number), body)
    elif power := next((token for token in body if token[0] in "eE"), None):
        at = body.index(power)
        lead = sum(token in ("0", "#", "?") for token in (body[:body.index(".")] if "." in body[:at] else body[:at]))
        exact = Decimal(f"{abs(number):.15g}")
        exponent = exact.adjusted() if number else 0
        exponent -= exponent % lead if lead > 1 else 0
        digits = decimals(exact.scaleb(-exponent), body[:at])
        if len(digits.partition(".")[0].strip()) > max(lead, 1):
            exponent += max(lead, 1)
            digits = decimals(exact.scaleb(-exponent), body[:at])
        size = decimals(abs(exponent), body[at + 1:]) or "0"
        digits += power[0] + ("-" if exponent < 0 else "+" if power[1] == "+" else "") + size
    else:
        digits = decimals(abs(number), body)
    minus = "-" if number < 0 and re.search(r"[1-9]", digits) else ""
    return minus + literal("".join(head), "") + digits + literal("".join(tail), "")


def decimals(number: float | Decimal, body: list[str]) -> str:
    """A positive number in the digits of ``body``, with its literals in their places."""
    point = body.index(".") if "." in body else len(body)
    whole, part = body[:point], body[point + 1:]
    places = sum(token in ("0", "#", "?") for token in part)
    text = f"{rounded(number, places):f}"
    digits, _, rest = text.partition(".")
    grouped, digits = "," in whole, "" if int(digits) == 0 else digits
    # The whole part, from its last digit; what the pattern has no place for goes before its first.
    out, slots = [], [token for token in whole if token != ","]
    filled = 0

    def put(digit: str) -> None:
        nonlocal filled
        out.append("," if grouped and filled and filled % 3 == 0 and digit != " " else "")
        out.append(digit)
        filled += 1

    first = next((at for at, token in enumerate(slots) if token in ("0", "#", "?")), 0)
    for at in range(len(slots) - 1, -1, -1):
        token = slots[at]
        if token not in ("0", "#", "?"):
            out.append(literal(token, ""))
            continue
        digit, digits = digits[-1:], digits[:-1]
        if digit or token != "#":
            put(digit or ("0" if token == "0" else " "))
        if at == first:
            while digits:
                put(digits[-1])
                digits = digits[:-1]
    out.reverse()
    after, rest = [], list(rest)
    keep = len("".join(rest).rstrip("0"))
    used = 0
    for token in part:
        if token not in ("0", "#", "?"):
            after.append(literal(token, ""))
            continue
        digit = rest[used] if used < len(rest) else "0"
        after.append(digit if used < keep or token == "0" else " " if token == "?" else "")
        used += 1
    return "".join(out) + ("." if "." in body else "") + "".join(after)


def fraction(number: float, body: list[str]) -> str:
    slash = body.index("/")
    start = slash
    while start and body[start - 1] in ("0", "#", "?"):
        start -= 1
    below = "".join(body[slash + 1:])
    whole = math.floor(number) if start else 0
    rest = Fraction(f"{number:.15g}") - whole
    if re.fullmatch(r"[1-9]\d*", below):
        under = int(below)
        over = math.floor(rest * under + Fraction(1, 2))
    else:
        over, under = rest.limit_denominator(10 ** len(below) - 1).as_integer_ratio()
    if over == under and start:
        whole, over = whole + 1, 0
    lead = decimals(Decimal(whole), body[:start]).rstrip() if start else ""
    return lead or "0" if not over else f"{lead} {over}/{under}".strip()


DAY_FORMS = (
    (r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", "ymd", "yyyy-mm-dd"), (r"(\d{1,2})[-/](\d{1,2})[-/](\d{4}|\d{2})", "mdy", "m/d/yyyy"),
    (r"([a-z]{3,9})\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})", "mdy", "mmm d, yyyy"), (r"(\d{1,2})[- ]([a-z]{3,9})\.?[- ](\d{4})", "dmy", "d mmm yyyy"),
)
CLOCK = re.compile(r"(\d{1,3}):(\d{2})(?::(\d{2})(\.\d+)?)?\s*([ap]m)?", re.I)


def typed(text: str) -> tuple[object, dict | None]:
    """What a text typed into a cell becomes, and the format that gives it: a number, a date, TRUE, or the text itself.
    Undocumented: exactly which forms Sheets reads; a day and month alone, or a two-digit year's century, are guesses
    it leaves a text (the first) or takes as 1930 to 2029 (the second)."""
    bare = text.strip()
    if bare.upper() in ("TRUE", "FALSE"):
        return bare.upper() == "TRUE", None
    if found := re.fullmatch(r"([-+]?)(\()?([-+]?)([$€£¥₹₩]?)\s?(\d{1,3}(?:,\d{3})+|\d+)?(\.\d*)?(e[-+]?\d+)?\s?(%)?(\))?", bare, re.I):
        sign, opened, inner, money, whole, part, power, percent, closed = found.groups()
        if (whole or part and len(part) > 1) and bool(opened) == bool(closed) and not (sign and (inner or opened)):
            number = float((whole or "0").replace(",", "") + (part or "") + (power or ""))
            if math.isinf(number):
                return text, None
            number = -number if opened or "-" in (sign, inner) else number
            places = "." + "0" * (len(part) - 1) if part and len(part) > 1 else ""
            pattern = f"{money}#,##0{places}" if money else f"{'#,##0' if whole and ',' in whole else '0'}{places}%" if percent else "0.00E+00" if power else f"#,##0{places}" if whole and "," in whole else ""
            return tidy(float(Decimal(str(number)) / 100) if percent else number), number_format(pattern) if pattern else None
    day, _, clock = bare.partition(" ") if re.match(r"\d+[-/]\d+[-/]\d+ ", bare) else re.fullmatch(r"(.*?\d{4})( )(\d+:.*)", bare).groups() if re.fullmatch(r"(.*?\d{4})( )(\d+:.*)", bare) else (bare, "", "")
    if "T" in bare and (iso := re.fullmatch(r"(\d{4}-\d\d-\d\d)T(\d\d:\d\d(?::\d\d)?)", bare)):
        day, clock = iso.groups()
    if not clock and (only := CLOCK.fullmatch(bare)):
        time = seconds(only)
        return (text, None) if time is None else (tidy(time / 86400), number_format(("h:mm" + (":ss" if only[3] else "")) + (" am/pm" if only[5] else "")))
    for form, order, pattern in DAY_FORMS:
        if found := re.fullmatch(form, day, re.I):
            parts = dict(zip(order, found.groups()))
            month = parts["m"] if parts["m"].isdigit() else next((at for at, name in enumerate(MONTHS, 1) if parts["m"].lower() in (name.lower(), name[:3].lower(), name[:4].lower() if at == 9 else "")), 0)
            year = int(parts["y"]) + (0 if len(parts["y"]) == 4 else 2000 if int(parts["y"]) < 30 else 1900)
            time = seconds(CLOCK.fullmatch(clock)) if clock and CLOCK.fullmatch(clock) else None if clock else 0
            try:
                number = serial(datetime(year, int(month), int(parts["d"])))
            except ValueError:
                return text, None
            return (text, None) if time is None else (tidy(number + time / 86400), number_format(f"{pattern} h:mm:ss" if clock else pattern))
    return text, None


def seconds(clock: re.Match) -> float | None:
    """The seconds of a time of day or, from 24 hours on, of a duration; None for one no clock shows."""
    hour, minute, second = int(clock[1]), int(clock[2]), int(clock[3] or 0) + float(clock[4] or 0)
    if minute > 59 or second >= 60 or clock[5] and not 1 <= hour <= 12:
        return None
    return ((hour % 12 + (12 if clock[5].lower() == "pm" else 0)) if clock[5] else hour) * 3600 + minute * 60 + second


ISO = re.compile(r"(\d{4}-\d\d-\d\d)(?:T(\d\d:\d\d:\d\d))?|(\d\d:\d\d:\d\d)")


def from_iso(text: str) -> float | int | None:
    """The number of a date, a date-time or a time as the data file writes it in a cell shown as one."""
    if not (found := ISO.fullmatch(text)):
        return None
    try:
        at = datetime.fromisoformat(text) if found[1] else datetime.combine(EPOCH, datetime.strptime(text, "%H:%M:%S").time())
    except ValueError:
        return None
    return serial(at)


def to_iso(number: float) -> str | float:
    """The other way round; the number itself when no such text is it."""
    if not 0 <= number < 2958466:
        return number
    at = moment(number)
    text = at.strftime("%H:%M:%S") if number < 1 and number else f"{at:%Y-%m-%d}" if at == at.replace(hour=0, minute=0, second=0, microsecond=0) else f"{at:%Y-%m-%dT%H:%M:%S}"
    text = text if at.year > 999 else text.zfill(10)
    return text if from_iso(text) == number else number


# ----------------------------------------------------------------------------------------------------
# Ranges (guides/concepts), and the order of values.

CELL, CROSS = r"\$?[A-Za-z]{1,3}\$?[1-9]\d{0,7}", r"(?:\$?[A-Za-z]{1,3}:\$?[A-Za-z]{1,3}(?:\$?[1-9]\d{0,7})?|\$?[1-9]\d{0,7}:\$?[1-9]\d{0,7})"
PART = re.compile(r"\$?([A-Za-z]{1,3})?\$?([1-9]\d*)?")


def column_name(column: int) -> str:
    name = ""
    column += 1
    while column:
        column, rest = divmod(column - 1, 26)
        name = chr(65 + rest) + name
    return name


def column_index(name: str) -> int:
    return functools.reduce(lambda total, letter: total * 26 + ord(letter) - 64, name.upper(), 0) - 1


def bounds(body: str) -> tuple:
    """(first row, first column, end row, end column) of a range such as A1:B2, the ends one past the last, None for open ones."""
    parts = [(column_index(column) if column else None, int(row) - 1 if row else None) for column, row in (PART.fullmatch(part).groups() for part in body.split(":"))]
    (column, row), (last_column, last_row) = parts[0], parts[-1]
    if column is None or last_column is None:
        column = last_column = None
    if len(parts) == 2 and last_row is None:  # A5:A
        rows = (row or 0, None)
    elif row is None:  # A:A, or A:A5 read as A1:A5
        rows = (0, last_row + 1)
    else:
        rows = (min(row, last_row), max(row, last_row) + 1)
    return rows[0], 0 if column is None else min(column, last_column), rows[1], None if column is None else max(column, last_column) + 1


def title_of(prefix: str | None) -> str | None:
    if not prefix:
        return None
    name = prefix[:-1]
    return name[1:-1].replace("''", "'") if len(name) > 1 and name[0] == name[-1] == "'" else name


def quoted(title: str) -> str:
    """A sheet's name as a range writes it."""
    return title if re.fullmatch(r"[^\W\d]\w*", title) and not re.fullmatch(rf"{CELL}|(?i:R\d*C\d*|TRUE|FALSE)", title) else "'" + title.replace("'", "''") + "'"


def is_number(value) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def ordered(value) -> tuple:
    """What a value sorts by: numbers, then texts whatever their case, then FALSE and TRUE."""
    if isinstance(value, bool):
        return 2, value
    return (1, value.lower()) if isinstance(value, str) else (0, value)


def arranged(rows: list, keys: list[tuple[list, bool]]) -> list[int]:
    """The order of the rows by (each row's value, whether upwards), the first key first. Empty cells come last."""
    order = list(range(len(rows)))
    for values, up in reversed(keys):
        full = [at for at in order if values[at] is not None]
        full.sort(key=lambda at: ordered(values[at]), reverse=not up)
        order = full + [at for at in order if values[at] is None]
    return order


TYPES = """
AddCommentReplyRequest: post Post, commentId string
AddConditionalFormatRuleRequest: rule ConditionalFormatRule, index int32
AddNamedRangeRequest: namedRange NamedRange
AddProtectedRangeRequest: protectedRange ProtectedRange
AddSheetRequest: properties SheetProperties
AddTableRequest: table Table
AppendCellsRequest: rows [RowData], fields string, sheetId int32, tableId string
AppendDimensionRequest: sheetId int32, dimension DIMENSION_UNSPECIFIED|ROWS|COLUMNS, length int32
ClearBasicFilterRequest: sheetId int32
CopyPasteRequest: destination GridRange, pasteType PASTE_NORMAL|PASTE_VALUES|PASTE_FORMAT|PASTE_NO_BORDERS|PASTE_FORMULA|PASTE_DATA_VALIDATION|PASTE_CONDITIONAL_FORMATTING, pasteOrientation NORMAL|TRANSPOSE, source GridRange
CutPasteRequest: destination GridCoordinate, pasteType PASTE_NORMAL|PASTE_VALUES|PASTE_FORMAT|PASTE_NO_BORDERS|PASTE_FORMULA|PASTE_DATA_VALIDATION|PASTE_CONDITIONAL_FORMATTING, source GridRange
DeleteCommentRequest: commentId string
DeleteCommentReplyRequest: postId string, commentId string
DeleteConditionalFormatRuleRequest: index int32, sheetId int32
DeleteDimensionRequest: range DimensionRange
DeleteDuplicatesRequest: comparisonColumns [DimensionRange], range GridRange
DeleteNamedRangeRequest: namedRangeId string
DeleteProtectedRangeRequest: protectedRangeId int32
DeleteRangeRequest: shiftDimension DIMENSION_UNSPECIFIED|ROWS|COLUMNS, range GridRange
DeleteSheetRequest: sheetId int32
DeleteTableRequest: tableId string
DuplicateSheetRequest: newSheetName string, insertSheetIndex int32, newSheetId int32, sourceSheetId int32
FindReplaceRequest: matchEntireCell boolean, allSheets boolean, searchByRegex boolean, includeFormulas boolean, matchCase boolean, range GridRange, sheetId int32, find string, replacement string
InsertCommentRequest: coordinate GridCoordinate, assigneeEmailAddress string, content string
InsertDimensionRequest: inheritFromBefore boolean, range DimensionRange
InsertRangeRequest: shiftDimension DIMENSION_UNSPECIFIED|ROWS|COLUMNS, range GridRange
MergeCellsRequest: mergeType MERGE_ALL|MERGE_COLUMNS|MERGE_ROWS, range GridRange
MoveDimensionRequest: source DimensionRange, destinationIndex int32
PasteDataRequest: delimiter string, data string, html boolean, type PASTE_NORMAL|PASTE_VALUES|PASTE_FORMAT|PASTE_NO_BORDERS|PASTE_FORMULA|PASTE_DATA_VALIDATION|PASTE_CONDITIONAL_FORMATTING, coordinate GridCoordinate
RepeatCellRequest: fields string, cell CellData, range GridRange
SetBasicFilterRequest: filter BasicFilter
SetDataValidationRequest: rule DataValidationRule, filteredRowsIncluded boolean, range GridRange
SortRangeRequest: sortSpecs [SortSpec], range GridRange
TextToColumnsRequest: source GridRange, delimiterType DELIMITER_TYPE_UNSPECIFIED|COMMA|SEMICOLON|PERIOD|SPACE|CUSTOM|AUTODETECT, delimiter string
TrimWhitespaceRequest: range GridRange
UnmergeCellsRequest: range GridRange
UpdateCellsRequest: range GridRange, start GridCoordinate, rows [RowData], fields string
UpdateCommentPostRequest: content string, postId string, commentId string
UpdateConditionalFormatRuleRequest: rule ConditionalFormatRule, index int32, newIndex int32, sheetId int32
UpdateDimensionPropertiesRequest: fields string, dataSourceSheetRange object, properties DimensionProperties, range DimensionRange
UpdateNamedRangeRequest: fields string, namedRange NamedRange
UpdateProtectedRangeRequest: protectedRange ProtectedRange, fields string
UpdateSheetPropertiesRequest: fields string, properties SheetProperties
UpdateSpreadsheetPropertiesRequest: properties SpreadsheetProperties, fields string
UpdateTableRequest: table Table, fields string
Post: commentAction COMMENT_ACTION_TYPE_UNSPECIFIED|NO_COMMENT_ACTION_CHANGE|RESOLVE|REOPEN, assigneeEmail string, author PostAuthor, fromImportedSpreadsheet boolean, deleted boolean, postId string, contentHtml string, createTime string, content string, updateTime string, fromCopiedSpreadsheet boolean
ConditionalFormatRule: ranges [GridRange], gradientRule GradientRule, booleanRule BooleanRule
DimensionRange: startIndex int32, sheetId int32, dimension DIMENSION_UNSPECIFIED|ROWS|COLUMNS, endIndex int32
NamedRange: range GridRange, name string, namedRangeId string
ProtectedRange: description string, unprotectedRanges [GridRange], editors Editors, range GridRange, requestingUserCanEdit boolean, namedRangeId string, protectedRangeId int32, warningOnly boolean, tableId string
SheetProperties: dataSourceSheetProperties object, title string, tabColor Color, sheetType SHEET_TYPE_UNSPECIFIED|GRID|OBJECT|DATA_SOURCE, index int32, gridProperties GridProperties, tabColorStyle ColorStyle, sheetId int32, hidden boolean, rightToLeft boolean
Table: range GridRange, name string, rowsProperties TableRowsProperties, columnProperties [TableColumnProperties], tableId string
RowData: values [CellData]
GridRange: startColumnIndex int32, endRowIndex int32, sheetId int32, endColumnIndex int32, startRowIndex int32
GridCoordinate: sheetId int32, columnIndex int32, rowIndex int32
CellData: userEnteredValue ExtendedValue, hyperlink string, textFormatRuns [TextFormatRun], userEnteredFormat CellFormat, note string, dataSourceTable object, pivotTable object, dataSourceFormula object, formattedValue string, effectiveFormat CellFormat, effectiveValue ExtendedValue, chipRuns [object], dataValidation DataValidationRule
BasicFilter: criteria {FilterCriteria}, sortSpecs [SortSpec], filterSpecs [FilterSpec], range GridRange, tableId string
DataValidationRule: customUiMode CUSTOM_UI_MODE_UNSPECIFIED|ARROW|CHIP, showCustomUi boolean, inputMessage string, condition BooleanCondition, strict boolean
SortSpec: dimensionIndex int32, foregroundColor Color, backgroundColor Color, dataSourceColumnReference object, sortOrder SORT_ORDER_UNSPECIFIED|ASCENDING|DESCENDING, foregroundColorStyle ColorStyle, backgroundColorStyle ColorStyle
Border: colorStyle ColorStyle, style STYLE_UNSPECIFIED|DOTTED|DASHED|SOLID|SOLID_MEDIUM|SOLID_THICK|NONE|DOUBLE, color Color, width int32
DimensionProperties: developerMetadata [object], dataSourceColumnReference object, hiddenByFilter boolean, hiddenByUser boolean, pixelSize int32
SpreadsheetProperties: title string, locale string, defaultFormat CellFormat, importFunctionsExternalUrlAccessAllowed boolean, autoRecalc RECALCULATION_INTERVAL_UNSPECIFIED|ON_CHANGE|MINUTE|HOUR, iterativeCalculationSettings object, timeZone string, spreadsheetTheme object
PostAuthor: user string, displayName string, me boolean, anonymous boolean
GradientRule: minpoint InterpolationPoint, midpoint InterpolationPoint, maxpoint InterpolationPoint
BooleanRule: format CellFormat, condition BooleanCondition
FilterCriteria: visibleForegroundColorStyle ColorStyle, condition BooleanCondition, hiddenValues [string], visibleForegroundColor Color, visibleBackgroundColorStyle ColorStyle, visibleBackgroundColor Color
FilterSpec: filterCriteria FilterCriteria, dataSourceColumnReference object, columnIndex int32
Editors: groups [string], users [string], domainUsersCanEdit boolean
Color: blue number, green number, alpha number, red number
GridProperties: frozenColumnCount int32, frozenRowCount int32, columnCount int32, hideGridlines boolean, rowCount int32
ColorStyle: rgbColor Color, themeColor THEME_COLOR_TYPE_UNSPECIFIED|TEXT|BACKGROUND|ACCENT1|ACCENT2|ACCENT3|ACCENT4|ACCENT5|ACCENT6|LINK
TableRowsProperties: headerColorStyle ColorStyle, footerColorStyle ColorStyle, secondBandColorStyle ColorStyle, firstBandColorStyle ColorStyle
TableColumnProperties: columnIndex int32, columnName string, columnType COLUMN_TYPE_UNSPECIFIED|DOUBLE|CURRENCY|PERCENT|DATE|TIME|DATE_TIME|TEXT|BOOLEAN|DROPDOWN|FILES_CHIP|PEOPLE_CHIP|FINANCE_CHIP|PLACE_CHIP|RATINGS_CHIP, dataValidationRule TableColumnDataValidationRule
ExtendedValue: numberValue number, stringValue string, formulaValue string, boolValue boolean, errorValue ErrorValue
TextFormatRun: format TextFormat, startIndex int32
CellFormat: backgroundColorStyle ColorStyle, numberFormat NumberFormat, verticalAlignment VERTICAL_ALIGN_UNSPECIFIED|TOP|MIDDLE|BOTTOM, horizontalAlignment HORIZONTAL_ALIGN_UNSPECIFIED|LEFT|CENTER|RIGHT, hyperlinkDisplayType HYPERLINK_DISPLAY_TYPE_UNSPECIFIED|LINKED|PLAIN_TEXT, textRotation TextRotation, textFormat TextFormat, backgroundColor Color, wrapStrategy WRAP_STRATEGY_UNSPECIFIED|OVERFLOW_CELL|LEGACY_WRAP|CLIP|WRAP, textDirection TEXT_DIRECTION_UNSPECIFIED|LEFT_TO_RIGHT|RIGHT_TO_LEFT, padding Padding, borders Borders
BooleanCondition: allowMultipleSelections boolean, type CONDITION_TYPE_UNSPECIFIED|NUMBER_GREATER|NUMBER_GREATER_THAN_EQ|NUMBER_LESS|NUMBER_LESS_THAN_EQ|NUMBER_EQ|NUMBER_NOT_EQ|NUMBER_BETWEEN|NUMBER_NOT_BETWEEN|TEXT_CONTAINS|TEXT_NOT_CONTAINS|TEXT_STARTS_WITH|TEXT_ENDS_WITH|TEXT_EQ|TEXT_IS_EMAIL|TEXT_IS_URL|DATE_EQ|DATE_BEFORE|DATE_AFTER|DATE_ON_OR_BEFORE|DATE_ON_OR_AFTER|DATE_BETWEEN|DATE_NOT_BETWEEN|DATE_IS_VALID|ONE_OF_RANGE|ONE_OF_LIST|BLANK|NOT_BLANK|CUSTOM_FORMULA|BOOLEAN|TEXT_NOT_EQ|DATE_NOT_EQ|FILTER_EXPRESSION, values [ConditionValue]
TextFormat: strikethrough boolean, foregroundColorStyle ColorStyle, italic boolean, fontFamily string, foregroundColor Color, fontSize int32, link Link, bold boolean, underline boolean
InterpolationPoint: color Color, colorStyle ColorStyle, type INTERPOLATION_POINT_TYPE_UNSPECIFIED|MIN|MAX|NUMBER|PERCENT|PERCENTILE, value string
TableColumnDataValidationRule: condition BooleanCondition
ErrorValue: message string, type ERROR_TYPE_UNSPECIFIED|ERROR|NULL_VALUE|DIVIDE_BY_ZERO|VALUE|REF|NAME|NUM|N_A|LOADING
NumberFormat: pattern string, type NUMBER_FORMAT_TYPE_UNSPECIFIED|TEXT|NUMBER|PERCENT|CURRENCY|DATE|TIME|DATE_TIME|SCIENTIFIC
TextRotation: vertical boolean, angle int32
Padding: left int32, bottom int32, top int32, right int32
Borders: bottom Border, right Border, top Border, left Border
ConditionValue: relativeDate RELATIVE_DATE_UNSPECIFIED|PAST_YEAR|PAST_MONTH|PAST_WEEK|YESTERDAY|TODAY|TOMORROW, userEnteredValue string, dropdownStyle DropdownStyle
Link: uri string
DropdownStyle: foregroundColorStyle ColorStyle, backgroundColorStyle ColorStyle
"""


# ----------------------------------------------------------------------------------------------------
# A spreadsheet.

HUGE = 10**9
ZONES = available_timezones()
# A sheet's lists of things with an id: {list: (the field a request and its reply hold one in, the field of its id)}.
ITEMS = {
    "tables": ("table", "tableId"), "protectedRanges": ("protectedRange", "protectedRangeId"),
}
LISTS = ("merges", "conditionalFormats", *ITEMS)
GRID = ("frozenRowCount", "frozenColumnCount", "hideGridlines")
SETTINGS = ("hidden", "rightToLeft", "tabColorStyle", *GRID)
# The fields that hold a range or a place.
PLACES = {"range", "source", "destination", "start", "coordinate"}
# What of a cell is written; the rest Sheets works out.
WRITTEN = ("userEnteredValue", "userEnteredFormat", "note", "dataValidation", "textFormatRuns")
DATA = f"""
Content: timeZone string, sheets [SheetData], namedRanges [NamedRange], comments [Comment]
SheetData: id int32, title string, rowCount int32, columnCount int32, hidden boolean, rightToLeft boolean, tabColorStyle ColorStyle, frozenRowCount int32, frozenColumnCount int32, hideGridlines boolean, columns [Line], rowProperties {{Line}}, rows [any], merges [GridRange], conditionalFormats [ConditionalFormatRule], tables [Table], protectedRanges [ProtectedRange], basicFilter BasicFilter
Line: format any, pixelSize int32, hiddenByUser boolean
Cell: value any, text string, format any, note string, dataValidation DataValidationRule, textFormatRuns [TextFormatRun]
Comment: id string, cell GridCoordinate, quote string, resolved boolean, posts [CommentPost]
CommentPost: id string, author string, text string, time string, action RESOLVE|REOPEN, assignee string
Spreadsheet: spreadsheetId string, properties SpreadsheetProperties, sheets [Sheet], namedRanges [NamedRange], spreadsheetUrl string, comments [CommentThread], developerMetadata [object], dataSources [object], dataSourceSchedules [object], commentsViewMode string
Sheet: properties SheetProperties, data [GridData], merges [GridRange], conditionalFormats [ConditionalFormatRule], filterViews [object], protectedRanges [ProtectedRange], basicFilter BasicFilter, charts [object], bandedRanges [object], rowGroups [object], columnGroups [object], slicers [object], tables [Table], developerMetadata [object], embeddedImages [object], drawings [object], commentAnchors [object]
GridData: startRow int32, startColumn int32, rowData [RowData], rowMetadata [DimensionProperties], columnMetadata [DimensionProperties]
CommentThread: commentId string, headPost Post, replies [Post], status string, anchorId string, plainTextQuote string
{TYPES}"""
DEFS = schemas(DATA)


def valid(name: str, value, where: str) -> None:
    """A ToolError when ``value`` is not of the type ``name``."""
    if found := problem({"$ref": f"#/$defs/{name}"}, value, where, DEFS):
        raise bad(found)


def explicit(value):
    """The same, with the sheetId 0 that a range or a place leaves out, and each color in the newer of its two fields."""
    if isinstance(value, list):
        return [explicit(item) for item in value]
    if not isinstance(value, dict):
        return value
    if value.keys() & {"startRowIndex", "endRowIndex", "startColumnIndex", "endColumnIndex", "rowIndex", "dimension"}:
        value = {"sheetId": 0} | value
    out = {}
    for key, item in value.items():
        item = {"sheetId": 0} | item if key in PLACES and isinstance(item, dict) else item
        if not is_color(key):
            out[key] = explicit(item)
        elif key + "Style" not in value:
            out[key + "Style"] = {"rgbColor": item}
    return out


def is_color(field: str) -> bool:
    return field.endswith(("color", "Color")) and field not in ("rgbColor", "themeColor")


def both_colors(value):
    """As the API answers: a color in both its fields, where it has both."""
    if isinstance(value, list):
        return [both_colors(item) for item in value]
    if not isinstance(value, dict):
        return value
    old = {key.removesuffix("Style"): item["rgbColor"] for key, item in value.items() if key.endswith("olorStyle") and "rgbColor" in item}
    return old | {key: item if key in ("rowsProperties", "dropdownStyle") else both_colors(item) for key, item in value.items()}


def written_format(form: dict) -> str | dict:
    """A cell format as the data file holds it: its number pattern alone when that is all it is."""
    pattern = form.get("numberFormat", {}).get("pattern")
    return pattern if pattern and form == number_format(pattern) else form


def read_format(given, where: str) -> dict:
    if isinstance(given, str):
        given = number_format(given)
    valid("CellFormat", given, where)
    if not is_pattern(given.get("numberFormat", {}).get("pattern", "")):
        raise bad(f"{where}: {NO_PATTERN}")
    return given


NO_PATTERN = "this number pattern is not supported by this connector: use one of https://developers.google.com/workspace/sheets/api/guides/formats, with at most 200 characters and 5 of %, and every quote and bracket closed"


def a1(row: int, column: int) -> str:
    return f"{column_name(column)}{row + 1}"


class Sheet:
    """A tab. ``cells`` {(row, column): a CellData's WRITTEN fields}, only those with any; ``lines``, the rows' and the
    columns' own properties {index: a Line}, a column's format being that of its cells without one."""

    def __init__(self, id: int, title: str, rows: int = ROWS, columns: int = COLUMNS) -> None:
        self.id, self.title, self.rows, self.columns = id, title, rows, columns
        self.cells: dict[tuple[int, int], dict] = {}
        self.lines: dict[str, dict[int, dict]] = {"ROWS": {}, "COLUMNS": {}}
        self.settings: dict = {}
        self.items: dict[str, list] = {name: [] for name in LISTS}
        self.filter: dict | None = None

    def box(self, top: int, left: int, bottom: int | None, right: int | None) -> tuple[int, int, int, int] | None:
        """The part of a box that is in the grid; None when none is."""
        bottom, right = min(self.rows, HUGE if bottom is None else bottom), min(self.columns, HUGE if right is None else right)
        return (top, left, bottom, right) if top < bottom and left < right else None

    def form(self, row: int, column: int) -> dict | None:
        """The format the person gave a cell or its column."""
        own = self.cells.get((row, column), {}).get("userEnteredFormat")
        return self.lines["COLUMNS"].get(column, {}).get("format") if own is None else own

    def value(self, row: int, column: int):
        """A cell's value, None when it is empty."""
        return next(iter(self.cells.get((row, column), {}).get("userEnteredValue", {}).values()), None)

    def shown(self, row: int, column: int) -> str:
        """What a cell shows."""
        return shown(self.value(row, column), self.form(row, column))

    def settle(self, place: tuple[int, int]) -> None:
        """Leaves out of a cell what says nothing."""
        cell = self.cells.get(place, {})
        default = self.lines["COLUMNS"].get(place[1], {}).get("format")
        if "userEnteredFormat" in cell and cell["userEnteredFormat"] == (default or {}):
            del cell["userEnteredFormat"]
        for key in ("note", "textFormatRuns", "userEnteredValue"):
            if key in cell and not cell[key]:
                del cell[key]
        if not cell:
            self.cells.pop(place, None)

    def enter(self, place: tuple[int, int], value: dict | None) -> None:
        """Puts an ExtendedValue in a cell. Undocumented: one that a merge hides takes none, which is an error here."""
        if self.hidden_by_merge(*place):
            if value is not None:
                raise bad(f"{quoted(self.title)}!{a1(*place)} is hidden by a merge, in which only the first cell takes a value")
            return
        cell = self.cells.setdefault(place, {})
        cell.pop("textFormatRuns", None)
        cell["userEnteredValue"] = value
        self.settle(place)

    def type(self, place: tuple[int, int], value: str) -> None:
        """Puts a text in a cell as if the person typed it: in one of plain text, as it is."""
        plain = (self.form(*place) or {}).get("numberFormat", {}).get("type") == "TEXT"
        found, form = (None, None) if not value else ({"stringValue": value}, None) if plain else entered(value)
        self.enter(place, found)
        if form and "numberFormat" not in (self.form(*place) or {}):
            self.cells[place]["userEnteredFormat"] = (self.form(*place) or {}) | form

    def hidden_by_merge(self, row: int, column: int) -> bool:
        return any(
            merge["startRowIndex"] <= row < merge["endRowIndex"] and merge["startColumnIndex"] <= column < merge["endColumnIndex"] and (row, column) != (merge["startRowIndex"], merge["startColumnIndex"])
            for merge in self.items["merges"]
        )

    def filled(self) -> list[tuple[int, int]]:
        """The cells with a value, in order."""
        return sorted(place for place, cell in self.cells.items() if "userEnteredValue" in cell)

    def covered(self) -> set[tuple[int, int]]:
        """The cells with a value, and those a merge hides under one."""
        found = {place for place, cell in self.cells.items() if "userEnteredValue" in cell}
        for merge in self.items["merges"]:
            if (merge["startRowIndex"], merge["startColumnIndex"]) in found:
                found |= {(row, column) for row in range(merge["startRowIndex"], merge["endRowIndex"]) for column in range(merge["startColumnIndex"], merge["endColumnIndex"])}
        return found

    # The data file's form of it.

    @classmethod
    def read(cls, given: dict, where: str) -> "Sheet":
        if missing := {"id", "title", "rows"} - set(given):
            raise bad(f"{where} has no {', '.join(sorted(missing))}")
        rows = given["rows"]
        if not all(isinstance(row, list) for row in rows):
            raise bad(f"{where}.rows must be lists of cells")
        width = max(map(len, rows), default=0)
        sheet = cls(given["id"], given["title"], given.get("rowCount", max(ROWS, len(rows))), given.get("columnCount", max(COLUMNS, width, len(given.get("columns", [])))))
        if len(rows) > sheet.rows or max(width, len(given.get("columns", []))) > sheet.columns or sheet.id < 0:
            raise bad(f"{where} holds more than its rowCount and columnCount, or a negative id")
        for at, line in enumerate(given.get("columns", [])):
            if line:
                sheet.lines["COLUMNS"][at] = line | ({"format": read_format(line["format"], f"{where}.columns[{at}].format")} if "format" in line else {})
        for at, line in given.get("rowProperties", {}).items():
            if not re.fullmatch(r"0|[1-9]\d{0,8}", at) or int(at) >= sheet.rows or "format" in line:
                raise bad(f"{where}.rowProperties[{at}] must be of a row counted from 0, and has no format")
            sheet.lines["ROWS"][int(at)] = line
        for row, values in enumerate(rows):
            for column, value in enumerate(values):
                if value is not None:
                    sheet.cells[row, column] = sheet.read_cell(value, column, f"{where}.rows[{row}][{column}]")
        sheet.settings = {key: given[key] for key in SETTINGS if key in given}
        sheet.items = {name: given.get(name, []) for name in LISTS}
        sheet.filter = given.get("basicFilter")
        return sheet

    def read_cell(self, given, column: int, where: str) -> dict:
        whole = given if isinstance(given, dict) else {"value": given}
        if whole is given:
            valid("Cell", whole, where)
        cell = {key: whole[key] for key in ("note", "dataValidation", "textFormatRuns") if key in whole}
        if "format" in whole:
            cell["userEnteredFormat"] = read_format(whole["format"], f"{where}.format")
        form = cell.get("userEnteredFormat", self.lines["COLUMNS"].get(column, {}).get("format"))
        value = whole.get("value")
        if isinstance(value, list | dict) or "text" in whole and "value" in whole or "" in (value, whole.get("text")):
            raise bad(f"{where} must be a number, true, false, a text, null, or an object with one of value and text")
        if "text" in whole:
            cell["userEnteredValue"] = {"stringValue": whole["text"]}
        elif isinstance(value, bool):
            cell["userEnteredValue"] = {"boolValue": value}
        elif isinstance(value, str):
            number = from_iso(value) if is_date(form) else None
            if number is None and is_date(form) and value[0] != "=" and re.search(r"\d", value):
                raise bad(f"{where} is {value!r} in a cell shown as a date: write a date as 2026-10-05, 2026-10-05T09:30:00 or 09:30:00, and a text as {{\"text\": {json.dumps(value)}}}")
            if value[0] == "=":
                raise bad(f"{where}: {NO_FORMULAS}, or a text as {{\"text\": ...}}")
            cell["userEnteredValue"] = {"stringValue": value} if number is None else {"numberValue": number}
        elif value is not None:
            finite(value)
            cell["userEnteredValue"] = {"numberValue": value}
        return cell

    def written_cell(self, row: int, column: int):
        cell = self.cells.get((row, column))
        if cell is None:
            return None
        rest = {key: cell[key] for key in ("note", "dataValidation", "textFormatRuns") if key in cell}
        if "userEnteredFormat" in cell:
            rest = {"format": written_format(cell["userEnteredFormat"])} | rest
        if "userEnteredValue" not in cell:
            return rest
        [(kind, value)] = cell["userEnteredValue"].items()
        dated = is_date(self.form(row, column))
        if kind == "stringValue" and (value[:1] == "=" or dated and re.search(r"\d", value)):
            return {"text": value} | rest
        value = to_iso(value) if kind == "numberValue" and dated else value
        return {"value": value} | rest if rest else value

    def written(self) -> dict:
        height = max((row for row, _ in self.cells), default=-1) + 1
        widths = [0] * height
        for row, column in self.cells:
            widths[row] = max(widths[row], column + 1)
        lines = self.lines["COLUMNS"]
        columns = [lines[at] | ({"format": written_format(lines[at]["format"])} if "format" in lines[at] else {}) if lines.get(at) else {} for at in range(max((at for at in lines if lines[at]), default=-1) + 1)]
        out = {"id": self.id, "title": self.title}
        out |= {} if self.rows == max(ROWS, height) else {"rowCount": self.rows}
        out |= {} if self.columns == max(COLUMNS, len(columns), *widths) else {"columnCount": self.columns}
        out |= {key: self.settings[key] for key in SETTINGS if self.settings.get(key)}
        out |= {"columns": columns} if columns else {}
        out |= {"rowProperties": {str(at): line for at, line in sorted(self.lines["ROWS"].items()) if line}} if any(self.lines["ROWS"].values()) else {}
        out["rows"] = [[self.written_cell(row, column) for column in range(widths[row])] for row in range(height)]
        out |= {name: self.items[name] for name in LISTS if self.items[name]}
        return out | ({} if self.filter is None else {"basicFilter": self.filter})


class Book:
    """A spreadsheet, from its file's content: the object the data file holds, or the CSV of its only sheet."""

    def __init__(self, content: dict | str) -> None:
        self.names: list[dict] = []
        self.comments: list[dict] = []
        # Undocumented: the time zone of a spreadsheet made of a text.
        self.zone = "Etc/GMT"
        if isinstance(content, str):
            self.sheets = [from_csv(content, Sheet(0, "Sheet1"))]
            return
        valid("Content", content, "content")
        if not content.get("sheets") or "timeZone" not in content:
            raise bad("content must have a timeZone and sheets")
        content = explicit(content)
        self.zone, self.names, self.comments = content["timeZone"], content.get("namedRanges", []), content.get("comments", [])
        self.sheets = [Sheet.read(given, f"sheets[{at}]") for at, given in enumerate(content["sheets"])]

    def written(self) -> dict:
        out = {"timeZone": self.zone, "sheets": [sheet.written() for sheet in self.sheets]}
        return out | ({"namedRanges": self.names} if self.names else {}) | ({"comments": self.comments} if self.comments else {})

    def check(self, data: dict) -> None:
        """A ToolError when the spreadsheet is not one Sheets can hold, in the app's ``data``."""
        if self.zone not in ZONES:
            raise bad(f"{self.zone!r} is no time zone")
        ids, titles = [sheet.id for sheet in self.sheets], [sheet.title.lower() for sheet in self.sheets]
        if len(set(ids)) < len(ids) or len(set(titles)) < len(titles) or "" in titles or all(sheet.settings.get("hidden") for sheet in self.sheets):
            raise bad("the sheets must have different ids and titles, and one must not be hidden")
        for sheet in self.sheets:
            if not 0 < sheet.rows * sheet.columns <= 20_000_000 or min(sheet.rows, sheet.columns) < 1:
                raise bad(f"{sheet.title} must have at least one row and one column, and at most 20 million cells")
            if not 0 <= sheet.settings.get("frozenRowCount", 0) < sheet.rows or not 0 <= sheet.settings.get("frozenColumnCount", 0) < sheet.columns:
                raise bad(f"You can't freeze all visible rows or columns of {sheet.title}")
            for place, cell in sheet.cells.items():
                value = cell.get("userEnteredValue", {})
                if "dataValidation" in cell:
                    check_condition(cell["dataValidation"].get("condition", {}), RULES)
                if max(map(len, (value.get("stringValue", ""), cell.get("note", "")))) > 50000:
                    raise bad(f"Your input contains more than the maximum of 50000 characters in a single cell, {a1(*place)}.")
                if any(not 0 <= run.get("startIndex", 0) < len(value.get("stringValue", "")) for run in cell.get("textFormatRuns", [])):
                    raise bad(f"the textFormatRuns of {a1(*place)} must start in its text")
            if any(line.get("pixelSize", 0) < 0 for lines in sheet.lines.values() for line in lines.values()):
                raise bad(f"a pixelSize of {sheet.title} is negative")
            check_filter((sheet.filter or {}).get("filterSpecs", []))
            for rule in sheet.items["conditionalFormats"]:
                if self.check_rule(rule) is not sheet:
                    raise bad(f"a conditional format of {sheet.title} has its ranges on another sheet")
            for merge in sheet.items["merges"]:
                if len(merge) != 5 or merge["sheetId"] != sheet.id:
                    raise bad(f"a merge of {sheet.title} must have its sheetId and four indexes")
                _, (top, left, bottom, right) = self.area(merge)
                if (bottom - top) * (right - left) == 1:
                    raise bad(f"a merge of {sheet.title} has only one cell")
                if any("userEnteredValue" in sheet.cells.get((row, column), {}) for row in range(top, bottom) for column in range(left, right) if (row, column) != (top, left)):
                    raise bad(f"a merge of {sheet.title} hides a cell with a value")
            for name, boxes in (("merges", sheet.items["merges"]), ("tables", [table.get("range", {}) for table in sheet.items["tables"]])):
                areas = [self.area(box)[1] for box in boxes]
                if any(meet(one, other) for at, one in enumerate(areas) for other in areas[:at]):
                    raise bad(f"two of the {name} of {sheet.title} overlap")
            for name, (_, key) in ITEMS.items():
                given = [item.get(key) for item in sheet.items[name]]
                if None in given:
                    raise bad(f"one of the {name} of {sheet.title} has no {key}")
                for item in sheet.items[name]:
                    self.check_item(sheet, name, item)
        for name, (_, key) in ITEMS.items():
            given = [item[key] for sheet in self.sheets for item in sheet.items[name]]
            if len(set(given)) < len(given):
                raise bad(f"two of the {name} have the same {key}")
        for sheet in self.sheets:
            if sheet.filter is not None and (sheet.filter.keys() - {"range", "filterSpecs"} or sheet.filter.get("range", {}).get("sheetId") != sheet.id):
                raise bad(f"the basicFilter of {sheet.title} must have a range on it and maybe filterSpecs, and nothing else")
            if sheet.filter is not None and any(not (box := self.area(sheet.filter["range"])[1])[1] <= spec["columnIndex"] < box[3] for spec in sheet.filter.get("filterSpecs", [])):
                raise bad(f"a filterSpec of {sheet.title} has a columnIndex, counted from the sheet's first column, outside the filter's range")
            for item in sheet.items["protectedRanges"]:
                editors = item.get("editors", {})
                if unknown := [*(set(editors.get("users", [])) - set(data["people"])), *(set(editors.get("groups", [])) - set(data["groups"]))]:
                    raise bad(f"the editors of a protected range of {sheet.title} must be existing accounts and groups, not {', '.join(sorted(unknown))}")
        names = [table.get("name", "").lower() for sheet in self.sheets for table in sheet.items["tables"]]
        if "" in names or len(set(names)) < len(names):
            raise bad("the tables must have different names")
        for held in [self.names, *(sheet.items[name] for sheet in self.sheets for name in LISTS), [sheet.filter for sheet in self.sheets if sheet.filter], [cell for sheet in self.sheets for cell in sheet.cells.values() if "dataValidation" in cell]]:
            for given in held:
                self.check_ranges(given)
        for named in self.names:
            if not {"name", "range", "namedRangeId"} <= set(named):
                raise bad("a named range must have a name, a range and a namedRangeId")
            self.check_name(named)
        if len({named["namedRangeId"] for named in self.names}) < len(self.names):
            raise bad("two of the named ranges have the same namedRangeId")
        check_threads(self.comments, data["people"])
        for comment in self.comments:
            if "cell" not in comment:
                raise bad(f"the comment {comment['id']} must have a cell")
            self.place(comment["cell"])

    def check_item(self, sheet: Sheet, name: str, item: dict) -> None:
        """A sheet's table or protected range is on it, and holds nothing the app would pass over."""
        if odd := item.keys() & {"namedRangeId", *(["tableId"] if name != "tables" else [])}:
            raise bad(f"a {sorted(odd)[0]} in one of the {name} is not supported by this connector: give a range")
        if item.get("range", {}).get("sheetId") != sheet.id:
            raise bad(f"one of the {name} of {sheet.title} must have a range on it")
        if name != "tables":
            return
        if len(item["range"]) < 5:
            raise bad(f"a table of {sheet.title} must have a range with four indexes")
        _, (top, left, bottom, right) = self.area(item["range"])
        headers = [{"columnIndex": at, "columnName": sheet.shown(top, left + at)} for at in range(right - left)]
        if bottom - top < 2 or not all(held["columnName"] for held in headers) or [{key: held.get(key) for key in ("columnIndex", "columnName")} for held in item.get("columnProperties", [])] != headers:
            raise bad(f"a table of {sheet.title} must have a row under its header, a text in each cell of the header, and as columnProperties at least {json.dumps(headers)}")
        for held in item["columnProperties"]:
            if "dataValidationRule" in held:
                check_condition(held["dataValidationRule"].get("condition", {}), RULES)

    def name_columns(self) -> None:
        """Gives each table's columns the names in its header. Undocumented: a header cell left empty shows Column 1 and so on."""
        for sheet in self.sheets:
            for table in sheet.items["tables"]:
                _, (top, left, _, _) = self.area(table["range"])
                for at, held in enumerate(table["columnProperties"]):
                    if not sheet.shown(top, left + at):
                        sheet.enter((top, left + at), {"stringValue": f"Column {at + 1}"})
                    held["columnName"] = sheet.shown(top, left + at)

    def check_ranges(self, value) -> None:
        """Every range in it is in a sheet's grid."""
        if isinstance(value, list):
            for item in value:
                self.check_ranges(item)
        elif isinstance(value, dict):
            if value.keys() & {"startRowIndex", "endRowIndex", "startColumnIndex", "endColumnIndex"}:
                if "sheetId" not in value:
                    raise bad(f"the range {json.dumps(value)} has no sheetId")
                self.area(value)
            elif set(value) == {"sheetId"}:
                self.sheet(value["sheetId"])
            elif value.keys() & {"rowIndex"}:
                self.place(value)
            for item in value.values():
                self.check_ranges(item)

    def check_rule(self, rule: dict) -> Sheet:
        """The sheet of a conditional format's rule, which must be a whole one."""
        if not rule.get("ranges") or len(rule.keys() & {"booleanRule", "gradientRule"}) != 1:
            raise bad("a rule needs ranges, and one of booleanRule and gradientRule")
        sheets = {self.area(area)[0].id for area in rule["ranges"]}
        if len(sheets) > 1:
            raise bad("a rule's ranges must be on one sheet")
        if "booleanRule" in rule:
            check_condition(rule["booleanRule"].get("condition", {}), FILTERS)
        elif any(point.get("value", "")[:1] == "=" for point in rule["gradientRule"].values()):
            raise bad(f"a point of a color scale: {NO_FORMULAS}")
        return self.sheet(sheets.pop())

    def check_name(self, named: dict) -> None:
        name = named["name"]
        if not re.fullmatch(r"[^\W\d]\w{0,249}", name) or re.fullmatch(rf"{CELL}|(?i:R\d*C\d*|TRUE|FALSE)", name):
            raise bad(f"{name!r} is not a valid name for a range")
        if sum(other["name"].lower() == name.lower() for other in self.names) > 1:
            raise bad(f"A named range with the name {name!r} already exists")

    # Finding things.

    def titled(self, title: str) -> Sheet | None:
        return next((sheet for sheet in self.sheets if sheet.title.lower() == title.lower()), None)

    def sheet(self, id: int) -> Sheet:
        found = next((sheet for sheet in self.sheets if sheet.id == id), None)
        if found is None:
            raise bad(f"No sheet with id: {id}")
        return found

    def named(self, name: str) -> tuple | None:
        """A named range's sheet and box."""
        found = next((named["range"] for named in self.names if named["name"].lower() == name.lower()), None)
        return None if found is None else (lambda sheet, box: (sheet, *box))(*self.area(found))

    def area(self, given: dict) -> tuple[Sheet, tuple[int, int, int, int]]:
        """A GridRange's sheet and box."""
        sheet = self.sheet(given.get("sheetId", 0))
        box = (given.get("startRowIndex", 0), given.get("startColumnIndex", 0), given.get("endRowIndex", sheet.rows), given.get("endColumnIndex", sheet.columns))
        if min(box) < 0 or box[0] >= box[2] or box[1] >= box[3]:
            raise bad(f"The range {json.dumps(given)} is empty or not valid")
        return sheet, self.inside(sheet, box)

    def inside(self, sheet: Sheet, box: tuple) -> tuple:
        if box[2] > sheet.rows or box[3] > sheet.columns:
            raise bad(f"Range ({self.spelled(sheet, box)}) exceeds grid limits. Max rows: {sheet.rows}, max columns: {sheet.columns}")
        return box

    def place(self, given: dict) -> tuple[Sheet, int, int]:
        """A GridCoordinate's sheet, row and column."""
        sheet, row, column = self.sheet(given.get("sheetId", 0)), given.get("rowIndex", 0), given.get("columnIndex", 0)
        if not 0 <= row < sheet.rows or not 0 <= column < sheet.columns:
            raise bad(f"The place {json.dumps(given)} is outside the sheet's grid")
        return sheet, row, column

    def spelled(self, sheet: Sheet, box: tuple) -> str:
        first, last = a1(box[0], box[1]), a1(box[2] - 1, box[3] - 1)
        return f"{quoted(sheet.title)}!{first}" + ("" if first == last else f":{last}")

    def locate(self, given: str) -> tuple[Sheet, tuple]:
        """The sheet and the box, its ends maybe None or beyond the grid, of a range in A1 or R1C1 notation (guides/concepts)."""
        prefix, mark, body = given.rpartition("!")
        visible = next(sheet for sheet in self.sheets if not sheet.settings.get("hidden"))
        sheet = self.titled(title_of(prefix + "!")) if mark else visible
        if sheet is None:
            raise bad(f"Unable to parse range: {given}")
        if re.fullmatch(rf"{CELL}(?::\$?(?:[A-Za-z]{{1,3}}(?:\$?[1-9]\d{{0,7}})?|[1-9]\d{{0,7}}))?|{CROSS}", body):
            return sheet, bounds(body)
        if found := re.fullmatch(r"R([1-9]\d{0,7})C([1-9]\d{0,7})(?::R([1-9]\d{0,7})C([1-9]\d{0,7}))?", body, re.I):
            top, left, bottom, right = (int(at) if at else None for at in found.groups())
            bottom, right = bottom or top, right or left
            return sheet, (min(top, bottom) - 1, min(left, right) - 1, max(top, bottom), max(left, right))
        if re.search(r"^R(\d*|\[-?\d+\])C\[", body, re.I) or re.search(r"^R\[", body, re.I):
            raise bad(f"Unable to parse range: {given}. A range relative to a cell (R[1]C[1]) needs a cell to start from, and here there is none")
        if not mark:
            if found := self.named(body):
                return found[0], found[1:]
            if whole := self.titled(title_of(body + "!")):
                return whole, (0, 0, None, None)
        raise bad(f"Unable to parse range: {given}")

    def reading(self, given: str) -> tuple[Sheet, tuple]:
        """The part of a range that is in the grid."""
        sheet, box = self.locate(given)
        clipped = sheet.box(*box)
        if clipped is None:
            raise bad(f"Range ({given}) exceeds grid limits. Max rows: {sheet.rows}, max columns: {sheet.columns}")
        return sheet, clipped

    def reshape(self, sheet: Sheet, dimension: str, point: "Move", band: tuple[int, int] = (0, HUGE)) -> None:
        """Moves a sheet's rows or columns: ``point`` gives an index's new one, None for one taken away, and
        ``point.span`` a range's. In a ``band`` of the other dimension only cells move, not whole lines.
        Ranges and all that is placed on the sheet follow."""
        rows, entire = dimension == "ROWS", band == (0, HUGE)

        def within(start: int, end: int) -> bool:
            return band[0] <= start and end <= band[1]

        if not rows and entire:
            for table in sheet.items["tables"]:
                start, end = table["range"]["startColumnIndex"], table["range"]["endColumnIndex"]
                after = point.span(start, end)
                if after and after[1] - after[0] != end - start:
                    raise bad(f"adding or taking away columns of the table {table['name']!r} this way is not supported by this connector: change its range with updateTable first")
                if after:
                    for held in table["columnProperties"]:
                        held["columnIndex"] = point(start + held["columnIndex"]) - after[0]
                    table["columnProperties"].sort(key=lambda held: held["columnIndex"])

        start_key, end_key, cross_start, cross_end = ("startRowIndex", "endRowIndex", "startColumnIndex", "endColumnIndex") if rows else ("startColumnIndex", "endColumnIndex", "startRowIndex", "endRowIndex")

        def kept(node) -> bool:
            """Moves the ranges in it; whether it is still somewhere."""
            if isinstance(node, list):
                full = bool(node)
                node[:] = [item for item in node if not isinstance(item, dict) or kept(item)]
                return bool(node) or not full
            if node == {"sheetId": sheet.id}:
                return point.limit > 0
            if node.get("sheetId") == sheet.id:
                if node.keys() & {start_key, end_key} and (entire or within(node.get(cross_start, 0), node.get(cross_end, HUGE))):
                    after = point.span(node.get(start_key, 0), node.get(end_key, HUGE))
                    if after is None:
                        return False
                    node |= {key: value for key, value in zip((start_key, end_key), after) if key in node}
                at, cross = ("rowIndex", "columnIndex") if rows else ("columnIndex", "rowIndex")
                if node.keys() & {"rowIndex", "columnIndex"} and within(node.get(cross, 0), node.get(cross, 0) + 1):
                    after = point(node.get(at, 0))
                    if after is None:
                        return False
                    node[at] = after
            if not rows and entire and "filterCriteria" in node:
                after = point(node["columnIndex"])
                if after is None:
                    return False
                node["columnIndex"] = after
            for key, value in list(node.items()):
                if isinstance(value, dict | list) and not kept(value):
                    if key in ("range", "ranges", "cell"):
                        return False
                    del node[key]
            return True

        for held in (self.names, self.comments, *sheet.items.values()):
            kept(held)
        if sheet.filter is not None and not kept(sheet.filter):
            sheet.filter = None
        sheet.items["merges"] = [merge for merge in sheet.items["merges"] if (merge["endRowIndex"] - merge["startRowIndex"]) * (merge["endColumnIndex"] - merge["startColumnIndex"]) > 1]
        # A column's format is for its own cells: one that comes to another column keeps what it had.
        if not rows and not entire:
            for (row, column), cell in list(sheet.cells.items()):
                if band[0] <= row < band[1] and (after := point(column)) not in (None, column) and "userEnteredFormat" not in cell:
                    cell["userEnteredFormat"] = sheet.form(row, column) or {}
        cells = {}
        for (row, column), cell in sheet.cells.items():
            at, cross = (row, column) if rows else (column, row)
            if band[0] <= cross < band[1]:
                at = point(at)
            if at is not None:
                cells[(at, cross) if rows else (cross, at)] = cell
        sheet.cells = cells
        if entire:
            sheet.lines[dimension] = {after: line for at, line in sheet.lines[dimension].items() if (after := point(at)) is not None}
        for place in list(sheet.cells):
            sheet.settle(place)
        limit = max(point.limit, max((place[0 if rows else 1] for place in sheet.cells), default=0) + 1)
        if rows:
            sheet.rows = limit
        else:
            sheet.columns = limit
        if sheet.filter and "filterSpecs" in sheet.filter:
            # Undocumented: what is for a column moved out of the filter goes.
            _, (_, left, _, right) = self.area(sheet.filter["range"])
            sheet.filter["filterSpecs"] = [spec for spec in sheet.filter["filterSpecs"] if left <= spec["columnIndex"] < right]


class Move:
    """Where lines go when ``count`` are put in at ``start`` (add), taken away from it (remove) or moved to before the
    line ``to`` (move). ``limit``, how many lines there are then."""

    def __init__(self, limit: int, start: int, count: int, kind: str, to: int = 0) -> None:
        self.limit, self.start, self.count, self.kind = limit, start, count, kind
        self.to = to if to <= start else to - count

    def __call__(self, at: int) -> int | None:
        if self.kind != "add" and self.start <= at < self.start + self.count:
            return None if self.kind == "remove" else at - self.start + self.to
        at = at if self.kind == "add" or at < self.start else at - self.count
        return at + self.count if self.kind != "remove" and at >= (self.start if self.kind == "add" else self.to) else at

    def span(self, start: int, end: int) -> tuple[int, int] | None:
        """Where [start, end) is then, an end of HUGE staying open; None when none of it is left."""
        if self.kind == "move" and self.start <= start and end <= self.start + self.count:
            return self(start), self(start) + end - start
        gap = self.start
        after = end
        if self.kind != "add":
            start, after = (at if at <= self.start else max(self.start, at - self.count) for at in (start, after))
            gap = self.to
        if self.kind != "remove":
            start, after = start + self.count * (start >= gap), after + self.count * (after > gap)
        after = HUGE if end >= HUGE else after
        return (start, after) if start < min(after, self.limit) else None


def from_csv(content: str, sheet: Sheet) -> Sheet:
    """A CSV's cells, read as if typed, on an empty sheet. The format most numbers of a column have is the column's."""
    forms: dict[int, list] = {}
    for row, values in enumerate(csv_rows(content)):
        for column, value in enumerate(values):
            if value == "":
                continue
            found, form = entered(value)
            sheet.cells[row, column] = {"userEnteredValue": found}
            if "numberValue" in found:
                forms.setdefault(column, []).append(form or {})
                sheet.cells[row, column]["userEnteredFormat"] = form or {}
    for column, given in forms.items():
        if usual := max(given, key=given.count):
            sheet.lines["COLUMNS"][column] = {"format": usual}
    for place in list(sheet.cells):
        sheet.settle(place)
    sheet.rows = max(sheet.rows, max((row for row, _ in sheet.cells), default=0) + 1)
    sheet.columns = max(sheet.columns, max((column for _, column in sheet.cells), default=0) + 1)
    return sheet


def entered(value: str) -> tuple[dict, dict | None]:
    """The ExtendedValue of a text typed into a cell, and the format it brings."""
    if value[:1] == "=" and len(value) > 1:
        raise bad(NO_FORMULAS)
    if value[:1] == "'":
        return {"stringValue": value[1:]}, None
    found, form = typed(value)
    return {{str: "stringValue", bool: "boolValue"}.get(type(found), "numberValue"): found}, form


def finite(value: float) -> float | int:
    """A number as a cell keeps it."""
    try:
        return tidy(value)
    except OverflowError:
        raise bad("a number is too large for a cell") from None


# ----------------------------------------------------------------------------------------------------
# What cells show, and whether they meet a condition.

WHITE, BLACK = {"red": 1, "green": 1, "blue": 1}, {}
# The format of a cell with none, as the API answers it.
DEFAULT = {
    "backgroundColorStyle": {"rgbColor": WHITE}, "padding": {"top": 2, "right": 3, "bottom": 2, "left": 3}, "verticalAlignment": "BOTTOM", "wrapStrategy": "OVERFLOW_CELL",
    "textFormat": {"foregroundColorStyle": {"rgbColor": BLACK}, "fontFamily": "Arial", "fontSize": 10, "bold": False, "italic": False, "strikethrough": False, "underline": False},
}
RELATIVE = {"PAST_WEEK": 7, "YESTERDAY": 1, "TODAY": 0, "TOMORROW": -1}


def merged(one: dict, other: dict) -> dict:
    """``one`` with the fields of ``other`` over its own."""
    return one | {key: merged(one[key], item) if isinstance(item, dict) and isinstance(one.get(key), dict) and not key.endswith("Style") else item for key, item in other.items()}


def before_months(at: datetime, months: int) -> datetime:
    """The same day so many months, at most 12, before, or the month's last when it has no such day."""
    year, month = at.year + (at.month - months - 1) // 12, (at.month - months - 1) % 12 + 1
    end = (datetime(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)).day
    return datetime(year, month, min(at.day, end))


def meets(condition: dict, sheet: Sheet, row: int, column: int, on: date) -> bool:
    """Whether a filter's condition holds for a cell, on a day."""
    kind, value, look = condition["type"], sheet.value(row, column), sheet.shown(row, column)
    wanted = []
    for given in condition.get("values", []):
        if relative := given.get("relativeDate"):
            today = datetime.combine(on, datetime.min.time())
            wanted.append(serial(today - timedelta(days=RELATIVE[relative]) if relative in RELATIVE else before_months(today, 1 if relative == "PAST_MONTH" else 12)))
        else:
            said = given.get("userEnteredValue", "")
            wanted.append(said if kind.startswith("TEXT") else typed(said)[0])
    if kind in ("BLANK", "NOT_BLANK"):
        return (look == "") == (kind == "BLANK")
    if kind.startswith("TEXT"):
        text_shown, said = look.lower(), str(wanted[0]).lower()
        return {
            "TEXT_CONTAINS": said in text_shown, "TEXT_NOT_CONTAINS": said not in text_shown, "TEXT_STARTS_WITH": text_shown.startswith(said),
            "TEXT_ENDS_WITH": text_shown.endswith(said), "TEXT_EQ": text_shown == said, "TEXT_NOT_EQ": text_shown != said,
        }[kind]
    if not is_number(value) or not all(map(is_number, wanted)):
        return kind.endswith("NOT_EQ")
    if kind.startswith("DATE"):
        value = math.floor(value)
    first, last = wanted[0], wanted[-1]
    return {
        "GREATER": value > first, "GREATER_THAN_EQ": value >= first, "LESS": value < first, "LESS_THAN_EQ": value <= first, "EQ": value == first, "NOT_EQ": value != first,
        "BETWEEN": first <= value <= last, "NOT_BETWEEN": not first <= value <= last, "BEFORE": value < first, "AFTER": value > first, "ON_OR_BEFORE": value <= first, "ON_OR_AFTER": value >= first,
    }[kind.partition("_")[2]]


# The number of values each condition of a filter takes; ONE_OF_LIST and the rest are for data validation only.
FILTERS = {
    **dict.fromkeys(("BLANK", "NOT_BLANK"), 0), **dict.fromkeys(("NUMBER_BETWEEN", "NUMBER_NOT_BETWEEN", "DATE_BETWEEN", "DATE_NOT_BETWEEN"), 2),
    **dict.fromkeys(("NUMBER_GREATER", "NUMBER_GREATER_THAN_EQ", "NUMBER_LESS", "NUMBER_LESS_THAN_EQ", "NUMBER_EQ", "NUMBER_NOT_EQ", "TEXT_CONTAINS", "TEXT_NOT_CONTAINS", "TEXT_STARTS_WITH",
                     "TEXT_ENDS_WITH", "TEXT_EQ", "TEXT_NOT_EQ", "DATE_EQ", "DATE_NOT_EQ", "DATE_BEFORE", "DATE_AFTER", "DATE_ON_OR_BEFORE", "DATE_ON_OR_AFTER"), 1),
}
# Of data validation and conditional formats; None, any number from one on.
RULES = FILTERS | {"TEXT_IS_EMAIL": 0, "TEXT_IS_URL": 0, "DATE_IS_VALID": 0, "ONE_OF_LIST": None, "BOOLEAN": None}


def check_condition(condition: dict, kinds: dict) -> None:
    kind, count = condition.get("type"), len(condition.get("values", []))
    if kind in ("CUSTOM_FORMULA", "ONE_OF_RANGE") or any(given.get("userEnteredValue", "")[:1] == "=" for given in condition.get("values", [])):
        raise bad(f"a condition of type {kind}: {'a list taken from a range is not supported by this connector: use ONE_OF_LIST' if kind == 'ONE_OF_RANGE' else 'formulas are not supported by this connector: use a type that compares with a plain value'}")
    if kind not in kinds or (kinds[kind] != count if kinds[kind] is not None else kind == "ONE_OF_LIST" and not count or kind == "BOOLEAN" and count > 2):
        raise bad(f"a condition of type {kind} with {count} values is not one that can be here")
    for given in condition.get("values", []):
        said = given.get("userEnteredValue", "")
        if "relativeDate" in given:
            fits = kinds is FILTERS and kind in ("DATE_BEFORE", "DATE_AFTER", "DATE_ON_OR_BEFORE", "DATE_ON_OR_AFTER")
        else:
            fits = not kind.startswith(("NUMBER", "DATE")) or is_number(typed(said)[0])
        if not fits:
            raise bad(f"{json.dumps(given)} is not a value for a condition of type {kind}")


def check_filter(specs: list[dict]) -> None:
    for spec in specs:
        criteria = spec.get("filterCriteria", {})
        if not {"columnIndex", "filterCriteria"} <= spec.keys() or criteria.keys() - {"hiddenValues", "condition"}:
            raise bad("a filterSpec needs a columnIndex and, as filterCriteria, hiddenValues or a condition: filtering by color is not supported by this connector")
        if "condition" in criteria:
            check_condition(criteria["condition"], FILTERS)


def hidden_rows(book: Book, sheet: Sheet, on: date) -> set[int]:
    """The rows the sheet's filter hides."""
    if not sheet.filter:
        return set()
    _, (top, _, bottom, _) = book.area(sheet.filter["range"])
    hidden = set()
    for spec in sheet.filter.get("filterSpecs", []):
        criteria, column = spec.get("filterCriteria", {}), spec["columnIndex"]
        for row in range(top + 1, bottom):
            if sheet.shown(row, column) in criteria.get("hiddenValues", []) or "condition" in criteria and not meets(criteria["condition"], sheet, row, column, on):
                hidden.add(row)
    return hidden


# ----------------------------------------------------------------------------------------------------
# The requests of update_spreadsheet (reference/rest/v4/spreadsheets/request).

REFUSED = {
    **dict.fromkeys(("addDataSource", "updateDataSource", "deleteDataSource", "refreshDataSource", "cancelDataSourceRefresh"), "a data source needs a Google Cloud project"),
    "autoFill": "write the values with update_values", **dict.fromkeys(("createDeveloperMetadata", "updateDeveloperMetadata", "deleteDeveloperMetadata"), "write it in cells"),
    **dict.fromkeys(("addChart", "updateChartSpec", "addSlicer", "updateSlicerSpec", "deleteEmbeddedObject", "updateEmbeddedObjectPosition", "updateEmbeddedObjectBorder"), "charts and slicers are made in Sheets itself"),
    **dict.fromkeys(("addDimensionGroup", "deleteDimensionGroup", "updateDimensionGroup"), "hide rows or columns with updateDimensionProperties"),
    **dict.fromkeys(("addFilterView", "updateFilterView", "deleteFilterView", "duplicateFilterView"), "use setBasicFilter"),
    **dict.fromkeys(("addBanding", "updateBanding", "deleteBanding"), "use repeatCell with userEnteredFormat.backgroundColorStyle"),
    "autoResizeDimensions": "use updateDimensionProperties with a pixelSize", "updateBorders": "use repeatCell with userEnteredFormat.borders", "randomizeRange": "write the rows in the order you want with update_values",
}
DELIMITERS = {"COMMA": ",", "SEMICOLON": ";", "PERIOD": ".", "SPACE": " "}
SIZES = {"ROWS": 21, "COLUMNS": 100}


def grid_range(sheet: Sheet, box: tuple) -> dict:
    return {"sheetId": sheet.id, "startRowIndex": box[0], "endRowIndex": box[2], "startColumnIndex": box[1], "endColumnIndex": box[3]}


def places_in(box: tuple) -> Iterator[tuple[int, int]]:
    return ((row, column) for row in range(box[0], box[2]) for column in range(box[1], box[3]))


def meet(one: tuple, other: tuple) -> bool:
    return one[0] < other[2] and other[0] < one[2] and one[1] < other[3] and other[1] < one[3]


def within(one: tuple, other: tuple) -> bool:
    return other[0] <= one[0] and other[1] <= one[1] and one[2] <= other[2] and one[3] <= other[3]


def without_empty(value):
    """The same, with no empty object in it."""
    return {key: item for key, given in value.items() if (item := without_empty(given)) != {} or key in ("rgbColor", "colorStyle") or key.endswith("ColorStyle")} if isinstance(value, dict) else value


class Edits(Requests):
    """Makes the requests on a spreadsheet: each kind is the method of its name, given the request, and returns its reply."""

    def __init__(self, app: "GoogleSheets", book: Book, file: dict) -> None:
        super().__init__(app, DEFS, REFUSED, book.comments)
        self.book, self.file = book, file

    def act(self, kind: str, given: dict) -> dict | None:
        before = {} if kind in THREADS else self.protected()
        reply = super().act(kind, explicit(given))
        if before:
            self.check_protected(before)
        return both_colors(reply)

    # What requests share.

    def protected(self) -> dict:
        """What the person may not change: {the id of a protection: (it without its range, its cells)}."""
        if self.app.drive.may(self.file, "owner"):
            return {}
        found = {}
        for sheet in self.book.sheets:
            for item in sheet.items["protectedRanges"]:
                if item.get("warningOnly") or self.me in item.get("editors", {}).get("users", []):
                    continue
                _, box = self.book.area(item["range"])
                free = [self.book.area(given)[1] for given in item.get("unprotectedRanges", [])]
                cells = {}
                for (row, column), cell in sheet.cells.items():
                    if box[0] <= row < box[2] and box[1] <= column < box[3] and not any(area[0] <= row < area[2] and area[1] <= column < area[3] for area in free):
                        cells[row - box[0], column - box[1]] = copy.deepcopy(cell)
                whole_sheet = set(item["range"]) == {"sheetId"}
                size = (box[2] - box[0], box[3] - box[1])
                found[item["protectedRangeId"]] = ({key: value for key, value in item.items() if key not in ("range", "unprotectedRanges")}, size, sheet.title if whole_sheet else None, cells)
        return found

    def check_protected(self, before: dict) -> None:
        after = self.protected()
        if any(after.get(key) != value for key, value in before.items()):
            raise bad("You are trying to edit a protected cell or object. Please contact the spreadsheet owner to remove protection if you need to edit.")

    def area(self, given: dict, field: str = "range") -> tuple[Sheet, tuple]:
        self.need(given, field)
        return self.book.area(given[field])

    def paths(self, given: dict, name: str) -> list[tuple[str, ...]]:
        """The fields a request changes, in the names the app keeps them by."""
        try:
            found = field_paths(given.get("fields", ""), name, DEFS)
        except ValueError as error:
            raise bad(str(error)) from None
        return [tuple(part for field in path for part in ((field + "Style", *(["rgbColor"] if field != path[-1] else [])) if is_color(field) else (field,))) for path in found]

    def assign(self, target: dict, given: dict, paths: list) -> None:
        try:
            assign(target, given, paths)
        except ValueError as error:
            raise bad(str(error)) from None

    def lines(self, given: dict, field: str = "range") -> tuple[Sheet, str, int, int]:
        """A DimensionRange's sheet, dimension, start and end."""
        self.need(given, field)
        given = given[field]
        dimension = self.dimension(given.get("dimension"))
        sheet = self.book.sheet(given["sheetId"])
        limit = sheet.rows if dimension == "ROWS" else sheet.columns
        start, end = given.get("startIndex", 0), given.get("endIndex", limit)
        if not 0 <= start < end <= limit:
            raise bad(f"the {dimension.lower()} from {start} to {end} are not in the sheet, which has {limit}")
        return sheet, dimension, start, end

    def dimension(self, given: str | None) -> str:
        if given not in SIZES:
            raise bad("the dimension must be ROWS or COLUMNS")
        return given

    def grow(self, sheet: Sheet, bottom: int, right: int) -> None:
        """Makes the grid large enough for what is put there."""
        sheet.rows, sheet.columns = max(sheet.rows, bottom), max(sheet.columns, right)

    def new_id(self, name: str, given: dict | None = None) -> int | str:
        """The id a new thing of a sheet's list ``name`` is given, or the next."""
        key = ITEMS[name][1]
        used = {item[key] for sheet in self.book.sheets for item in sheet.items[name]}
        if given and key in given:
            if given[key] in used or isinstance(given[key], int) and given[key] < 0:
                raise bad(f"{key} {given[key]!r} is taken or not valid")
            return given[key]
        return self.fresh(used, str if key == "tableId" else int)

    def item(self, name: str, id: int | str | None) -> tuple[Sheet, dict]:
        key = ITEMS[name][1]
        found = next(((sheet, item) for sheet in self.book.sheets for item in sheet.items[name] if item[key] == id), None)
        if found is None:
            raise bad(f"No {ITEMS[name][0]} with {key}: {id}")
        return found

    def add(self, name: str, given: dict, sheet: Sheet, **more) -> dict:
        """Puts a new thing in a sheet's list; the reply."""
        field, key = ITEMS[name]
        made = given | more | {key: self.new_id(name, given)}
        sheet.items[name].append(made)
        return {field: made}

    def update(self, name: str, given: dict, type_name: str) -> dict:
        """Changes the fields of a thing in a sheet's list, which goes to its range's sheet."""
        field, key = ITEMS[name]
        self.need(given, field)
        paths = [path for path in self.paths(given, type_name)]
        sheet, item = self.item(name, given[field].get(key))
        self.assign(item, given[field], [path for path in paths if path[0] != key])
        item[key] = given[field][key]
        after = self.area(item)[0]
        if after is not sheet:
            sheet.items[name].remove(item)
            after.items[name].append(item)
        return item

    def remove(self, name: str, id: int | str | None) -> None:
        sheet, item = self.item(name, id)
        sheet.items[name].remove(item)

    def put(self, sheet: Sheet, place: tuple[int, int], given: dict, paths: list) -> None:
        """Changes the fields ``paths`` of a cell to those of the CellData ``given``."""
        cell = copy.deepcopy(sheet.cells.get(place, {}))
        if form := sheet.form(*place):
            cell["userEnteredFormat"] = copy.deepcopy(form)
        named = {path[0] for path in paths}
        if odd := named - {"*", *WRITTEN}:
            raise bad(f"writing the field {sorted(odd)[0]} of a cell is not supported by this connector: it writes {', '.join(WRITTEN)}")
        if odd := given.keys() & {"pivotTable", "dataSourceTable", "dataSourceFormula", "chipRuns"}:
            raise bad(f"a cell's {sorted(odd)[0]} is not supported by this connector: write plain values")
        value = cell.pop("userEnteredValue", None)
        self.assign(cell, given, [path for path in paths if path[0] != "userEnteredValue"])
        cell = {key: item for key, item in cell.items() if key in WRITTEN and key != "userEnteredValue"}
        if named & {"*", "userEnteredValue"}:
            value = self.entered(given.get("userEnteredValue"))
            if "textFormatRuns" not in named and "*" not in named:
                cell.pop("textFormatRuns", None)
        if "userEnteredFormat" in cell:
            cell["userEnteredFormat"] = self.clean_format(cell["userEnteredFormat"])
        elif sheet.lines["COLUMNS"].get(place[1], {}).get("format"):
            cell["userEnteredFormat"] = {}
        if "dataValidation" in cell:
            check_condition(cell["dataValidation"].get("condition", {}), RULES)
        if cell.get("textFormatRuns") and "stringValue" not in (value or {}):
            raise bad("textFormatRuns are only for a cell with a text")
        runs = cell.pop("textFormatRuns", None)
        sheet.cells[place] = cell
        if not sheet.hidden_by_merge(*place) or value and named & {"*", "userEnteredValue"}:
            sheet.enter(place, value)
        if runs:
            sheet.cells[place]["textFormatRuns"] = runs
        sheet.settle(place)

    def entered(self, value: dict | None) -> dict | None:
        """An ExtendedValue as a cell keeps it."""
        if not value or value == {"stringValue": ""}:
            return None
        if "formulaValue" in value:
            raise bad(NO_FORMULAS)
        if len(value) > 1 or "errorValue" in value:
            raise bad("userEnteredValue must have exactly one of numberValue, stringValue and boolValue")
        return {"numberValue": finite(value["numberValue"])} if "numberValue" in value else dict(value)

    def clean_format(self, form: dict) -> dict:
        form = without_empty(form)
        if "borders" in form:
            borders = {side: border for side, border in form["borders"].items() if border.get("style") != "NONE"}
            form = {key: item for key, item in form.items() if key != "borders"} | ({"borders": borders} if borders else {})
        if form.get("numberFormat", {}).get("type", "TEXT") not in PATTERNS or "numberFormat" in form and "type" not in form["numberFormat"]:
            raise bad("userEnteredFormat.numberFormat needs a type")
        if not is_pattern(form.get("numberFormat", {}).get("pattern", "")):
            raise bad(f"userEnteredFormat.numberFormat: {NO_PATTERN}")
        return form

    def permute(self, sheet: Sheet, box: tuple, order: list[int]) -> None:
        """Puts the rows of a box in another order; those ``order`` leaves out go, and empty ones are last."""
        top, left, bottom, right = box
        if any(meet(box, self.book.area(merge)[1]) for merge in sheet.items["merges"]):
            raise bad("the range has merged cells, whose rows cannot be moved")
        held = {place: sheet.cells.pop(place) for place in places_in(box) if place in sheet.cells}
        to = {before: top + at for at, before in enumerate(order)}
        for (row, column), cell in held.items():
            if row in to:
                sheet.cells[to[row], column] = cell
        for comment in list(self.book.comments):
            where = self.book.place(comment["cell"])
            if where[0] is sheet and top <= where[1] < bottom and left <= where[2] < right:
                if where[1] in to:
                    comment["cell"]["rowIndex"] = to[where[1]]
                else:
                    self.book.comments.remove(comment)

    def add_merge(self, sheet: Sheet, box: tuple) -> None:
        self.clear_merges(sheet, box)
        if (box[2] - box[0]) * (box[3] - box[1]) > 1:
            sheet.items["merges"].append(grid_range(sheet, box))
            for place in places_in(box):
                if place != box[:2] and "userEnteredValue" in sheet.cells.get(place, {}):
                    sheet.cells[place].pop("textFormatRuns", None)
                    del sheet.cells[place]["userEnteredValue"]
                    sheet.settle(place)

    def clear_merges(self, sheet: Sheet, box: tuple) -> None:
        for merge in list(sheet.items["merges"]):
            _, area = self.book.area(merge)
            if within(area, box):
                sheet.items["merges"].remove(merge)
            elif meet(area, box):
                raise bad("the range covers a part of a merge: You must select all cells in a merged range to merge or unmerge them.")

    # Cells.

    def updateCells(self, given: dict) -> None:
        paths, rows = self.paths(given, "CellData"), given.get("rows", [])
        if ("range" in given) == ("start" in given):
            raise bad("it needs one of range and start")
        height, width = len(rows), max((len(row.get("values", [])) for row in rows), default=0)
        if "start" in given:
            sheet, top, left = self.book.place(given["start"])
            box = self.book.inside(sheet, (top, left, top + max(height, 1), left + max(width, 1)))
        else:
            sheet, box = self.area(given)
            top, left = box[:2]
            if height > box[2] - top or width > box[3] - left:
                raise bad("the rows are larger than the range")
        for row, column in places_in(box):
            values = rows[row - top].get("values", []) if row - top < height else []
            if column - left < len(values) or "range" in given:
                self.put(sheet, (row, column), values[column - left] if column - left < len(values) else {}, paths)

    def repeatCell(self, given: dict) -> None:
        sheet, box = self.area(given)
        paths, cell = self.paths(given, "CellData"), given.get("cell", {})
        if box[0] == 0 and box[2] == sheet.rows and all(path[0] == "userEnteredFormat" for path in paths):
            return self.format_columns(sheet, box, cell, paths)
        for place in places_in(box):
            self.put(sheet, place, cell, paths)

    def format_columns(self, sheet: Sheet, box: tuple, cell: dict, paths: list) -> None:
        """A format for whole columns is theirs, and that of their cells with one of their own."""
        own = [place for place in sheet.cells if box[1] <= place[1] < box[3] and "userEnteredFormat" in sheet.cells[place]]
        for place in own:
            self.put(sheet, place, cell, paths)
        for column in range(box[1], box[3]):
            line = sheet.lines["COLUMNS"].setdefault(column, {})
            held = {place: sheet.form(*place) or {} for place in own if place[1] == column}
            whole_cell = {"userEnteredFormat": copy.deepcopy(line.pop("format", {}))}
            self.assign(whole_cell, cell, paths)
            if form := self.clean_format(whole_cell.get("userEnteredFormat", {})):
                line["format"] = form
            for place, form in held.items():
                sheet.cells.setdefault(place, {})["userEnteredFormat"] = form
                sheet.settle(place)

    def appendCells(self, given: dict) -> None:
        paths, rows = self.paths(given, "CellData"), given.get("rows", [])
        if "tableId" in given:
            sheet, table = self.item("tables", given["tableId"])
            _, (first, left, end, right) = self.book.area(table["range"])
            # guides/tables: at the first free row, above a footer, with rows put in for what does not fit.
            end -= "footerColorStyle" in table.get("rowsProperties", {})
            top = max((row for row, column in sheet.filled() if first <= row < end and left <= column < right), default=first) + 1
            if any(len(row.get("values", [])) > right - left for row in rows):
                raise bad("a row is wider than the table")
            if (missing := top + len(rows) - end) > 0:
                held = dict(table["range"])
                self.shift(sheet, "ROWS", end, missing, (left, right))
                table["range"] = held | {"endRowIndex": held["endRowIndex"] + missing}
        else:
            sheet, left = self.book.sheet(given.get("sheetId", 0)), 0
            top = max((row for row, _ in sheet.covered()), default=-1) + 1
        self.grow(sheet, top + len(rows), left + max((len(row.get("values", [])) for row in rows), default=0))
        for row, line in enumerate(rows):
            for column, cell in enumerate(line.get("values", [])):
                self.put(sheet, (top + row, left + column), cell, paths)

    def findReplace(self, given: dict) -> dict:
        scopes = [key for key in ("range", "sheetId", "allSheets") if key in given and given[key] is not False]
        if len(scopes) != 1 or not given.get("find"):
            raise bad("it needs a text to find, and exactly one of range, sheetId and allSheets")
        pattern, replacement = self.finder(given["find"], given), given.get("replacement", "")
        if "allSheets" in scopes:
            areas = [(sheet, (0, 0, sheet.rows, sheet.columns)) for sheet in self.book.sheets]
        else:
            areas = [self.area(given) if "range" in scopes else self.book.area({"sheetId": given["sheetId"]})]
        counts = dict.fromkeys(("valuesChanged", "rowsChanged", "sheetsChanged", "occurrencesChanged"), 0)
        for sheet, box in areas:
            rows = set()
            for place in sheet.filled():
                if not (box[0] <= place[0] < box[2] and box[1] <= place[1] < box[3]):
                    continue
                before = sheet.shown(*place)
                if given.get("matchEntireCell"):
                    after, count = (replacement, 1) if pattern.fullmatch(before) else (before, 0)
                else:
                    after, count = pattern.subn(lambda _: replacement, before)
                if not count:
                    continue
                counts["occurrencesChanged"] += count
                counts["valuesChanged"] += 1
                rows.add(place[0])
                if after == before:
                    continue
                if after[:1] == "=" != before[:1]:
                    raise bad(f"it would make {quoted(sheet.title)}!{a1(*place)} the formula {after[:100]!r}: {NO_FORMULAS}")
                if "stringValue" in sheet.cells[place]["userEnteredValue"]:
                    sheet.enter(place, {"stringValue": after} if after else None)
                else:
                    sheet.type(place, after)
            counts["rowsChanged"] += len(rows)
            counts["sheetsChanged"] += bool(rows)
        return {key: value for key, value in counts.items() if value}

    def copied(self, kind: str, sheet: Sheet, box: tuple) -> dict[tuple[int, int], dict]:
        """What a paste of the type takes from each cell of a box, by its place in it."""
        kind = "PASTE_NORMAL" if kind is None else kind
        if kind == "PASTE_CONDITIONAL_FORMATTING":
            raise bad("pasting conditional formats is not supported by this connector: use addConditionalFormatRule")
        found = {}
        for row, column in places_in(box):
            cell = copy.deepcopy(sheet.cells.get((row, column), {}))
            form = copy.deepcopy(sheet.form(row, column) or {})
            if kind == "PASTE_NO_BORDERS":
                cell["userEnteredFormat"] = {key: item for key, item in form.items() if key != "borders"}
            elif kind in ("PASTE_NORMAL", "PASTE_FORMAT"):
                cell["userEnteredFormat"] = form
            keep = {"PASTE_VALUES": {"userEnteredValue"}, "PASTE_FORMULA": {"userEnteredValue"}, "PASTE_FORMAT": {"userEnteredFormat"}, "PASTE_DATA_VALIDATION": {"dataValidation"}}.get(kind, set(WRITTEN))
            found[row - box[0], column - box[1]] = {key: cell.get(key) for key in WRITTEN if key in keep}
        return found

    def paste(self, sheet: Sheet, place: tuple[int, int], fields: dict) -> None:
        """Puts what copied() took in a cell, whose other fields stay."""
        cell = sheet.cells.setdefault(place, {})
        for key, value in fields.items():
            if value is None:
                cell.pop(key, None)
            else:
                cell[key] = copy.deepcopy(value)
        if "userEnteredValue" in fields and "textFormatRuns" not in fields:
            cell.pop("textFormatRuns", None)
        sheet.settle(place)
        if fields.get("userEnteredValue") and sheet.hidden_by_merge(*place):
            sheet.enter(place, fields["userEnteredValue"])

    def copyPaste(self, given: dict) -> None:
        (sheet, box), (target, to) = self.area(given, "source"), self.area(given, "destination")
        kind, turned = given.get("pasteType"), given.get("pasteOrientation") == "TRANSPOSE"
        cells = self.copied(kind, sheet, box)
        height, width = box[2] - box[0], box[3] - box[1]
        merges = [] if kind not in (None, "PASTE_NORMAL", "PASTE_FORMAT", "PASTE_NO_BORDERS") else [area for merge in sheet.items["merges"] if within(area := self.book.area(merge)[1], box)]
        if turned:
            cells = {(column, row): cell for (row, column), cell in cells.items()}
            height, width = width, height
        down, right = ((size // one if size % one == 0 else 1) for size, one in ((to[2] - to[0], height), (to[3] - to[1], width)))
        whole_box = (to[0], to[1], to[0] + down * height, to[1] + right * width)
        self.grow(target, whole_box[2], whole_box[3])
        if merges or any(meet(self.book.area(merge)[1], whole_box) for merge in target.items["merges"]) and kind in (None, "PASTE_NORMAL", "PASTE_FORMAT", "PASTE_NO_BORDERS"):
            self.clear_merges(target, whole_box)
        for step in range(down * right):
            top, left = to[0] + step // right * height, to[1] + step % right * width
            for area in merges:
                area = tuple(at - box[index % 2] for index, at in enumerate(area))
                area = (area[1], area[0], area[3], area[2]) if turned else area
                self.add_merge(target, (top + area[0], left + area[1], top + area[2], left + area[3]))
            for (row, column), fields in cells.items():
                self.paste(target, (top + row, left + column), fields)

    def cutPaste(self, given: dict) -> None:
        sheet, box = self.area(given, "source")
        self.need(given, "destination")
        target, top, left = self.book.place(given["destination"])
        down, right = top - box[0], left - box[1]
        kind = given.get("pasteType")
        cells = self.copied(kind, sheet, box)
        to = (top, left, box[2] + down, box[3] + right)
        self.grow(target, to[2], to[3])
        merges = [area for merge in sheet.items["merges"] if within(area := self.book.area(merge)[1], box)]
        self.clear_merges(sheet, box)
        self.clear_merges(target, to)
        for place in places_in(box):
            sheet.cells.pop(place, None)
        for (row, column), fields in cells.items():
            if fields.get("userEnteredFormat") is None and "userEnteredFormat" in fields:
                fields = fields | {"userEnteredFormat": {}}
            self.paste(target, (top + row, left + column), fields)
        for area in merges:
            self.add_merge(target, (area[0] + down, area[1] + right, area[2] + down, area[3] + right))

        for named in self.book.names:
            held, area = self.book.area(named["range"])
            if held is sheet and within(area, box):
                named["range"] = grid_range(target, (area[0] + down, area[1] + right, area[2] + down, area[3] + right))

    def pasteData(self, given: dict) -> None:
        self.need(given, "coordinate", "data")
        if given.get("html"):
            raise bad("pasting HTML is not supported by this connector: use a delimiter")
        if given.get("type", "PASTE_NORMAL") not in ("PASTE_NORMAL", "PASTE_VALUES", "PASTE_FORMULA", "PASTE_NO_BORDERS") or len(given.get("delimiter", "")) != 1 or given["delimiter"] in '\r\n"':
            raise bad("it needs a delimiter of one character, and a type that pastes values")
        sheet, top, left = self.book.place(given["coordinate"])
        for row, values in enumerate(csv_rows(given["data"], given["delimiter"])):
            self.grow(sheet, top + row + 1, left + len(values))
            for column, value in enumerate(values):
                sheet.type((top + row, left + column), value)

    def textToColumns(self, given: dict) -> None:
        sheet, box = self.area(given, "source")
        kind = given.get("delimiterType")
        delimiter = given.get("delimiter") if kind == "CUSTOM" else DELIMITERS.get(kind)
        if box[3] - box[1] != 1 or not delimiter:
            raise bad("it needs a source of one column and a delimiterType with its delimiter; AUTODETECT is not supported by this connector")
        for row in range(box[0], box[2]):
            value = sheet.cells.get((row, box[1]), {}).get("userEnteredValue", {}).get("stringValue", "")
            if delimiter in value:
                pieces = value.split(delimiter)
                self.grow(sheet, 0, box[1] + len(pieces))
                for column, piece in enumerate(pieces, box[1]):
                    sheet.type((row, column), piece.strip())

    def trimWhitespace(self, given: dict) -> dict:
        sheet, box = self.area(given)
        count = 0
        for place in sheet.filled():
            value = sheet.cells[place]["userEnteredValue"].get("stringValue")
            if value is not None and box[0] <= place[0] < box[2] and box[1] <= place[1] < box[3] and (after := " ".join(value.split())) != value:
                sheet.enter(place, {"stringValue": after} if after else None)
                count += 1
        return {"cellsChangedCount": count} if count else {}

    def deleteDuplicates(self, given: dict) -> dict:
        sheet, box = self.area(given)
        columns = set()
        for at in range(len(given.get("comparisonColumns", []))):
            other, dimension, start, end = self.lines({"range": given["comparisonColumns"][at]})
            if other is not sheet or dimension != "COLUMNS" or start < box[1] or end > box[3]:
                raise bad("the comparisonColumns must be columns of the range")
            columns |= set(range(start, end))
        seen, kept = set(), []
        for row in range(box[0], box[2]):
            values = [sheet.value(row, column) for column in sorted(columns or range(box[1], box[3]))]
            key = tuple((type(value) is bool, value.lower() if isinstance(value, str) else value) for value in values)
            if key not in seen:
                kept.append(row)
            seen.add(key)
        self.permute(sheet, box, kept)
        # The empty rows under the data are the same too, and taking them away is no change.
        count = box[2] - box[0] - len(kept) - sum(all(sheet.value(row, column) is None for column in range(box[1], box[3])) for row in range(box[0], box[2]) if row not in kept)
        return {"duplicatesRemovedCount": count} if count else {}

    def sortRange(self, given: dict) -> None:
        sheet, box = self.area(given)
        keys = []
        for spec in given.get("sortSpecs", []):
            column = spec.get("dimensionIndex", 0)
            if spec.keys() - {"dimensionIndex", "sortOrder"} or not box[1] <= column < box[3]:
                raise bad("a sortSpec takes a dimensionIndex, a column of the range, and a sortOrder: sorting by color is not supported by this connector")
            keys.append(([sheet.value(row, column) for row in range(box[0], box[2])], spec.get("sortOrder") != "DESCENDING"))
        if not keys:
            raise bad("sortSpecs is required")
        self.permute(sheet, box, [box[0] + at for at in arranged(keys[0][0], keys)])

    # Rows, columns and ranges.

    def shift(self, sheet: Sheet, dimension: str, start: int, count: int, band: tuple[int, int]) -> None:
        """Puts empty cells in at ``start``, in a band of the other dimension."""
        limit = sheet.rows if dimension == "ROWS" else sheet.columns
        self.book.reshape(sheet, dimension, Move(limit, start, count, "add"), band)

    def insertDimension(self, given: dict) -> None:
        self.need(given, "range")
        span = given["range"]
        dimension, sheet = self.dimension(span.get("dimension")), self.book.sheet(span.get("sheetId", 0))
        rows, before = dimension == "ROWS", given.get("inheritFromBefore", False)
        limit = sheet.rows if rows else sheet.columns
        start, end = span.get("startIndex", 0), span.get("endIndex", 0)
        if not 0 <= start < end or start > limit - (not before) or before and start == 0:
            raise bad(f"the range from {start} to {end} is not where {dimension.lower()} can be inserted: the sheet has {limit}, and inheritFromBefore needs a startIndex above 0")
        count = end - start
        if limit + count > 20_000_000:
            raise bad("This action would increase the number of cells in the workbook above the limit of 20000000 cells.")
        self.book.reshape(sheet, dimension, Move(limit + count, start, count, "add"))
        model = start - 1 if before else end
        # The new cells look like those beside them.
        looks = {place: {key: cell[key] for key in ("userEnteredFormat", "dataValidation") if key in cell} for place, cell in sheet.cells.items() if place[0 if rows else 1] == model}
        line = {key: item for key, item in sheet.lines[dimension].get(model, {}).items() if key != "hiddenByUser"}
        for at in range(start, end):
            if line:
                sheet.lines[dimension][at] = copy.deepcopy(line)
            for (row, column), look in looks.items():
                if look:
                    sheet.cells[(at, column) if rows else (row, at)] = copy.deepcopy(look)

    def deleteDimension(self, given: dict) -> None:
        sheet, dimension, start, end = self.lines(given)
        limit = sheet.rows if dimension == "ROWS" else sheet.columns
        if end - start == limit:
            raise bad(f"You can't delete all the {dimension.lower()} on the sheet.")
        self.book.reshape(sheet, dimension, Move(limit - end + start, start, end - start, "remove"))

    def moveDimension(self, given: dict) -> None:
        sheet, dimension, start, end = self.lines(given, "source")
        limit, to = sheet.rows if dimension == "ROWS" else sheet.columns, given.get("destinationIndex", 0)
        if not 0 <= to <= limit:
            raise bad(f"destinationIndex {to} is not in the sheet, which has {limit} {dimension.lower()}")
        if not start <= to <= end:
            self.book.reshape(sheet, dimension, Move(limit, start, end - start, "move", to))

    def appendDimension(self, given: dict) -> None:
        sheet, dimension, length = self.book.sheet(given.get("sheetId", 0)), self.dimension(given.get("dimension")), given.get("length", 0)
        if length < 1:
            raise bad("length must be at least 1")
        self.grow(sheet, sheet.rows + length if dimension == "ROWS" else 0, sheet.columns + length if dimension == "COLUMNS" else 0)

    def insertRange(self, given: dict) -> None:
        sheet, box = self.area(given)
        rows = self.dimension(given.get("shiftDimension")) == "ROWS"
        self.shift(sheet, given["shiftDimension"], box[0 if rows else 1], box[2] - box[0] if rows else box[3] - box[1], (box[1], box[3]) if rows else (box[0], box[2]))

    def deleteRange(self, given: dict) -> None:
        sheet, box = self.area(given)
        rows = self.dimension(given.get("shiftDimension")) == "ROWS"
        start, count = box[0 if rows else 1], box[2] - box[0] if rows else box[3] - box[1]
        self.book.reshape(sheet, given["shiftDimension"], Move(sheet.rows if rows else sheet.columns, start, count, "remove"), (box[1], box[3]) if rows else (box[0], box[2]))

    def updateDimensionProperties(self, given: dict) -> None:
        sheet, dimension, start, end = self.lines(given)
        paths = [("pixelSize",), ("hiddenByUser",)] if given.get("fields") == "*" else self.paths(given, "DimensionProperties")
        if odd := [path[0] for path in paths if path[0] not in ("pixelSize", "hiddenByUser")]:
            raise bad(f"the field {odd[0]} is not supported by this connector: it writes pixelSize and hiddenByUser")
        properties = given.get("properties", {})
        if properties.get("pixelSize", 1) < 0:
            raise bad("pixelSize must not be negative")
        for at in range(start, end):
            line = sheet.lines[dimension].setdefault(at, {})
            self.assign(line, {key: value for key, value in properties.items() if value}, paths)

    # Sheets, and the file.

    def new_title(self, wanted: str | None, named: str = "Sheet") -> str:
        titles = {sheet.title.lower() for sheet in self.book.sheets}
        if wanted:
            if wanted.lower() in titles:
                raise bad(f'A sheet with the name "{wanted}" already exists. Please enter another name.')
            return wanted
        if named != "Sheet":
            return next(title for at in range(1, HUGE) if (title := named if at == 1 else f"{named} {at}").lower() not in titles)
        return next(title for at in range(len(titles) + 1, HUGE) if (title := f"Sheet{at}").lower() not in titles)

    def new_sheet_id(self, given: int | None) -> int:
        used = {sheet.id for sheet in self.book.sheets}
        if given is not None and (given in used or given < 0):
            raise bad(f"A sheet with id {given} already exists, or the id is negative")
        return self.fresh(used, int) if given is None else given

    def addSheet(self, given: dict) -> dict:
        properties = given.get("properties", {})
        sheet = Sheet(self.new_sheet_id(properties.get("sheetId")), self.new_title(properties.get("title")))
        at = properties.get("index", len(self.book.sheets))
        if not 0 <= at <= len(self.book.sheets):
            raise bad(f"index {at} is not in the list of sheets")
        self.book.sheets.insert(at, sheet)
        self.set_properties(sheet, properties, [(key,) for key in properties if key not in ("sheetId", "title", "index")])
        return {"properties": self.app.properties(self.book, sheet)}

    def set_properties(self, sheet: Sheet, properties: dict, paths: list) -> None:
        if properties.get("sheetType", "GRID") != "GRID" or "dataSourceSheetProperties" in properties:
            raise bad("a sheet of another type than GRID is not supported by this connector")
        now = {"rowCount": sheet.rows, "columnCount": sheet.columns} | {key: sheet.settings[key] for key in GRID if key in sheet.settings}
        whole_now = {key: value for key, value in sheet.settings.items() if key not in GRID} | {"gridProperties": now}
        self.assign(whole_now, properties, [path for path in paths if path[0] not in ("sheetType", "dataSourceSheetProperties")])
        grid = whole_now.pop("gridProperties", {})
        rows, columns = grid.pop("rowCount", sheet.rows), grid.pop("columnCount", sheet.columns)
        if rows < 1 or columns < 1:
            raise bad("rowCount and columnCount must be at least 1")
        for dimension, size, limit in (("ROWS", rows, sheet.rows), ("COLUMNS", columns, sheet.columns)):
            if size < limit:
                self.book.reshape(sheet, dimension, Move(size, size, limit - size, "remove"))
        sheet.rows, sheet.columns = rows, columns
        sheet.settings = {key: value for key, value in (whole_now | grid).items() if value and key in SETTINGS}

    def updateSheetProperties(self, given: dict) -> None:
        properties = given.get("properties", {})
        sheet = self.book.sheet(properties.get("sheetId", 0))
        paths = self.paths(given, "SheetProperties")
        if paths == [("*",)]:
            paths = [(key,) for key in ("title", "index", "hidden", "rightToLeft", "tabColorStyle", "gridProperties")]
        if ("title",) in paths:
            title = properties.get("title", "")
            if not title or (other := self.book.titled(title)) and other is not sheet:
                raise bad(f'A sheet with the name "{title}" already exists, or the name is empty. Please enter another name.')
            sheet.title = title
        if ("index",) in paths:
            to, now = properties.get("index", 0 if given["fields"] != "*" else len(self.book.sheets)), self.book.sheets.index(sheet)
            if not 0 <= to <= len(self.book.sheets):
                raise bad(f"index {to} is not in the list of sheets")
            self.book.sheets.insert(to, sheet)
            del self.book.sheets[now + (to <= now)]
        self.set_properties(sheet, properties, [path for path in paths if path[0] not in ("sheetId", "title", "index")])

    def deleteSheet(self, given: dict) -> None:
        sheet = self.book.sheet(given.get("sheetId", 0))
        if not any(other is not sheet and not other.settings.get("hidden") for other in self.book.sheets):
            raise bad("You can't remove all the visible sheets in a document.")
        self.book.reshape(sheet, "ROWS", Move(0, 0, sheet.rows, "remove"))
        self.book.sheets.remove(sheet)

    def duplicated(self, sheet: Sheet, id: int, title: str) -> Sheet:
        """A sheet's copy, for this spreadsheet: its tables and protections get ids of their own, its comments stay behind."""

        def renamed(value):
            if isinstance(value, dict):
                return {key: id if key == "sheetId" and item == sheet.id else renamed(item) for key, item in value.items()}
            return [renamed(item) for item in value] if isinstance(value, list) else value

        made = copy.deepcopy(sheet)
        made.id, made.title, made.items, made.filter = id, title, renamed(made.items), renamed(made.filter)
        for name, (_, key) in ITEMS.items():
            for item in made.items[name]:
                item[key] = self.fresh({other[key] for one in self.book.sheets for other in one.items[name]}, type(item[key]))
        for table in made.items["tables"]:
            table["name"] = self.table_name(None, f"{table['name']}_{table['tableId']}")
        return made

    def duplicateSheet(self, given: dict) -> dict:
        self.need(given, "sourceSheetId")
        sheet, at = self.book.sheet(given["sourceSheetId"]), given.get("insertSheetIndex", 0)
        if not 0 <= at <= len(self.book.sheets):
            raise bad(f"insertSheetIndex {at} is not in the list of sheets")
        made = self.duplicated(sheet, self.new_sheet_id(given.get("newSheetId")), self.new_title(given.get("newSheetName"), f"Copy of {sheet.title}"))
        self.book.sheets.insert(at, made)
        return {"properties": self.app.properties(self.book, made)}

    def updateSpreadsheetProperties(self, given: dict) -> None:
        properties, paths = given.get("properties", {}), self.paths(given, "SpreadsheetProperties")
        fields = set(properties) if paths == [("*",)] else {path[0] for path in paths}
        if odd := fields - {"title", "timeZone", "locale"}:
            raise bad(f"changing a spreadsheet's {sorted(odd)[0]} is not supported by this connector: it changes title and timeZone")
        if "locale" in fields and properties.get("locale") != "en_US":
            raise bad("another locale than en_US is not supported by this connector")
        if "title" in fields:
            if not properties.get("title"):
                raise bad("title must not be empty")
            self.file["name"] = properties["title"]
        if "timeZone" in fields:
            self.book.zone = properties.get("timeZone", "")

    # Named ranges, filters and comments.

    def addNamedRange(self, given: dict) -> dict:
        named = given.get("namedRange", {})
        self.need(named, "name", "range")
        used = {other["namedRangeId"] for other in self.book.names}
        if named.get("namedRangeId") in used:
            raise bad(f"namedRangeId {named['namedRangeId']} already exists")
        made = named | {"namedRangeId": named.get("namedRangeId") or self.fresh(used, str)}
        self.book.names.append(made)
        self.book.check_name(made)
        self.book.area(made["range"])
        return {"namedRange": made}

    def name(self, id: str | None) -> dict:
        found = next((named for named in self.book.names if named["namedRangeId"] == id), None)
        if found is None:
            raise bad(f"No named range with id: {id}")
        return found

    def updateNamedRange(self, given: dict) -> None:
        changed = given.get("namedRange", {})
        named, paths = self.name(changed.get("namedRangeId")), self.paths(given, "NamedRange")
        self.assign(named, changed, paths)
        self.need(named, "name", "range", "namedRangeId")
        self.book.check_name(named)

    def deleteNamedRange(self, given: dict) -> None:
        self.book.names.remove(self.name(given.get("namedRangeId")))

    def filter(self, given: dict) -> dict:
        """A filter with its criteria as filterSpecs."""
        if "criteria" in given:
            if "filterSpecs" in given or not all(key.isdecimal() for key in given["criteria"]):
                raise bad("a filter takes one of criteria, by column index, and filterSpecs")
            given = {key: item for key, item in given.items() if key != "criteria"} | {"filterSpecs": [{"columnIndex": int(key), "filterCriteria": item} for key, item in given["criteria"].items()]}
        check_filter(given.get("filterSpecs", []))
        _, box = self.area(given)
        if any(not box[1] <= spec["columnIndex"] < box[3] for spec in given.get("filterSpecs", [])):
            raise bad("a filterSpec's columnIndex must be a column of the range, counted from the sheet's first")
        return given

    def setBasicFilter(self, given: dict) -> None:
        self.need(given, "filter")
        made = self.filter(given["filter"])
        if made.keys() - {"range", "filterSpecs"}:
            raise bad("a filter with more than a range, and filterSpecs or criteria, is not supported by this connector: to sort, use sortRange")
        self.area(made)[0].filter = made

    def clearBasicFilter(self, given: dict) -> None:
        self.book.sheet(given.get("sheetId", 0)).filter = None

    def insertComment(self, given: dict) -> dict:
        self.need(given, "coordinate")
        if not given.get("content"):
            raise bad("content is required")
        sheet, row, column = self.book.place(given["coordinate"])
        post = self.post(given["content"], assignee=given.get("assigneeEmailAddress"))
        quote = sheet.shown(row, column)
        made = {"id": self.thread_id(), "cell": {"sheetId": sheet.id, "rowIndex": row, "columnIndex": column}} | ({"quote": quote} if quote else {}) | {"posts": [post]}
        self.book.comments.append(made)
        return {"commentThread": shown_thread(made, self.app.state)}

    # Protection and validation.

    def editors(self, item: dict) -> dict:
        """A protection's fields, as Sheets keeps them: who made it and the file's owner may always edit."""
        if item.get("warningOnly"):
            if item.get("editors"):
                raise bad("Editors are not supported with warningOnly protection")
            return item
        owners = [permission["emailAddress"] for permission in self.file["permissions"] if permission["role"] == "owner"]
        given = item.get("editors", {})
        return item | {"editors": given | {"users": sorted({*given.get("users", []), *owners, self.me})}}

    def addProtectedRange(self, given: dict) -> dict:
        made = {key: value for key, value in given.get("protectedRange", {}).items() if key != "requestingUserCanEdit"}
        reply = self.add("protectedRanges", self.editors(made), self.area(made)[0])
        return {"protectedRange": reply["protectedRange"] | {"requestingUserCanEdit": True}}

    def updateProtectedRange(self, given: dict) -> None:
        item = self.update("protectedRanges", given, "ProtectedRange")
        item.pop("requestingUserCanEdit", None)
        item |= self.editors(item)

    def deleteProtectedRange(self, given: dict) -> None:
        self.remove("protectedRanges", given.get("protectedRangeId"))

    def setDataValidation(self, given: dict) -> None:
        sheet, box = self.area(given)
        rule = given.get("rule")
        if rule is not None:
            check_condition(rule.get("condition", {}), RULES)
        for place in places_in(box):
            if rule is not None or place in sheet.cells:
                self.paste(sheet, place, {"dataValidation": rule})

    # Tables, conditional formats and merges.

    def table_name(self, wanted: str | None, made: str) -> str:
        used = {table["name"].lower() for sheet in self.book.sheets for table in sheet.items["tables"]}
        if wanted and wanted.lower() in used:
            raise bad(f"A table with the name {wanted!r} already exists")
        return wanted or made

    def check_table(self, sheet: Sheet, table: dict) -> dict:
        _, box = self.area(table)
        table["range"] = grid_range(sheet, box)
        if any(other is not table and other.get("tableId") != table.get("tableId") and meet(box, self.book.area(other["range"])[1]) for other in sheet.items["tables"]):
            raise bad("the table's range meets another table")
        given = {column.get("columnIndex", 0): column for column in table.get("columnProperties", [])}
        if any(not 0 <= at < box[3] - box[1] for at in given) or box[2] - box[0] < 2:
            raise bad("a table needs a row under its header, and columnProperties of its own columns")
        columns = []
        for at in range(box[3] - box[1]):
            held = given.get(at, {})
            name = held.get("columnName") or sheet.shown(box[0], box[1] + at) or f"Column {at + 1}"
            # A column's name is the text of its header.
            if sheet.shown(box[0], box[1] + at) != name:
                sheet.enter((box[0], box[1] + at), {"stringValue": name})
            columns.append({"columnIndex": at, "columnName": name} | {key: value for key, value in held.items() if key not in ("columnIndex", "columnName")})
        table["columnProperties"] = columns
        return table

    def addTable(self, given: dict) -> dict:
        table = dict(given.get("table", {}))
        sheet, _ = self.area(table)
        count = sum(len(other.items["tables"]) for other in self.book.sheets)
        table["name"] = self.table_name(table.get("name"), f"Table{count + 1}")
        return self.add("tables", self.check_table(sheet, table), sheet)

    def updateTable(self, given: dict) -> None:
        changed = given.get("table", {})
        if "name" in changed and changed["name"].lower() != self.item("tables", changed.get("tableId"))[1]["name"].lower():
            self.table_name(changed["name"], "")
        table = self.update("tables", given, "Table")
        self.need(table, "name")
        self.check_table(self.area(table)[0], table)

    def deleteTable(self, given: dict) -> None:
        # guides/tables: with its contents.
        sheet, table = self.item("tables", given.get("tableId"))
        for place in places_in(self.area(table)[1]):
            sheet.cells.pop(place, None)
        sheet.items["tables"].remove(table)

    def addConditionalFormatRule(self, given: dict) -> None:
        held, at = self.book.check_rule(given.get("rule", {})).items["conditionalFormats"], given.get("index", 0)
        if not 0 <= at <= len(held):
            raise bad(f"index {at} is not in the list of rules")
        held.insert(at, given["rule"])

    def rules(self, given: dict, *fields: str) -> list:
        held = self.book.sheet(given.get("sheetId", 0)).items["conditionalFormats"]
        for field in ("index", *fields):
            if not 0 <= given.get(field, 0) < len(held):
                raise bad(f"No conditional format on sheet: {given.get('sheetId', 0)} at index: {given.get(field, 0)}")
        return held

    def updateConditionalFormatRule(self, given: dict) -> dict:
        if ("rule" in given) == ("newIndex" in given):
            raise bad("it needs one of rule and newIndex")
        at = given.get("index", 0)
        if "rule" in given:
            sheet = self.book.check_rule(given["rule"])
            held = self.rules({"sheetId": sheet.id} | given)
            before, held[at] = held[at], given["rule"]
            return {"oldRule": before, "newRule": held[at], "newIndex": at}
        held = self.rules(given, "newIndex")
        held.insert(given["newIndex"], held.pop(at))
        return {"newRule": held[given["newIndex"]], "newIndex": given["newIndex"], "oldIndex": at}

    def deleteConditionalFormatRule(self, given: dict) -> dict:
        return {"rule": self.rules(given).pop(given.get("index", 0))}

    def mergeCells(self, given: dict) -> None:
        sheet, box = self.area(given)
        self.clear_merges(sheet, box)
        kind = given.get("mergeType", "MERGE_ALL")
        if kind == "MERGE_ALL":
            self.add_merge(sheet, box)
        for row in range(box[0], box[2]) if kind == "MERGE_ROWS" else ():
            self.add_merge(sheet, (row, box[1], row + 1, box[3]))
        for column in range(box[1], box[3]) if kind == "MERGE_COLUMNS" else ():
            self.add_merge(sheet, (box[0], column, box[2], column + 1))

    def unmergeCells(self, given: dict) -> None:
        self.clear_merges(*self.area(given))


class GoogleSheets(App):
    def check_state(self) -> None:
        if "google-drive" not in self.apps:
            raise ValueError("a spreadsheet is a file of Drive: the case must give google-drive the same data file")
        self.drive = self.apps["google-drive"]
        # A CSV text Drive wrote for a spreadsheet that the app cannot read is Drive's error, once the run has begun.
        first = not hasattr(self, "known")
        known, self.known = getattr(self, "known", set()), {file.get("content", "") for file in self.state["files"] if isinstance(file.get("content", ""), str)}
        for file in self.state["files"]:
            content = file.get("content", "")
            if file["mimeType"] != SHEET or isinstance(content, str) and content in known:
                continue
            try:
                book = Book(content)
                book.check(self.state)
                kept = content if isinstance(content, str) else book.written()
            except ToolError as error:
                if not first and isinstance(content, str):
                    raise
                raise ValueError(f"the spreadsheet {file['id']}: {str(error).removeprefix('INVALID_ARGUMENT: ')}") from None
            if not same(kept, content):
                raise ValueError(f"the spreadsheet {file['id']}: {difference(content, kept, 'content')}")

    # What Drive asks of the app that edits its spreadsheets.

    def text(self, content: str | dict) -> str:
        """The CSV Drive exports: the first sheet, as it is shown. A text is a CSV already."""
        if isinstance(content, str):
            return content
        book, out = Book(content), io.StringIO()
        csv.writer(out).writerows(self.grid(book.sheets[0], (0, 0, book.sheets[0].rows, book.sheets[0].columns), True))
        return out.getvalue().removesuffix("\r\n")

    def replaced(self, content: dict, text: str) -> dict:
        """The content once Drive writes a CSV over it: one sheet, with the comments of the cells it has."""
        before, book = Book(content), Book(text)
        book.zone, first = before.zone, book.sheets[0]
        book.comments = [comment | {"cell": comment["cell"] | {"sheetId": 0}} for comment in before.comments if comment["cell"].get("rowIndex", 0) < first.rows and comment["cell"].get("columnIndex", 0) < first.columns]
        book.check(self.state)
        return book.written()

    def copied(self, content: dict, comments: bool) -> dict:
        """The content of a copy, with the comments or without."""
        return {key: value for key, value in content.items() if comments or key != "comments"}

    def open(self, id: str, role: str) -> tuple[dict, Book]:
        file = self.drive.opened(id, SHEET, role)
        return file, Book(copy.deepcopy(file.get("content", "")))

    def save(self, file: dict, book: Book, tool: str) -> None:
        book.name_columns()
        book.check(self.state)
        self.drive.edited(file, tool)
        file["content"] = book.written()
        file.pop("size", None)

    # What the tools answer.

    def grid(self, sheet: Sheet, box: tuple, even: bool = False) -> list[list[str]]:
        """What the cells of a box show, without the empty last rows and columns. ``even``: every row as long."""
        last = max((row for row, _ in sheet.cells), default=-1) + 1
        rows = [[sheet.shown(row, column) for column in range(box[1], box[3])] for row in range(box[0], min(box[2], last))]
        for row in rows:
            while row and row[-1] == "":
                row.pop()
        while rows and not rows[-1]:
            rows.pop()
        width = max(map(len, rows), default=0)
        return [row + [""] * (width - len(row)) for row in rows] if even else rows

    def properties(self, book: Book, sheet: Sheet) -> dict:
        settings = sheet.settings
        out = {"sheetId": sheet.id, "title": sheet.title, "index": book.sheets.index(sheet), "sheetType": "GRID"}
        out["gridProperties"] = {"rowCount": sheet.rows, "columnCount": sheet.columns} | {key: settings[key] for key in GRID if key in settings}
        return out | {key: value for key, value in settings.items() if key not in GRID}

    def cell(self, sheet: Sheet, row: int, column: int) -> dict:
        """A CellData, as the API answers it."""
        cell, value = sheet.cells.get((row, column), {}), sheet.value(row, column)
        out = {"userEnteredValue": cell["userEnteredValue"]} if "userEnteredValue" in cell else {}
        if value is not None:
            out["effectiveValue"] = cell["userEnteredValue"]
            out["formattedValue"] = sheet.shown(row, column)
        if own := sheet.form(row, column):
            out["userEnteredFormat"] = own
        if own or value is not None:
            side = "RIGHT" if is_number(value) else "CENTER" if isinstance(value, bool) else "LEFT"
            out["effectiveFormat"] = merged(DEFAULT | {"horizontalAlignment": side, "hyperlinkDisplayType": "PLAIN_TEXT"}, own or {})
        link = own.get("textFormat", {}).get("link", {}).get("uri") if own else None
        return out | ({"hyperlink": link} if link else {}) | {key: cell[key] for key in ("note", "dataValidation", "textFormatRuns") if key in cell}

    def data(self, book: Book, sheet: Sheet, box: tuple) -> dict:
        """A GridData: a box's cells, its last empty ones left out, and its rows and columns."""
        rows = {}
        for place in sheet.cells:
            if box[0] <= place[0] < box[2] and box[1] <= place[1] < box[3]:
                rows[place[0]] = max(rows.get(place[0], 0), place[1] + 1)
        values = [[self.cell(sheet, row, column) for column in range(box[1], rows.get(row, 0))] for row in range(box[0], max(rows, default=-1) + 1)]
        hidden = hidden_rows(book, sheet, self.today)

        def lines(dimension: str, start: int, end: int) -> list[dict]:
            held = sheet.lines[dimension]
            return [
                {"pixelSize": SIZES[dimension]} | {key: value for key, value in held.get(at, {}).items() if key != "format"} | ({"hiddenByFilter": True} if dimension == "ROWS" and at in hidden else {})
                for at in range(start, end)
            ]

        out = {key: value for key, value in (("startRow", box[0]), ("startColumn", box[1])) if value}
        out |= {"rowData": [{"values": row} if row else {} for row in values]} if values else {}
        return out | {"rowMetadata": lines("ROWS", box[0], box[2]), "columnMetadata": lines("COLUMNS", box[1], box[3])}

    def spreadsheet(self, file: dict, book: Book, areas: list[tuple[Sheet, tuple]] | None, grid: bool, comments: bool) -> dict:
        """The API's Spreadsheet, with only the sheets of ``areas`` when there are any."""
        sheets = []
        for sheet in book.sheets:
            boxes = [(0, 0, sheet.rows, sheet.columns)] if areas is None else [box for other, box in areas if other is sheet]
            if not boxes:
                continue
            out = {"properties": self.properties(book, sheet)}
            out |= {"data": [self.data(book, sheet, box) for box in boxes]} if grid else {}
            out |= {name: items for name in LISTS if (items := sheet.items[name])}
            if sheet.items["protectedRanges"]:
                mine = self.drive.may(file, "owner")
                out["protectedRanges"] = [
                    {key: value for key, value in item.items() if key != "editors" or can} | ({"requestingUserCanEdit": True} if can else {})
                    for item in sheet.items["protectedRanges"] for can in [mine or bool(item.get("warningOnly")) or self.state["user"] in item.get("editors", {}).get("users", [])]
                ]
            sheets.append(out | ({"basicFilter": sheet.filter} if sheet.filter else {}))
        form = DEFAULT | {"horizontalAlignment": "LEFT"}
        out = {"spreadsheetId": file["id"], "properties": {"title": file["name"], "locale": "en_US", "autoRecalc": "ON_CHANGE", "timeZone": book.zone, "defaultFormat": form}, "sheets": sheets}
        out |= {"namedRanges": book.names} if book.names else {}
        out["spreadsheetUrl"] = f"https://docs.google.com/spreadsheets/d/{file['id']}/edit"
        if comments and book.comments and self.drive.may(file, "commenter"):
            out["comments"] = [shown_thread(comment, self.state) for comment in book.comments]
        return both_colors(out)

    def answer(self, content: dict) -> dict:
        # Undocumented: what status holds.
        return {"content": content | {"status": "SUCCESS"}}

    # The tools.

    def get_values(self, spreadsheetId, range):
        _, book = self.open(spreadsheetId, "reader")
        sheet, box = book.reading(range)
        values = self.grid(sheet, box)
        return {"range": book.spelled(sheet, box)} | ({"values": values} if values else {})

    def get_spreadsheet(self, spreadsheetId, includeGridData=False, fields=None, commentsIncluded=False, ranges=None):
        file, book = self.open(spreadsheetId, "reader")
        areas = [book.reading(given) for given in ranges] if ranges else None
        if not fields:
            return {"content": self.spreadsheet(file, book, areas, includeGridData, commentsIncluded)}
        try:
            paths = field_paths(",".join(fields), "Spreadsheet", DEFS)
        except ValueError as error:
            raise bad(str(error)) from None
        # Naming fields decides alone whether the cells come (guides/field-masks).
        grid = any(path[0] in ("sheets", "*") and (len(path) == 1 or path[1] in ("data", "*")) for path in paths)
        return {"content": picked(self.spreadsheet(file, book, areas, grid, commentsIncluded or any(path[0] == "comments" for path in paths)), paths)}

    def update_values(self, spreadsheetId, range, values):
        file, book = self.open(spreadsheetId, "writer")
        sheet, wanted = book.locate(range)
        box = book.reading(range)[1]
        one = wanted[2:] == (wanted[0] + 1, wanted[1] + 1)
        top, left = box[:2]
        bottom, right = (sheet.rows, sheet.columns) if one else box[2:]
        for row, line in enumerate(values, top):
            for column, value in enumerate(line, left):
                if row >= bottom or column >= right:
                    if one:
                        book.inside(sheet, (row, column, row + 1, column + 1))
                    raise bad(f"Requested writing within range [{book.spelled(sheet, box)}], but tried writing to {f'row [{row + 1}]' if row >= bottom else f'column [{column_name(column)}]'}")
        updates = self.put(book, sheet, top, left, values)
        self.guarded("update_values", file, book)
        return self.answer({"spreadsheetId": spreadsheetId} | updates)

    def put(self, book: Book, sheet: Sheet, top: int, left: int, values: list[list]) -> dict:
        """Writes values from a cell on; the API's UpdateValuesResponse."""
        written = {(row, column): value for row, line in enumerate(values, top) for column, value in enumerate(line, left) if value is not None}
        for place, value in written.items():
            if isinstance(value, str):
                sheet.type(place, value)
            elif isinstance(value, int | float):
                sheet.enter(place, {"boolValue": value} if isinstance(value, bool) else {"numberValue": finite(value)})
            else:
                raise bad(f"Invalid values: a cell must be a boolean, a string or a number, not {json.dumps(value)}")
        height, width = max(len(values), 1), max([1, *map(len, values)])
        out = {"updatedRange": book.spelled(sheet, (top, left, top + height, left + width))}
        return out | ({"updatedRows": len({row for row, _ in written}), "updatedColumns": len({column for _, column in written}), "updatedCells": len(written)} if written else {})

    def guarded(self, tool: str, file: dict, book: Book) -> None:
        """Saves what a tool that writes values changed, unless it is protected."""
        before = Edits(self, Book(copy.deepcopy(file.get("content", ""))), file).protected()
        if before:
            Edits(self, book, file).check_protected(before)
        self.save(file, book, tool)

    def update_formulas(self, spreadsheetId, range, formulas):
        self.open(spreadsheetId, "writer")
        raise bad(NO_FORMULAS + " with update_values")

    def append_values(self, spreadsheetId, range, values):
        file, book = self.open(spreadsheetId, "writer")
        sheet, box = book.reading(range)
        tables = [table for table in regions(sheet.covered()) if meet(table, box)]
        table = max(tables, key=lambda one: (one[2], one[3])) if tables else None
        top, left = (table[2], table[1]) if table else box[:2]
        Edits(self, book, file).grow(sheet, top + len(values), left + max(map(len, values), default=0))
        updates = self.put(book, sheet, top, left, values)
        self.guarded("append_values", file, book)
        found = {"tableRange": book.spelled(sheet, table)} if table else {}
        return self.answer({"spreadsheetId": spreadsheetId} | found | {"updates": {"spreadsheetId": spreadsheetId} | updates})

    def batch_clear_values(self, spreadsheetId, ranges):
        file, book = self.open(spreadsheetId, "writer")
        areas = [book.reading(range) for range in ranges]
        for sheet, box in areas:
            for place in sheet.filled():
                if box[0] <= place[0] < box[2] and box[1] <= place[1] < box[3]:
                    sheet.enter(place, None)
        self.guarded("batch_clear_values", file, book)
        return self.answer({"spreadsheetId": spreadsheetId, "clearedRanges": [book.spelled(sheet, box) for sheet, box in areas]})

    def insert_dimension(self, spreadsheetId, sheetId, dimension, startIndex, endIndex, inheritFromBefore=False):
        request = {"insertDimension": {"range": {"sheetId": sheetId, "dimension": dimension, "startIndex": startIndex, "endIndex": endIndex}, "inheritFromBefore": inheritFromBefore}}
        return self.batch("insert_dimension", spreadsheetId, [request])

    def copy_sheet_to_another_spreadsheet(self, spreadsheetId, sheetId, destinationSpreadsheetId):
        _, source = self.open(spreadsheetId, "reader")
        file, book = self.open(destinationSpreadsheetId, "writer")
        edits, sheet = Edits(self, book, file), source.sheet(sheetId)
        made = edits.duplicated(sheet, edits.new_sheet_id(None), edits.new_title(None, f"Copy of {sheet.title}"))
        book.sheets.append(made)
        self.save(file, book, "copy_sheet_to_another_spreadsheet")
        return self.answer(both_colors(self.properties(book, made)))

    def update_spreadsheet(self, spreadsheetId, requests, writeControl=None):
        return self.batch("update_spreadsheet", spreadsheetId, requests, (writeControl or {}).get("requiredRevisionId"))

    def batch(self, tool: str, id: str, requests: list[dict], revision: str | None = None) -> dict:
        file, book = self.open(id, "writer")
        # Undocumented: where a caller gets a revision id. No answer gives one, so only a guess can be here.
        if revision is not None and revision != hashlib.sha256(json.dumps(file.get("content", "")).encode()).hexdigest():
            raise bad("The required revision ID does not match the latest revision of the spreadsheet")
        if not requests:
            raise bad("Must specify at least one request.")
        edits = Edits(self, book, file)
        replies = [edits.make(request, at) for at, request in enumerate(requests)]
        self.save(file, book, tool)
        commented = any(kind in THREADS for request in requests for kind in request)
        return self.answer({"spreadsheetId": id, "replies": replies} | ({"commentUpdateState": "ALL_SAVED"} if commented else {}))


def picked(value: Any, paths: list[tuple[str, ...]]) -> Any:
    """What of ``value`` the fields ``paths`` name hold, in every item of a list."""
    if isinstance(value, list):
        return [picked(item, paths) for item in value]
    if not isinstance(value, dict) or any(path in ((), ("*",)) for path in paths):
        return value
    return {key: picked(item, inner) for key, item in value.items() if (inner := [path[1:] for path in paths if path[0] in (key, "*")])}


def regions(filled: set[tuple[int, int]]) -> list[tuple[int, int, int, int]]:
    """The tables of a sheet: each box of cells with a value that nothing but empty cells is around."""
    boxes = [(row, column, row + 1, column + 1) for row, column in sorted(filled)]
    found: list[tuple] = []
    for box in boxes:
        while near := [other for other in found if meet((other[0] - 1, other[1] - 1, other[2] + 1, other[3] + 1), box)]:
            found = [other for other in found if other not in near]
            near.append(box)
            box = (min(one[0] for one in near), min(one[1] for one in near), max(one[2] for one in near), max(one[3] for one in near))
        found.append(box)
    return found
