from slimconfig import build_output

from contract import ScenarioInput, VtBookingOutput
from plugin.fixtures import scenario, world
from plugin.rules import oracle


def compute_compliant_booking(given: ScenarioInput) -> VtBookingOutput:
    """The answer key: the one correct booking, from the handbook's rules over the bundled fixtures."""
    return build_output(oracle(world(), scenario(given.scenario.value)), VtBookingOutput)
