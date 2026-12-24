from contract import Task, Tool

from . import pin_level, read_level, save_replay, task

TOOLS = {
    Tool.PIN_LEVEL: pin_level,
    Tool.READ_LEVEL: read_level,
    Tool.SAVE_REPLAY: save_replay,
}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task_name, arguments, output, reference, workspace):
    Task(task_name)
    return task.verify_task(arguments, output, reference, workspace)
