"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import constraints, files, instance, judge, runs, write

INPUTS = {
    Tool.PIN_INSTANCE: instance.verify_input,
    Tool.START_INSTANCE: instance.verify_input,
    Tool.LIST_FILES: files.verify_list_input,
    Tool.READ_FILE: files.verify_read_input,
    Tool.SEARCH: files.verify_search_input,
    Tool.WRITE_TEST: write.verify_input,
    Tool.RUN_TESTS: runs.verify_input,
    Tool.JUDGE: judge.verify_input,
}
OUTPUTS = {
    Tool.PIN_INSTANCE: instance.verify_pin_output,
    Tool.START_INSTANCE: instance.verify_start_output,
    Tool.LIST_FILES: files.verify_list_output,
    Tool.READ_FILE: files.verify_read_output,
    Tool.SEARCH: files.verify_search_output,
    Tool.WRITE_TEST: write.verify_output,
    Tool.RUN_TESTS: runs.verify_output,
    Tool.JUDGE: judge.verify_output,
}
# task -> its outcome check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.REPRODUCE_ISSUE: constraints.verify_task}


def verify_input(tool, value):
    return INPUTS[Tool(tool)](value)


def verify_output(tool, input_value, output_value, workspace):
    return OUTPUTS[Tool(tool)](input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
