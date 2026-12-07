"""The plugin's world: the bundled fixtures (airports, FY27 per diem rows, the dated City Pair snapshot,
scenarios), the cabin ladder, date arithmetic, and the City Pair lookup that the tool and the verifier
both run.

Pure standard library (json, re, pathlib) and no clock, so the sandboxed verifier can run it too. It is
vendored byte-identical into src/plugin/ and verifier/ (a test checks the two copies). The date helpers
are copied from the travel plugins' shared core.
"""

import json
import re
from pathlib import Path

# The cabin ladder, lowest first.
CABINS = ("economy", "premium_economy", "business", "first")
DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
CSV_DATE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
LOCAL_STAMP = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})")
IATA = re.compile(r"[A-Z]{3}")
DOLLARS = re.compile(r"\d+")
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

AIRPORT_KEYS = ("code", "city_code", "city", "country", "conus")
PER_DIEM_KEYS = ("location_id", "location", "state_or_country", "fiscal_year", "meals_usd", "oconus", "source")


def cabin_rank(cabin):
    """The cabin's place on the ladder: economy 0 ... first 3."""
    return CABINS.index(cabin)


def lower_cabin(first, second):
    """The lower of two cabins on the ladder."""
    return first if cabin_rank(first) <= cabin_rank(second) else second


def day_number(text):
    """Days from 1970-01-01 to the date YYYY-MM-DD; ValueError for anything but a real calendar date."""
    match = DATE.fullmatch(text)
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


def stamp_minutes(text):
    """Minutes since 1970-01-01T00:00 of a wall-clock stamp YYYY-MM-DDTHH:MM (an optional trailing Z is
    accepted for UTC stamps); no timezone arithmetic."""
    match = LOCAL_STAMP.fullmatch(text.removesuffix("Z"))
    if match is None:
        raise ValueError(f"{text!r} is not a stamp YYYY-MM-DDTHH:MM")
    date, hour, minute = match.groups()
    if int(hour) > 23 or int(minute) > 59:
        raise ValueError(f"{text!r} is not a time of day")
    return day_number(date) * 1440 + int(hour) * 60 + int(minute)


def iso_date(csv_date):
    """GSA's MM/DD/YYYY as YYYY-MM-DD, checked to be a calendar date."""
    match = CSV_DATE.fullmatch(csv_date)
    if match is None:
        raise ValueError(f"{csv_date!r} is not an MM/DD/YYYY date")
    month, day, year = match.groups()
    text = f"{year}-{month}-{day}"
    day_number(text)
    return text


def fare_cents(csv_dollars):
    """A CSV fare column (whole US dollars, "0" when no such fare is awarded) as int cents, or None."""
    if DOLLARS.fullmatch(csv_dollars) is None:
        raise ValueError(f"{csv_dollars!r} is not a whole-dollar fare")
    dollars = int(csv_dollars)
    return None if dollars == 0 else dollars * 100


def route_key(first, second):
    """The City Pair route key: the two codes in alphabetical order, joined by '-'. Fares are one-way and
    valid in either direction, so A-B and B-A share one key."""
    for code in (first, second):
        if not IATA.fullmatch(code):
            raise ValueError(f"{code!r} is not a three-letter code in capitals")
    if first == second:
        raise ValueError(f"a city pair joins two different codes, not {first} twice")
    return "-".join(sorted((first, second)))


def load_world(data_dir):
    """The fixtures under ``data_dir``: airports and per diem rows by id, the City Pair rows by route key."""
    data = Path(data_dir)
    snapshot = json.loads((data / "city_pairs.json").read_text(encoding="utf-8"))
    pairs = {}
    for row in snapshot["rows"]:
        key = route_key(row["ORIGIN_AIRPORT_ABBREV"], row["DESTINATION_AIRPORT_ABBREV"])
        pairs.setdefault(key, []).append(row)
    airports = json.loads((data / "airports.json").read_text(encoding="utf-8"))
    per_diem = json.loads((data / "per_diem.json").read_text(encoding="utf-8"))
    return {
        "airports": {record["code"]: record for record in airports},
        "per_diem": {record["location_id"]: record for record in per_diem},
        "city_pairs": pairs,
        "snapshot": snapshot,
    }


def load_scenario(data_dir, scenario_id):
    """One scenario's facts (never its expected answer), from scenarios/<id>.json under ``data_dir``."""
    return json.loads((Path(data_dir) / "scenarios" / f"{scenario_id}.json").read_text(encoding="utf-8"))


def schema_problems(world):
    """Every way the loaded fixtures break their schema."""
    problems = []
    snapshot = world["snapshot"]
    for row in snapshot["rows"]:
        if list(row) != snapshot["columns"]:
            problems.append(f"city pair row {row.get('ITEM_NUM')}: columns differ from the CSV header")
            continue
        try:
            for column in ("YCA_FARE", "_CA_FARE", "BUSINESS_FARE", "_CP_FARE", "_CN_FARE"):
                fare_cents(row[column])
            if fare_cents(row["YCA_FARE"]) is None:
                problems.append(f"city pair row {row['ITEM_NUM']}: no YCA fare")
            if iso_date(row["EFFECTIVE_DATE"]) > iso_date(row["EXPIRATION_DATE"]):
                problems.append(f"city pair row {row['ITEM_NUM']}: effective after it expires")
        except ValueError as error:
            problems.append(f"city pair row {row['ITEM_NUM']}: {error}")
    for code, airport in world["airports"].items():
        if tuple(airport) != AIRPORT_KEYS:
            problems.append(f"airport {code}: keys {list(airport)} are not {list(AIRPORT_KEYS)}")
    for location_id, record in world["per_diem"].items():
        if tuple(record) != PER_DIEM_KEYS:
            problems.append(f"per diem {location_id}: keys {list(record)} are not {list(PER_DIEM_KEYS)}")
        elif (record["meals_usd"] is None) != record["oconus"]:
            problems.append(f"per diem {location_id}: a CONUS location has an M&IE rate, an OCONUS one has none")
    return problems


def award_view(row):
    """One CSV award row as the lookup shows it: fares in int cents (None when not awarded), ISO dates."""
    return {
        "item_num": int(row["ITEM_NUM"]),
        "airline": row["AIRLINE_ABBREV"],
        "yca_fare_cents": fare_cents(row["YCA_FARE"]),
        "ca_fare_cents": fare_cents(row["_CA_FARE"]),
        "cp_fare_cents": fare_cents(row["_CP_FARE"]),
        "business_fare_cents": fare_cents(row["BUSINESS_FARE"]),
        "effective_date": iso_date(row["EFFECTIVE_DATE"]),
        "expiration_date": iso_date(row["EXPIRATION_DATE"]),
    }


def awards(world, first, second):
    """Every award of the pair, in either order, by effective date then airline ([] when there is none)."""
    rows = world["city_pairs"].get(route_key(first, second), [])
    return sorted((award_view(row) for row in rows), key=lambda award: (award["effective_date"], award["airline"]))


def lookup(world, first, second):
    """The lookup_city_pair answer: contract_pair with every award, or not_a_contract_pair with none."""
    found = awards(world, first, second)
    return {
        "status": "contract_pair" if found else "not_a_contract_pair",
        "route_key": route_key(first, second),
        "snapshot_date": world["snapshot"]["source"]["downloaded"],
        "awards": found,
    }
