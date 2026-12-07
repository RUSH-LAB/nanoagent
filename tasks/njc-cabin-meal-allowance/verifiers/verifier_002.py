"""Use case 002 of njc-cabin-meal-allowance: Alaska counts as continental USA: economy, and the Alaska row in US dollars."""

from njc import answer, check_answer

# The trip as the prompt states it; the flights are the case's itinerary.csv.
EXPECTED = answer("002", place='Alaska', in_canada_or_continental_usa=True, accommodation='commercial',
                  status_days=[('06:00', None, ['lunch']), (None, None, []), (None, None, ['dinner']), (None, '00:00', [])])


def check(run):
    return check_answer(run, EXPECTED)
