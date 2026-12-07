"""Use case 005 of alaska-aam60-flight-policy: an Alaska Airlines e-certificate from a cancelled state ticket makes
that airline's fare the cheapest to the state, though the traveller would rather keep it."""

from booking import dated, answers, certificate, check_answer, search_results, sign_off, trip
from contract import Purpose, Relation

TRIP = trip(
    "ANC", "SEA", dated("+13d>tue>work"), dated("+0d"),
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, dated("-7d")), sign_off(Relation.DEPUTY_COMMISSIONER, dated("-6d")),
     sign_off(Relation.GOVERNORS_OFFICE, dated("-2d"))],
    purpose_kind=Purpose.SITE_VISIT, must_arrive_by=dated("+13d>tue>work") + " 16:00",
    e_certificates=[certificate("Alaska Airlines", 90)],
)
OFFERS = search_results("005")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
