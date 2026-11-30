from slimconfig import build_output

from contract import DelegationOutput, ScenarioInput
from plugin.fixtures import scenario, world
from plugin.rules import oracle


def compute_delegation_entitlements(given: ScenarioInput) -> DelegationOutput:
    """The answer key: every traveler's correct entry, from the handbook's rules over the bundled fixtures."""
    return build_output(oracle(world(), scenario(given.scenario.value)), DelegationOutput)
