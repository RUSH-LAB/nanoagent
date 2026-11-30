from contract import Task, Tool

from . import pin_document, read_layout, save_booklet, task

TOOLS = {Tool.PIN_DOCUMENT: pin_document, Tool.READ_LAYOUT: read_layout, Tool.SAVE_BOOKLET: save_booklet}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task_name, arguments, output, reference, workspace):
    Task(task_name)
    return task.verify_task(arguments, output, reference, workspace)
