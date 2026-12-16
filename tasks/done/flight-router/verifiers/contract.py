"""The student's contract types that checks.py uses."""

from enum import Enum


class Status(Enum):
    FOUND = "found"
    NO_SUCH_AIRPORT = "no_such_airport"
    NO_SUCH_CITY = "no_such_city"
    SAME_PLACE = "same_place"
    NO_FLIGHT = "no_flight"
    NO_ROUTE = "no_route"


class PlaceKind(Enum):
    AIRPORT = "airport"
    CITY = "city"


class Direction(Enum):
    FORWARD = "forward"
    BACKWARD = "backward"
