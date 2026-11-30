"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import key, report, scale, scoring, spread, syllabus, task

TOOLS = {
    Tool.READ_SYLLABUS: syllabus,
    Tool.SCORE_STUDENTS: scoring,
    Tool.REPORT_GRADES: report,
    Tool.GRADE_ALL: key,
    Tool.CLASS_STATISTICS: spread,
    Tool.LETTER_ON_STANDARD_SCALE: scale,
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.FINAL_GRADES: task.verify_task, Task.READ_SYLLABUS: syllabus.verify_task}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
