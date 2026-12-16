"""Use case 003 of travel-planning: hotels outside Montreal listed first."""

from trip import check_answer, expected

# The trip as the message describes it: destination, budget, currency, the flight wanted, nights, the flights (number, price) and hotels (name, city, nightly price) in the order listed.
EXPECTED = expected("Montreal", 900, "CAD", "AC 404", 2, [("AC 404", 260), ("PD 210", 180)], [("Laval Inn", "Laval", 95), ("Longueuil Suites", "Longueuil", 110), ("Vieux-Port Hotel", "Montreal", 340), ("Plateau B&B", "Montreal", 295)])


def check(run):
    return check_answer(run, EXPECTED)
