"""Use case 005 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Rory Campbell": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-07-02 11:20", "fare_cents": 11200}},
}
EXPECTED = solve("005", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
