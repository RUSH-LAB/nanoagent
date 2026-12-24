from slimconfig import build_output

from contract import ItinerariesInput, ItinerariesOutput
from plugin.fixtures import world
from plugin.rules import itinerary_record


def get_itineraries(given: ItinerariesInput) -> ItinerariesOutput:
    """The itineraries asked for, in the order asked: flights with in-air minutes, layovers, elapsed time."""
    ids = given.itinerary_ids
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("itinerary_ids must name at least one itinerary, each once")
    for itinerary_id in ids:
        if itinerary_id not in world()["itineraries"]:
            raise ValueError(f"{itinerary_id!r} is not an itinerary in this inventory")
    return build_output({"itineraries": [itinerary_record(world(), item) for item in ids]}, ItinerariesOutput)
