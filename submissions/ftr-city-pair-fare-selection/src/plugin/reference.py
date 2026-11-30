from slimconfig import build_output

from contract import FtrBookingOutput, ScenarioInput
from plugin.fixtures import scenario, world
from plugin.rules import oracle


def compute_federal_booking(given: ScenarioInput) -> FtrBookingOutput:
    """The answer key: the one correct answer, from the handbook's rules over the bundled fixtures."""
    return build_output(oracle(world(), scenario(given.scenario.value)), FtrBookingOutput)
