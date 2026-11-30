from slimconfig import build_output

from contract import ScenarioInput, UcAuditOutput
from plugin.fixtures import scenario
from plugin.rules import oracle


def compute_uc_audit(given: ScenarioInput) -> UcAuditOutput:
    """The answer key: the toy handbook's audit of the scenario's report (flagged lines and corrected total)."""
    return build_output(oracle(scenario(given.scenario.value)), UcAuditOutput)
