"""Use case 005 of njc-cabin-meal-allowance: Hawaii is outside the continental USA: business, and the Hawaii row."""

from njc import answer, check_answer

# The trip as the prompt states it; the flights are the case's itinerary.csv.
EXPECTED = answer("005", place='Hawaii, United States', in_canada_or_continental_usa=False, accommodation='commercial',
                  status_days=[('06:30', None, ['lunch']), (None, None, []), (None, None, ['breakfast']), (None, None, []), (None, '15:00', ['breakfast'])])


def check(run):
    return check_answer(run, EXPECTED)
