"""Use case 003 of njc-cabin-meal-allowance: a five-hour connection is not an overnight stop, so business on both legs."""

from njc import answer, check_answer

# The trip as the prompt states it; the flights are the case's itinerary.csv.
EXPECTED = answer("003", place='Nairobi, Kenya', in_canada_or_continental_usa=False, accommodation='commercial',
                  status_days=[('18:00', None, []), (None, None, ['breakfast', 'dinner']), (None, None, []), (None, None, []), (None, '06:40', [])])


def check(run):
    return check_answer(run, EXPECTED)
