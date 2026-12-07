"""Use case 002 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Bronwen Iqbal": {"cabin": "ECONOMY", "flexible": True},
    "Niamh Nolan": {"cabin": "FIRST", "flexible": False},
    "Tariq Sutherland": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-05-26 11:50", "fare_cents": 11200}},
    "Sian Campbell": {"cabin": "ECONOMY", "flexible": False, "home": True},
}
EXPECTED = solve("002", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
