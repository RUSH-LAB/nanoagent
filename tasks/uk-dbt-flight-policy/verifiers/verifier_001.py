"""Use case 001 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Sian Rees": {"cabin": "ECONOMY", "flexible": False},
    "Ffion Mahmood": {"cabin": "PREMIUM_ECONOMY", "flexible": False, "work_only_date": "2025-06-24"},
    "Anya Lindsay": {"cabin": "ECONOMY", "flexible": False},
    "Maya Murray": {"cabin": "ECONOMY", "flexible": False, "home": True},
    "Eilidh Campbell": {"cabin": "BUSINESS", "flexible": False},
    "Declan Sutherland": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-06-12 11:20", "fare_cents": 11200}},
    "Isla Murray": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-10-08"},
    "Maya Campbell": {"cabin": "ECONOMY", "flexible": False},
    "Callum Kerr": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Rory Duffy": {"cabin": "BUSINESS", "flexible": False},
    "Owen Kerr": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-07-04 11:50", "fare_cents": 11200}},
    "Arjun Ritchie": {"cabin": "ECONOMY", "flexible": True},
    "Declan Quinn": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Imran Morrison": {"cabin": "ECONOMY", "flexible": False},
    "Stuart Morrison": {"cabin": "FIRST", "flexible": False},
}
EXPECTED = solve("001", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
