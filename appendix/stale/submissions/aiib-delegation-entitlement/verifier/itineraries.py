import re

from .checks import UNEXPECTED, compared, load, plain, result
from .rules import itinerary_record

ITINERARY_ID = re.compile(r"I\d{3}")


def verify_input(value):
    try:
        ids = plain(value)["itinerary_ids"]
        if not ids or len(set(ids)) != len(ids):
            return result(False, "itinerary_ids must name at least one itinerary, each once")
        for itinerary_id in ids:
            if not ITINERARY_ID.fullmatch(itinerary_id):
                return result(False, f"{itinerary_id!r} is not an itinerary id like I417")
        return result(True, "input is valid")
    except UNEXPECTED as error:
        return result(False, f"input is invalid: {error}")


def verify_output(input_value, output_value, workspace):
    try:
        world = load()
        wanted = {"itineraries": [itinerary_record(world, item) for item in plain(input_value)["itinerary_ids"]]}
        return compared("get_itineraries", plain(output_value), wanted)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")
