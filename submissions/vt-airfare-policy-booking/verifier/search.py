from .checks import DATA, UNEXPECTED, compared, plain, result
from .world import IATA, carrier_view, day_number, itinerary_view, load_world, search


def verify_input(value):
    """The same refusals as the tool itself: at least one origin, each once, every code an airport in the
    inventory, and a real calendar date."""
    try:
        given = plain(value)
        origins = given["origins"]
        if not origins or len(set(origins)) != len(origins):
            return result(False, "origins must name at least one airport, each once")
        airports = load_world(DATA)["airports"]
        for code in [*origins, given["destination"]]:
            if not IATA.fullmatch(code) or code not in airports:
                return result(False, f"{code!r} is not an airport in this inventory")
        day_number(given["date"])
        return result(True, "input is valid")
    except UNEXPECTED as error:
        return result(False, f"input is invalid: {error}")


def verify_output(input_value, output_value, workspace):
    try:
        given = plain(input_value)
        world = load_world(DATA)
        found = search(world, given["origins"], given["destination"], given["date"])
        wanted = {"itineraries": [itinerary_view(world, item) for item in found], "carriers": carrier_view(world, found)}
        return compared("search_from_airports", plain(output_value), wanted)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")
