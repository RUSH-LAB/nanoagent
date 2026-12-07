"""Use case 004 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Callum Reid": {"cabin": "BUSINESS", "flexible": False},
    "Amelia Hart": {"cabin": "ECONOMY", "flexible": False},
    "Nikhil Bhatt": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-07-20"},
    "Sam Hussain": {"cabin": "ECONOMY", "flexible": False},
    "Lucy Carmichael": {"cabin": "FIRST", "flexible": False},
    "Tom Rees": {"cabin": "ECONOMY", "flexible": False, "home": True},
}
EXPECTED = solve("004", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
