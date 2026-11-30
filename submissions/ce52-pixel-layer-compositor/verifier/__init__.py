from contract import Task, Tool

from . import pin_canvas, read_layers, save_canvas, task

TOOLS = {Tool.PIN_CANVAS: pin_canvas, Tool.READ_LAYERS: read_layers, Tool.SAVE_CANVAS: save_canvas}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task_name, arguments, output, reference, workspace):
    Task(task_name)
    return task.verify_task(arguments, output, reference, workspace)
