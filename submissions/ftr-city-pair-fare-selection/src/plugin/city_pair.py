from slimconfig import build_output

from contract import CityPairInput, CityPairOutput
from plugin.fixtures import world
from plugin.world import lookup


def lookup_city_pair(given: CityPairInput) -> CityPairOutput:
    """Every FY2027 contract award of the route in the bundled GSA snapshot, in either direction, or a typed
    not_a_contract_pair. An exact lookup on the normalized route key; it applies no policy. Bad codes raise."""
    return build_output(lookup(world(), given.origin, given.destination), CityPairOutput)
