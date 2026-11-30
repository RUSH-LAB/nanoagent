"""Per-tool checks: what a tool's input and output must mean, beyond their types."""

import math

from contract import Tool

from .checks import result


def get_nav_input(value):
    return result(True, "get_nav reads one of the fixed cases")


def get_nav_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, "get_nav returned another case than the one asked for")
    if output_value.summary.n_returns != max(len(output_value.series) - 1, 0):
        return result(False, "summary.n_returns is not the number of rows minus 1")
    if not math.isfinite(output_value.risk_free_annual) or output_value.periods_per_year <= 0:
        return result(False, "risk_free_annual must be finite and periods_per_year positive")
    return result(True, "get_nav returned the case's series and its summary")


def pin_metrics_input(value):
    return result(True, "pin_metrics pins one of the fixed cases")


def pin_metrics_output(input_value, output_value, workspace):
    if output_value.case != input_value.case or output_value.expected.case != input_value.case:
        return result(False, "the pinned answer is for another case")
    return result(True, "the answer key is pinned")


INPUT_CHECKS = {Tool.GET_NAV: get_nav_input, Tool.PIN_METRICS: pin_metrics_input}
OUTPUT_CHECKS = {Tool.GET_NAV: get_nav_output, Tool.PIN_METRICS: pin_metrics_output}
