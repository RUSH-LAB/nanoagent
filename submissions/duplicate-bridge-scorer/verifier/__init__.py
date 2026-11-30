"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import board, pin, save, score, sessions

TOOLS = {
    Tool.LIST_SESSIONS: sessions,
    Tool.GET_BOARD: board,
    Tool.SAVE_SCORES: save,
    Tool.PIN_BOARD_SCORES: pin,
}


def _tool_output(module):
    """A tool task's check: its output judged as its one tool's verify_output judges it."""
    return lambda arguments, output, reference, workspace: module.verify_output(arguments, output, workspace)


# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.SCORE_BOARD: score.verify_task,
    Task.GET_BOARD: _tool_output(board),
}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
