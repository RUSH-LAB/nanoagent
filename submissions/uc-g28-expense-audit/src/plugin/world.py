"""Shared core of this plugin: the expense-report fixture schema and loader, and the date and minute
arithmetic the tools and the verifier both run.

Pure standard library (json, re, pathlib) and no clock, so the sandboxed verifier can run it too. It is
vendored byte-identical into src/plugin/ and verifier/ (a test checks the two copies). Dates are compared
as day numbers computed here: nothing uses datetime.
"""

import json
import re
from pathlib import Path

DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
LOCAL_STAMP = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})")
SCENARIO_ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
LINE_ID = re.compile(r"L\d{2}")
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

# A scenario file is exactly the report the get_expense_report tool returns: these keys, in this order.
REPORT_KEYS = (
    "scenario",
    "request_text",
    "report_id",
    "traveler",
    "destination",
    "departure_local",
    "return_local",
    "total_trip_minutes",
    "federal_combined_per_diem_cents",
    "lines",
)
TRAVELER_KEYS = ("traveler_id", "name", "campus")
LINE_KEYS = (
    "line_id",
    "date",
    "category",
    "amount_cents",
    "receipt_id",
    "incurred_for",
    "merchant",
    "airfare",
    "lodging",
)
AIRFARE_KEYS = ("cabin", "coach_fare_cents", "cabin_justification")
LODGING_KEYS = ("nights", "nightly_rate_cents", "taxes_and_fees_cents", "conference_hotel", "price_comparison_attached")
CATEGORIES = (
    "airfare",
    "lodging",
    "meal",
    "incidental",
    "local_transport",
    "registration",
    "host_gift",
    "miscellaneous",
)
INCURRED_FOR = ("business", "personal_leave_day", "companion", "personal_item")
CABINS = ("coach", "business", "first")
JUSTIFICATIONS = (
    "none",
    "only_service_offered",
    "coach_costlier_or_longer",
    "overnight_no_normal_rest",
    "disability_or_medical_need",
    "chancellor_written_authorization",
    "long_flight_duration",
    "traveler_preference",
)
MAX_LINES = 14  # keeps the tool output under about 1k tokens


def day_number(text):
    """Days from 1970-01-01 to the date YYYY-MM-DD; ValueError for anything but a real calendar date."""
    match = DATE.fullmatch(text) if isinstance(text, str) else None
    if match is None:
        raise ValueError(f"{text!r} is not a YYYY-MM-DD date")
    year, month, day = (int(part) for part in match.groups())
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    if not 1 <= month <= 12 or not 1 <= day <= MONTH_DAYS[month - 1] + (month == 2 and leap):
        raise ValueError(f"{text!r} is not a calendar date")
    shifted = year - (month <= 2)  # Howard Hinnant's days_from_civil
    era = shifted // 400
    year_of_era = shifted - era * 400
    day_of_year = (153 * ((month + 9) % 12) + 2) // 5 + day - 1
    return era * 146097 + year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year - 719468


def local_minutes(text):
    """Minutes since 1970-01-01T00:00 of a local stamp YYYY-MM-DDTHH:MM (one timezone, no DST change)."""
    match = LOCAL_STAMP.fullmatch(text) if isinstance(text, str) else None
    if match is None:
        raise ValueError(f"{text!r} is not a local stamp YYYY-MM-DDTHH:MM")
    date, hour, minute = match.groups()
    if int(hour) > 23 or int(minute) > 59:
        raise ValueError(f"{text!r} is not a time of day")
    return day_number(date) * 1440 + int(hour) * 60 + int(minute)


def scenario_path(data_dir, scenario_id):
    """scenarios/<id>.json under ``data_dir``; ValueError for an id that is not kebab-case (no path tricks)."""
    if not isinstance(scenario_id, str) or SCENARIO_ID.fullmatch(scenario_id) is None:
        raise ValueError(f"{scenario_id!r} is not a scenario id")
    return Path(data_dir) / "scenarios" / f"{scenario_id}.json"


def load_scenario(data_dir, scenario_id):
    """One scenario's report (never its expected answer), from scenarios/<id>.json under ``data_dir``;
    ValueError naming the id when no such scenario is bundled."""
    path = scenario_path(data_dir, scenario_id)
    if not path.is_file():
        raise ValueError(f"unknown scenario {scenario_id!r}: no bundled report")
    return json.loads(path.read_text(encoding="utf-8"))


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def line_problems(line, report):
    """Every way one line breaks the schema or the report's invariants."""
    lid = line.get("line_id") if isinstance(line, dict) else None
    if not isinstance(line, dict) or tuple(line) != LINE_KEYS:
        return [f"line {lid}: keys are not {list(LINE_KEYS)}"]
    problems = []
    if not isinstance(lid, str) or LINE_ID.fullmatch(lid) is None:
        problems.append(f"line {lid!r}: id is not L + two digits")
    if line["category"] not in CATEGORIES or line["incurred_for"] not in INCURRED_FOR:
        problems.append(f"line {lid}: unknown category or incurred_for")
    if not is_int(line["amount_cents"]) or line["amount_cents"] <= 0:
        problems.append(f"line {lid}: amount_cents is not a positive int")
    if line["receipt_id"] is not None and not (isinstance(line["receipt_id"], str) and line["receipt_id"]):
        problems.append(f"line {lid}: receipt_id is neither null nor an id")
    try:
        first, last = day_number(report["departure_local"][:10]), day_number(report["return_local"][:10])
        if not first <= day_number(line["date"]) <= last:
            problems.append(f"line {lid}: date {line['date']} is outside the trip")
    except (TypeError, ValueError) as error:
        problems.append(f"line {lid}: {error}")
    problems += airfare_problems(line) + lodging_problems(line, report)
    return problems


def airfare_problems(line):
    lid, air = line["line_id"], line["airfare"]
    if line["category"] != "airfare":
        return [] if air is None else [f"line {lid}: airfare detail on a {line['category']} line"]
    if not isinstance(air, dict) or tuple(air) != AIRFARE_KEYS:
        return [f"line {lid}: airfare detail keys are not {list(AIRFARE_KEYS)}"]
    if air["cabin"] not in CABINS or air["cabin_justification"] not in JUSTIFICATIONS or not is_int(air["coach_fare_cents"]):
        return [f"line {lid}: bad airfare detail"]
    if air["cabin"] == "coach" and (air["coach_fare_cents"] != line["amount_cents"] or air["cabin_justification"] != "none"):
        return [f"line {lid}: a coach ticket's coach fare is its amount and its justification is none"]
    if air["cabin"] != "coach" and not 0 < air["coach_fare_cents"] < line["amount_cents"]:
        return [f"line {lid}: a premium ticket's coach fare must be positive and below its amount"]
    return []


def lodging_problems(line, report):
    lid, stay = line["line_id"], line["lodging"]
    if line["category"] != "lodging":
        return [] if stay is None else [f"line {lid}: lodging detail on a {line['category']} line"]
    if not isinstance(stay, dict) or tuple(stay) != LODGING_KEYS:
        return [f"line {lid}: lodging detail keys are not {list(LODGING_KEYS)}"]
    numbers = (stay["nights"], stay["nightly_rate_cents"], stay["taxes_and_fees_cents"])
    if not all(is_int(value) for value in numbers) or stay["nights"] < 1 or stay["nightly_rate_cents"] <= 0:
        return [f"line {lid}: bad lodging numbers"]
    if not isinstance(stay["conference_hotel"], bool) or not isinstance(stay["price_comparison_attached"], bool):
        return [f"line {lid}: lodging flags are not booleans"]
    if line["amount_cents"] != stay["nights"] * stay["nightly_rate_cents"] + stay["taxes_and_fees_cents"]:
        return [f"line {lid}: amount is not nights x rate + taxes and fees"]
    last_night = day_number(line["date"]) + stay["nights"] - 1
    if last_night >= day_number(report["return_local"][:10]):
        return [f"line {lid}: a night falls on or after the return date"]
    return []


def schema_problems(report):
    """Every way a loaded scenario breaks REPORT_KEYS or the report's invariants (empty when it is sound)."""
    if not isinstance(report, dict) or tuple(report) != REPORT_KEYS:
        return [f"report keys are not {list(REPORT_KEYS)}"]
    problems = []
    if not isinstance(report["traveler"], dict) or tuple(report["traveler"]) != TRAVELER_KEYS:
        problems.append(f"traveler keys are not {list(TRAVELER_KEYS)}")
    try:
        span = local_minutes(report["return_local"]) - local_minutes(report["departure_local"])
        if span != report["total_trip_minutes"] or span <= 0:
            problems.append(f"total_trip_minutes {report['total_trip_minutes']} is not return - departure = {span}")
    except (TypeError, ValueError) as error:
        problems.append(str(error))
    if not is_int(report["federal_combined_per_diem_cents"]) or report["federal_combined_per_diem_cents"] <= 0:
        problems.append("federal_combined_per_diem_cents is not a positive int")
    lines = report["lines"]
    if not isinstance(lines, list) or not 1 <= len(lines) <= MAX_LINES:
        return problems + [f"lines is not a list of 1 to {MAX_LINES} lines"]
    for line in lines:
        problems += line_problems(line, report)
    ids = [line.get("line_id") if isinstance(line, dict) else None for line in lines]
    if not all(isinstance(lid, str) for lid in ids) or ids != sorted(set(ids)):
        problems.append("line ids are not unique and ascending")
    return problems
