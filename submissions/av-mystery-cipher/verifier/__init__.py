"""The deterministic verifier: each tool's checks live in its own class, on contract instances."""

from contract import Task, Tool

from .cipher import (
    AnswerKey,
    GetMessage,
    LetterFrequencies,
    ShiftByPattern,
    Substitute,
    verify_crack,
    verify_get_message,
)

TOOLS = {
    Tool.GET_MESSAGE: GetMessage,
    Tool.LETTER_FREQUENCIES: LetterFrequencies,
    Tool.SUBSTITUTE: Substitute,
    Tool.SHIFT_BY_PATTERN: ShiftByPattern,
    Tool.ANSWER_KEY: AnswerKey,
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.GET_MESSAGE: verify_get_message,
    Task.CRACK_MESSAGE: verify_crack,
}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
