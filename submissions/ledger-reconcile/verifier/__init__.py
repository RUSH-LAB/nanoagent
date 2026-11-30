"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import pin, save, statement, task

# tool -> (its input's check, its output's check)
TOOLS = {
    Tool.GET_STATEMENT: (statement.verify_input, statement.statement_output),
    Tool.GET_BOOKS: (statement.verify_input, statement.books_output),
    Tool.SAVE_RECONCILIATION: (save.verify_input, save.verify_output),
    Tool.PIN_RECONCILIATION: (pin.verify_input, pin.verify_output),
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.RECONCILE_MONTH: task.verify_task}


def verify_input(tool, value):
    return TOOLS[Tool(tool)][0](value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)][1](input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
