"""Use case 004 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Callum Iqbal": {"cabin": "BUSINESS", "flexible": False},
    "Amelia Owusu": {"cabin": "ECONOMY", "flexible": False},
    "Nikhil Bhatt": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-07-20"},
    "Arjun Hussain": {"cabin": "ECONOMY", "flexible": False},
    "Lucy Duffy": {"cabin": "FIRST", "flexible": False},
    "Aled Rees": {"cabin": "ECONOMY", "flexible": False, "home": True},
    "Ffion Sutherland": {"cabin": "ECONOMY", "flexible": False},
    "Ffion Mensah": {"cabin": "BUSINESS", "flexible": False},
    "Ravi Fraser": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Bronwen Mahmood": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-10-10 11:50", "fare_cents": 11200}},
    "Stuart Kerr": {"cabin": "PREMIUM_ECONOMY", "flexible": False, "work_only_date": "2025-10-04"},
    "Freya Hussain": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Freya Baird": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-09-18 11:20", "fare_cents": 11200}},
    "Sian Lindsay": {"cabin": "ECONOMY", "flexible": True},
    "Leah McAllister": {"cabin": "ECONOMY", "flexible": False},
}
EXPECTED = solve("004", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
