"""The deterministic verifier: each tool's checks live in schedule.py, on contract instances."""

from contract import Task, Tool

from . import schedule

INPUTS = {
    Tool.LIST_SECTIONS: schedule.verify_course_input,
    Tool.CHECK_SCHEDULE: schedule.verify_check_input,
    Tool.SCHEDULE_FACTS: schedule.verify_schedule_input,
}
OUTPUTS = {
    Tool.LIST_SECTIONS: schedule.verify_course_output,
    Tool.CHECK_SCHEDULE: schedule.verify_check_output,
    Tool.SCHEDULE_FACTS: schedule.verify_facts_output,
}


def _list_sections(arguments, output, reference, workspace):
    return schedule.verify_course_output(arguments, output, workspace)


# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.LIST_SECTIONS: _list_sections,
    Task.BUILD_SCHEDULE: schedule.verify_build_schedule,
}


def verify_input(tool, value):
    return INPUTS[Tool(tool)](value)


def verify_output(tool, input_value, output_value, workspace):
    return OUTPUTS[Tool(tool)](input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
