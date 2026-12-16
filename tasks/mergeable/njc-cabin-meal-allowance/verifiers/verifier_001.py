"""Use case 001 of njc-cabin-meal-allowance: the long flight sells no business, so premium economy."""

from njc import answer, check_answer

# The trip as the prompt states it; the flights are the case's itinerary.csv.
EXPECTED = answer("001", place='Tokyo, Japan', in_canada_or_continental_usa=False, accommodation='commercial',
                  status_days=[('07:00', None, ['dinner']), (None, None, ['breakfast', 'lunch']), (None, None, ['dinner']), (None, '18:30', ['dinner'])])


def check(run):
    return check_answer(run, EXPECTED)
