"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import catalog, label, lookup, measure, pin, save

TOOLS = {
    Tool.LIST_INGREDIENTS: catalog,
    Tool.GET_INGREDIENT: lookup,
    Tool.MEASURE_RECIPE: measure,
    Tool.SAVE_LABEL: save,
    Tool.PIN_LABEL: pin,
}
# task -> its verdict, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.MAKE_NUTRITION_LABEL: label.verify_task,
    Task.LOOK_UP_INGREDIENT: lookup.verify_task,
}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
