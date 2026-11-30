from .checks import DATA, UNEXPECTED, compared, plain, result
from .world import load_world, lookup, route_key


def verify_input(value):
    try:
        given = plain(value)
        route_key(given["origin"], given["destination"])
        return result(True, "input is valid")
    except UNEXPECTED as error:
        return result(False, f"input is invalid: {error}")


def verify_output(input_value, output_value, workspace):
    try:
        given = plain(input_value)
        wanted = lookup(load_world(DATA), given["origin"], given["destination"])
        return compared("lookup_city_pair", plain(output_value), wanted)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")
