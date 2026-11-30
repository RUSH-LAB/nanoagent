"""The deterministic verifier: each tool's checks live in alerts.py, on contract instances."""

from contract import Task, Tool

from . import alerts

INPUTS = {
    Tool.LIST_CHECKS: alerts.verify_watch_input,
    Tool.CHECK_RULE: alerts.verify_rule_input,
    Tool.ALERT_SCHEDULE: alerts.verify_alerts_input,
}
OUTPUTS = {
    Tool.LIST_CHECKS: alerts.verify_watch_output,
    Tool.CHECK_RULE: alerts.verify_rule_output,
    Tool.ALERT_SCHEDULE: alerts.verify_schedule_output,
}


def _list_checks(arguments, output, reference, workspace):
    return alerts.verify_watch_output(arguments, output, workspace)


# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.LIST_CHECKS: _list_checks,
    Task.FIND_ALERTS: alerts.verify_find_alerts,
}


def verify_input(tool, value):
    return INPUTS[Tool(tool)](value)


def verify_output(tool, input_value, output_value, workspace):
    return OUTPUTS[Tool(tool)](input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
