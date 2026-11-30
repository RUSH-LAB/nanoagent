"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import convert, load, recipes, task, units, week

TOOLS = {
    Tool.LOAD_WEEK: load,
    Tool.READ_WEEK: week,
    Tool.READ_RECIPES: recipes,
    Tool.READ_UNITS: units,
    Tool.CONVERT_ANY: convert,
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.SHOP_WEEK: task.verify_task}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
