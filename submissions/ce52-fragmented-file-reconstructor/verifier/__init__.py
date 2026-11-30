from contract import Task, Tool

from . import pin_fragments, read_fragments, save_reconstruction, task

TOOLS = {
    Tool.PIN_FRAGMENTS: pin_fragments,
    Tool.READ_FRAGMENTS: read_fragments,
    Tool.SAVE_RECONSTRUCTION: save_reconstruction,
}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task_name, arguments, output, reference, workspace):
    Task(task_name)
    return task.verify_task(arguments, output, reference, workspace)
