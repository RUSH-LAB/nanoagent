"""Use case 001 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Bethan Rees": {"cabin": "ECONOMY", "flexible": False},
    "Ffion Pritchard": {"cabin": "PREMIUM_ECONOMY", "flexible": False, "work_only_date": "2025-06-24"},
    "Tom Lindsay": {"cabin": "ECONOMY", "flexible": False},
    "Joanna Fitch": {"cabin": "ECONOMY", "flexible": False, "home": True},
    "Eilidh Campbell": {"cabin": "BUSINESS", "flexible": False},
    "Callum Baird": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-06-12 11:20", "fare_cents": 11200}},
    "Isla Grant": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-10-08"},
    "Ben Okafor": {"cabin": "ECONOMY", "flexible": False},
    "Graeme Kerr": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Hannah Duffy": {"cabin": "BUSINESS", "flexible": False},
    "Owen Mackay": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-07-04 11:50", "fare_cents": 11200}},
    "Arjun Patel": {"cabin": "ECONOMY", "flexible": True},
    "Declan Quinn": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Imran Siddiqui": {"cabin": "ECONOMY", "flexible": False},
    "Stuart Morrison": {"cabin": "FIRST", "flexible": False},
}
EXPECTED = solve("001", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
