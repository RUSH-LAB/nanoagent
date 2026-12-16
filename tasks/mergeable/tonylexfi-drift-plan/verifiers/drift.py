"""What every tonylexfi-drift-plan verifier shares: the table's schema (a `bq show --schema` file or the fields as the
prompt states them) and the case's batch file profiled into the student's baseline and observed fields, the student's
plan (verifier/rules.py: expected, copied below with the contract types it reads), and the reply's lines checked."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


class DataType(Enum):
    INTEGER = "integer"
    NUMBER = "number"
    STRING = "string"
    BOOLEAN = "boolean"


@dataclass
class BaselineField:
    name: str
    type: DataType
    nullable: bool


@dataclass
class ObservedField:
    name: str
    types: list
    null_count: int


@dataclass
class Data:
    baseline: list
    observed: list


def expected(data):
    baseline = {row.name: row for row in data.baseline}
    observed = {row.name: row for row in data.observed}
    rows = []
    for name in sorted(set(baseline) | set(observed)):
        old, new = baseline.get(name), observed.get(name)
        if new is None:
            action, reason = ("retain", "optional_absent") if old.nullable else ("quarantine", "required_absent")
        elif old is None:
            kinds = {kind.value for kind in new.types}
            if not kinds:
                action, reason = "quarantine", "unknown_new_type"
            elif len(kinds) == 1 or kinds <= {"integer", "number"}:
                action, reason = "add_nullable", "new_field"
            else:
                action, reason = "quarantine", "type_conflict"
        elif new.null_count > 0 and not old.nullable:
            action, reason = "quarantine", "null_violation"
        else:
            kinds = {kind.value for kind in new.types}
            allowed = {old.type.value} | ({"integer"} if old.type.value == "number" else set())
            if kinds <= allowed:
                action, reason = "retain", "compatible"
            elif old.type.value == "integer" and kinds <= {"integer", "number"}:
                action, reason = "widen_number", "numeric_widening"
            else:
                action, reason = "quarantine", "type_conflict"
        rows.append({"field": name, "action": action, "reason": reason})
    return {"rows": rows}


BQ_TYPES = {"INTEGER": DataType.INTEGER, "INT64": DataType.INTEGER, "FLOAT": DataType.NUMBER,
            "FLOAT64": DataType.NUMBER, "NUMERIC": DataType.NUMBER, "BIGNUMERIC": DataType.NUMBER,
            "STRING": DataType.STRING, "BOOLEAN": DataType.BOOLEAN, "BOOL": DataType.BOOLEAN}


def schema_file(case, name):
    """The baseline from a `bq show --schema` file: a missing mode is NULLABLE."""
    fields = json.loads((FILES / case / name).read_text(encoding="utf-8"))
    baseline = []
    for field in fields:
        mode = field.get("mode", "NULLABLE")
        if mode not in ("NULLABLE", "REQUIRED"):
            raise ValueError(f"case {case}: {field['name']} is {mode}")
        baseline.append(BaselineField(field["name"], BQ_TYPES[field["type"]], mode == "NULLABLE"))
    return baseline


def stated(fields):
    """The baseline as the prompt states it: (name, type, nullable)."""
    return [BaselineField(name, DataType(kind), nullable) for name, kind, nullable in fields]


def kind_of(value):
    if isinstance(value, bool):
        return DataType.BOOLEAN
    if isinstance(value, int):
        return DataType.INTEGER
    if isinstance(value, Decimal):  # written with a decimal point or an exponent
        return DataType.NUMBER
    if isinstance(value, str):
        return DataType.STRING
    raise ValueError(f"not a scalar: {value!r}")


def profile(case, name):
    """The observed fields of a newline-delimited JSON batch: a key missing from a record is a null there."""
    records = [json.loads(line, parse_float=Decimal)
               for line in (FILES / case / name).read_text(encoding="utf-8").splitlines() if line.strip()]
    names = sorted({key for record in records for key in record})
    observed = []
    for field in names:
        values = [record.get(field) for record in records]
        kinds = sorted({kind_of(value) for value in values if value is not None}, key=lambda kind: kind.value)
        observed.append(ObservedField(field, kinds, sum(value is None for value in values)))
    return observed


def answer(baseline, observed):
    return [f"{row['field']}: {row['action']}, {row['reason']}" for row in expected(Data(baseline, observed))["rows"]]


def check_answer(run, expected_lines):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected_lines):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected_lines):]}"}
    return {"correct": True, "reason": "every line is right"}
