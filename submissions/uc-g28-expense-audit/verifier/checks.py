"""Shared verdict helpers: a result, plain JSON forms of the contract instances, and the bundled scenario
reports read from the plugin folder. Pure functions of their arguments and the files on disk."""

import dataclasses
from enum import Enum
from pathlib import Path

from .world import load_scenario, schema_problems

DATA = Path(__file__).resolve().parents[1] / "src" / "plugin" / "data"


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else float(score),
        "message": message,
        "details": details,
    }


def plain(value):
    """A contract instance (or anything inside one) as plain JSON values: Enum members as their values. A
    self-referencing structure ends in RecursionError, which the entry points turn into a verdict."""
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return plain(dataclasses.asdict(value))
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, dict):
        return {plain(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    return value


def fixtures(scenario_id):
    """The scenario's report from the plugin's bundled data; ValueError when it is unknown or malformed."""
    report = load_scenario(DATA, scenario_id)
    problems = schema_problems(report)
    if problems:
        raise ValueError(f"scenario {scenario_id} is malformed: {problems[0]}")
    return report


def compared(name, given, wanted):
    """A verify_output verdict: the tool's output equals what the fixtures give, or the first keys that differ."""
    if given == wanted:
        return result(True, f"{name} output matches the bundled fixtures")
    if not isinstance(given, dict):
        return result(False, f"{name} output is not an object")
    different = sorted(str(key) for key in set(given) | set(wanted) if given.get(key) != wanted.get(key))
    return result(False, f"{name} output differs from the bundled fixtures at {', '.join(different)}")
