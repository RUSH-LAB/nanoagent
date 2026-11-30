from slimconfig import build_output

from contract import ExpenseReportOutput, ScenarioInput
from plugin.fixtures import scenario


def get_expense_report(given: ScenarioInput) -> ExpenseReportOutput:
    """The scenario's submitted expense report: trip header and every claimed line, never an answer."""
    return build_output(scenario(given.scenario.value), ExpenseReportOutput)
