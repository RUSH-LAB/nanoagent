"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import math

from contract import QuestionKind

SEEDS = 1_000_000  # a seed is in range(SEEDS), as src/plugin/chart.py draws them
MARGIN = 0.05  # the least gap, as a share of the axis, between an answer and what it could be mistaken for
CATEGORY_KINDS = (QuestionKind.LARGEST, QuestionKind.SMALLEST)


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def seed_problem(seed):
    if not 0 <= seed < SEEDS:
        return f"seed must be from 0 to {SEEDS - 1}, not {seed}"
    return None


def gap(axis_max):
    """The least gap, in units, the chart keeps between an answer and its nearest rival."""
    return math.ceil(MARGIN * axis_max)
