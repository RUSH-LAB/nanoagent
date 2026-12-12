"""Use case 008 of alaska-aam60-flight-policy: federal funds to Frankfurt: Condor's nonstop is confirmed covered by an Open Skies agreement and Air Canada's cheaper routing is not, so Condor's economy fare beats the U.S. flag carriers."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "FRA", "+40d>mon>work", federal=True, open_skies=("Condor",))
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
