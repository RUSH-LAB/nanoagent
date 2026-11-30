"""Per-tool checks: what a tool's input and output must mean, beyond their types."""

from contract import Tool

from .checks import result


def get_trades_input(value):
    return result(True, "get_trades reads one of the fixed logs")


def get_trades_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, "get_trades returned another case than the one asked for")
    if not output_value.trades:
        return result(False, "a trade log needs at least one trade")
    return result(True, "get_trades returned the case's trades, starting cash and final prices")


def pin_replay_input(value):
    return result(True, "pin_replay pins one of the fixed logs")


def pin_replay_output(input_value, output_value, workspace):
    if output_value.case != input_value.case or output_value.expected.case != input_value.case:
        return result(False, "the pinned answer is for another case")
    return result(True, "the answer key is pinned")


INPUT_CHECKS = {Tool.GET_TRADES: get_trades_input, Tool.PIN_REPLAY: pin_replay_input}
OUTPUT_CHECKS = {Tool.GET_TRADES: get_trades_output, Tool.PIN_REPLAY: pin_replay_output}
