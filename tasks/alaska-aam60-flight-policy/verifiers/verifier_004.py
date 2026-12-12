"""Use case 004 of alaska-aam60-flight-policy: travel to Denver approved by the agency and the Governor's Office, with the commissioner's designee's approval, which every trip needs, still pending."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "DEN", "+14d>mon>work", approvals=("agency", "governor"))
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
