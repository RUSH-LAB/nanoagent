"""The student's answer key to the crash questions, over a case's crashes.csv (the rows it reads are set by
load) instead of the bundled data/crashes.json."""

import csv
import statistics
from collections import Counter
from fractions import Fraction
from pathlib import Path

from contract import AnswerKeyOutput, AnswerKind, Column, Filter, Op, Question

ROWS = []
NUMERIC = {"hour", "vehicles", "injuries"}
COMPARE = {
    Op.EQ: lambda a, b: a == b,
    Op.NE: lambda a, b: a != b,
    Op.GT: lambda a, b: a > b,
    Op.GE: lambda a, b: a >= b,
    Op.LT: lambda a, b: a < b,
    Op.LE: lambda a, b: a <= b,
}

def load(path):
    """Read a crashes.csv into ROWS, its numeric columns as whole numbers."""
    with Path(path).open(newline="", encoding="utf-8") as file:
        ROWS[:] = [{k: int(v) if k in NUMERIC else v for k, v in row.items()} for row in csv.DictReader(file)]


def _matcher(condition: Filter):
    name = condition.column.value
    if name in NUMERIC:
        try:
            wanted = int(condition.value)
        except ValueError:
            raise ValueError(f"{name} holds whole numbers, not {condition.value!r}") from None
    else:
        if condition.op not in (Op.EQ, Op.NE):
            raise ValueError(f"{name} is not numeric: compare it only with eq or ne")
        known = {row[name] for row in ROWS}
        if name != "date" and condition.value not in known:
            raise ValueError(f"{name} is never {condition.value!r}; its values: {', '.join(sorted(known))}")
        wanted = condition.value
    compare = COMPARE[condition.op]
    return lambda row: compare(row[name], wanted)


def select(filters):
    matchers = [_matcher(condition) for condition in filters]
    return [row for row in ROWS if all(match(row) for match in matchers)]


def _where(*conditions):
    return [Filter(column=Column(column), op=Op(op), value=str(wanted)) for column, op, wanted in conditions]


def _number(value, tolerance=0.0):
    return AnswerKeyOutput(kind=AnswerKind.NUMBER, number=float(value), tolerance=tolerance, accepted=[])


def _top(counts):
    best = max(counts.values())
    return AnswerKeyOutput(kind=AnswerKind.CATEGORY, number=0.0, tolerance=0.0,
                           accepted=sorted(key for key, count in counts.items() if count == best))


def _answer(question):
    rows = select
    match question:
        case Question.RAIN_ON_I45:
            return _number(len(rows(_where(("road", "eq", "I-45"), ("weather", "eq", "rain")))))
        case Question.WORST_ROAD:
            severe = rows(_where(("severity", "ne", "none"), ("severity", "ne", "minor")))
            return _top(Counter(row["road"] for row in severe))
        case Question.NIGHT_VEHICLES:
            return _number(statistics.fmean(row["vehicles"] for row in rows(_where(("lighting", "eq", "night")))), 0.01)
        case Question.WEEKEND_HOUR:
            weekend = [row for row in ROWS if row["weekday"] in ("Saturday", "Sunday")]
            return _top(Counter(str(row["hour"]) for row in weekend))
        case Question.BIG_CRASH_INJURIES:
            return _number(sum(row["injuries"] for row in rows(_where(("vehicles", "ge", 3)))))
        case Question.FATAL_FOG_BW8_NIGHT:
            conditions = (("severity", "eq", "fatal"), ("weather", "eq", "fog"), ("road", "eq", "BW-8"),
                          ("lighting", "eq", "night"))
            return _number(len(rows(_where(*conditions))))
        case Question.RISKIEST_WEATHER:
            totals = Counter(row["weather"] for row in ROWS)
            hurt = Counter(row["weather"] for row in ROWS if row["injuries"] >= 1)
            shares = {weather: hurt[weather] / totals[weather] for weather in totals}
            best = max(shares.values())
            return AnswerKeyOutput(kind=AnswerKind.CATEGORY, number=0.0, tolerance=0.0,
                                   accepted=sorted(w for w, share in shares.items() if share == best))
        case Question.BW8_MEDIAN_HOUR:
            return _number(statistics.median(row["hour"] for row in rows(_where(("road", "eq", "BW-8")))), 0.01)
        case Question.I10_INJURY_WEEKDAY:
            return _top(Counter(row["weekday"] for row in rows(_where(("road", "eq", "I-10"), ("injuries", "ge", 1)))))
        case Question.NIGHT_PERCENT:
            night = len(rows(_where(("lighting", "eq", "night"))))
            return _number(100 * night / len(ROWS), 0.05)
        case Question.WEEKEND_NIGHT_INJURY_ROAD:
            # A rate question: each road's weekend night crashes with an injury over all its weekend night crashes.
            # Exact fractions, so a tie is a tie and not a rounding accident.
            night = rows(_where(("lighting", "eq", "night")))
            group = [row for row in night if row["weekday"] in ("Saturday", "Sunday")]
            totals = Counter(row["road"] for row in group)
            hurt = Counter(row["road"] for row in group if row["injuries"] >= 1)
            shares = {road: Fraction(hurt[road], totals[road]) for road in totals}
            best = max(shares.values())
            return AnswerKeyOutput(kind=AnswerKind.CATEGORY, number=0.0, tolerance=0.0,
                                   accepted=sorted(road for road, share in shares.items() if share == best))
        case Question.BW8_FOG_BIG_INJURED:
            conditions = (("road", "eq", "BW-8"), ("weather", "eq", "fog"), ("vehicles", "ge", 3))
            return _number(sum(row["injuries"] for row in rows(_where(*conditions))))
        case Question.I610_SERIOUS_MEDIAN_VEHICLES:
            serious = [row for row in rows(_where(("road", "eq", "I-610"))) if row["severity"] in ("serious", "fatal")]
            return _number(statistics.median(row["vehicles"] for row in serious), 0.01)
