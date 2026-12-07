"""Use case 004 of njc-cabin-meal-allowance: exactly nine hours does not exceed the threshold, and 12:01 and 17:59 miss lunch and dinner."""

from njc import answer, check_answer

# The trip as the prompt states it; the flights are the case's itinerary.csv.
EXPECTED = answer("004", place='Paris, France', in_canada_or_continental_usa=False, accommodation='commercial',
                  status_days=[('12:01', None, ['dinner']), (None, None, ['breakfast']), (None, None, ['lunch']), (None, '17:59', ['lunch'])])


def check(run):
    return check_answer(run, EXPECTED)
