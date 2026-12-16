"""Use case 001 of travel-planning: the first hotel that fits is neither the cheapest nor the dearest that fits."""

from trip import check_answer, expected

# The trip as the message describes it: destination, budget, currency, the flight wanted, nights, the flights (number, price) and hotels (name, city, nightly price) in the order listed.
EXPECTED = expected("Paris", 1800, "USD", "DL 264", 3, [("AF 23", 650), ("DL 264", 720)], [("Le Petit Louvre", "Paris", 280), ("Hôtel du Marais", "Paris", 340), ("Ibis Gare du Nord", "Paris", 190)])


def check(run):
    return check_answer(run, EXPECTED)
