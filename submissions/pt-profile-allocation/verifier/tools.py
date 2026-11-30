"""Per-tool checks: what a tool's input and output must mean, beyond their types."""

from contract import Status, Tool

from .checks import result


def get_universe_input(value):
    return result(True, "get_universe reads one of the fixed cases")


def get_universe_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, "get_universe returned another case than the one asked for")
    return result(True, "get_universe returned the case's limits and stocks")


def pin_optimum_input(value):
    return result(True, "pin_optimum pins one of the fixed cases")


def pin_optimum_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, "the pinned answer is for another case")
    if (output_value.status == Status.OK) != (output_value.best_objective is not None):
        return result(False, "best_objective must be null exactly when the status is invalid-input")
    return result(True, "the answer key is pinned")


INPUT_CHECKS = {Tool.GET_UNIVERSE: get_universe_input, Tool.PIN_OPTIMUM: pin_optimum_input}
OUTPUT_CHECKS = {Tool.GET_UNIVERSE: get_universe_output, Tool.PIN_OPTIMUM: pin_optimum_output}
