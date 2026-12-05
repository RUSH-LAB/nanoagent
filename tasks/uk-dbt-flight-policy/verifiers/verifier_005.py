"""Use case 005 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Rory Campbell": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-07-02 11:20", "fare_cents": 11200}},
    "Chloe Pritchard": {"cabin": "ECONOMY", "flexible": False},
    "Grace Price": {"cabin": "BUSINESS", "flexible": False},
    "Niamh Llewellyn": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-05-23"},
    "Niamh Evans": {"cabin": "FIRST", "flexible": False},
    "Kofi Morrison": {"cabin": "ECONOMY", "flexible": False},
    "Owen Patel": {"cabin": "ECONOMY", "flexible": False},
    "Owen Evans": {"cabin": "ECONOMY", "flexible": True},
    "Niamh Doherty": {"cabin": "ECONOMY", "flexible": False},
    "Bronwen Gallagher": {"cabin": "ECONOMY", "flexible": False, "home": True},
    "Owen Mahmood": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Aled Evans": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-10-10 11:50", "fare_cents": 11200}},
    "Callum Rees": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Niamh Shah": {"cabin": "BUSINESS", "flexible": False},
    "Ffion Pritchard": {"cabin": "PREMIUM_ECONOMY", "flexible": False, "work_only_date": "2025-08-17"},
}
EXPECTED = solve("005", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
