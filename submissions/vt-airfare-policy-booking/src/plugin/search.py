from slimconfig import build_output

from contract import SearchInput, SearchOutput
from plugin.fixtures import world
from plugin.world import IATA, carrier_view, day_number, itinerary_view, search


def search_from_airports(given: SearchInput) -> SearchOutput:
    """Every itinerary from any of the origins to the destination on the date. It applies no policy:
    an airport policy does not allow is searched like any other."""
    airports = world()["airports"]
    if not given.origins or len(set(given.origins)) != len(given.origins):
        raise ValueError("origins must name at least one airport, each once")
    for code in [*given.origins, given.destination]:
        if not IATA.fullmatch(code) or code not in airports:
            raise ValueError(f"{code!r} is not an airport in this inventory")
    day_number(given.date)
    found = search(world(), given.origins, given.destination, given.date)
    view = {
        "itineraries": [itinerary_view(world(), itinerary) for itinerary in found],
        "carriers": carrier_view(world(), found),
    }
    return build_output(view, SearchOutput)
