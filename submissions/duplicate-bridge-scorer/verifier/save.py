"""save_scores: rows of the right shape for a known board, and a file that holds exactly what it returned."""

import math

from . import data
from .checks import canonical, echo_problem, plain_scores, read_json, result, scores_path

MAX_SCORE = 7600  # 13 down, redoubled and vulnerable


def shape_problem(value, tables):
    """What is wrong with a SaveScoresInput's shape, or None. Whether its values are right is verify_task's."""
    listed = [row.table for row in value.rows]
    if listed != tables:
        return f"rows must give tables {tables} once each, in that order, not {listed}"
    if value.top < 0:
        return f"top cannot be negative, not {value.top}"
    for row in value.rows:
        if row.ns_score % 10 or abs(row.ns_score) > MAX_SCORE:
            return (
                f"table {row.table}: ns_score {row.ns_score} is not a multiple of 10 from -{MAX_SCORE} to {MAX_SCORE}"
            )
        for name, points in (("ns_mp", row.ns_mp), ("ew_mp", row.ew_mp)):
            if not math.isfinite(points) or points * 2 != int(points * 2) or not 0 <= points <= value.top:
                return f"table {row.table}: {name} {points} must be a multiple of 0.5 from 0 to top {value.top}"
    return None


def verify_input(value):
    problem = data.input_problem(value.session, value.board)
    if problem is None:
        problem = shape_problem(value, data.tables(data.board(value.session, value.board)))
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    problem = echo_problem(output_value, input_value)
    if problem:
        return result(False, f"the saved scores are for another board: {problem}")
    saved_value = plain_scores(output_value)
    if canonical(saved_value) != canonical(plain_scores(input_value)):
        return result(False, "the returned scores differ from the scores given")
    expected = scores_path(input_value)
    if output_value.path != expected:
        return result(False, f"path is {output_value.path!r}, expected {expected}")
    saved, problem = read_json(workspace, expected)
    if problem:
        return result(False, problem)
    if canonical(saved) != canonical(saved_value):
        return result(False, f"{expected} does not hold the scores returned")
    return result(True, f"the scores are saved in {expected}", path=expected)
