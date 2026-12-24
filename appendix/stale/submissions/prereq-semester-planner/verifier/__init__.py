"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import catalog, plan, ready, semesters

TOOLS = {Tool.CHECK_CATALOG: catalog, Tool.READY_COURSES: ready, Tool.CHECK_PLAN: plan}


def _tool_output(module):
    """A tool task's check: its output judged as its one tool's verify_output judges it."""
    return lambda arguments, output, reference, workspace: module.verify_output(arguments, output, workspace)


# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.CHECK_CATALOG: _tool_output(catalog),
    Task.CHECK_PLAN: _tool_output(plan),
    Task.PLAN_SEMESTERS: semesters.verify_task,
}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
