"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import count, describe, emerged, exact, gaps

TOOLS = {
    Tool.DESCRIBE_CORPUS: describe,
    Tool.FIND_GAPS: gaps,
    Tool.COUNT_COOCCURRENCE: count,
    Tool.EXACT_EMERGED_GAPS: exact,
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.FIND_EMERGED_GAPS: emerged.verify_task}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
