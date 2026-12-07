"""Use case 003 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

# What each traveller's request says: the cabin asked for, whether the date can move and, when it says so, a trip home
# in the middle of a posting, the work-only date and the train that could replace the first flight (airport, arrival
# in local time, fare in pence). An airline or an open return asked for never changes the decision, so neither is here.
FACTS = {
    "Stuart Lennox": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-10-03 11:20", "fare_cents": 11200}},
    "Freya Owusu": {"cabin": "ECONOMY", "flexible": False, "train": {"airport": "LHR", "arrives": "2025-09-09 11:50", "fare_cents": 11200}},
    "Megan Doyle": {"cabin": "ECONOMY", "flexible": True},
    "Aled Jenkins": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Hamish Rennie": {"cabin": "ECONOMY", "flexible": False},
    "Ravi Chowdhury": {"cabin": "PREMIUM_ECONOMY", "flexible": False, "work_only_date": "2025-05-26"},
    "Ewan Fraser": {"cabin": "ECONOMY", "flexible": False, "work_only_date": "2025-06-01"},
    "Kirsty McAllister": {"cabin": "ECONOMY", "flexible": False},
    "Grace Osei": {"cabin": "ECONOMY", "flexible": False},
    "Aled Llewellyn": {"cabin": "FIRST", "flexible": False},
    "Fiona Sutherland": {"cabin": "BUSINESS", "flexible": False},
    "Leila Price": {"cabin": "BUSINESS", "flexible": False},
    "Orla Byrne": {"cabin": "ECONOMY", "flexible": False},
    "Neil Lindsay": {"cabin": "PREMIUM_ECONOMY", "flexible": False},
    "Ravi Iqbal": {"cabin": "ECONOMY", "flexible": False, "home": True},
}
EXPECTED = solve("003", FACTS)


def check(run):
    return check_decisions(run, EXPECTED)
