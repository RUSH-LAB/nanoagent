"""Use case 002 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Bronwen Iqbal": {"cabin": "ECONOMY", "flexible": True},
    "Niamh Nolan": {"cabin": "FIRST", "flexible": False},
    "Aled Lindsay": {"cabin": "BUSINESS", "flexible": False},
    "Chloe Chowdhury": {"cabin": "BUSINESS", "flexible": False},
    "Tariq Sutherland": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-05-26 11:50", "fare_cents": 11200}},
    "Sian Morrison": {"cabin": "ECONOMY", "flexible": False},
    "Stuart Achebe": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Yusuf Mensah": {"cabin": "PREMIUM_ECONOMY", "flexible": False, "work_only_date": "2025-10-09"},
    "Megan Quinn": {"cabin": "ECONOMY", "flexible": False},
    "Maya Sutherland": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-07-10 11:20", "fare_cents": 11200}},
    "Kwame Kaur": {"cabin": "ECONOMY", "flexible": False},
    "Owen Price": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-07-16"},
    "Sian Campbell": {"cabin": "ECONOMY", "flexible": False, "home": True},
    "Isla Sutherland": {"cabin": "ECONOMY", "flexible": False},
    "Maya Morrison": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
}
EXPECTED = solve("002", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
