"""Use case 002 of city-weather: precipitation_mm at_least 20 on 2025-07-20, for the cities the prompt names."""

from screen import check_answer, screened

# Each city's precipitation_sum on 2025-07-20 (its local day) as Open-Meteo's archive gave it at the city's first
# geocoding result, saved once by fetch.py in the task's generator folder.
VALUES = {
    'Hong Kong': 85.7,
    'Beijing': 27.1,
    'Seoul': 22.4,
    'Tokyo': 0.0,
    'Amsterdam': 17.8,
    'London': 2.7,
    'Mexico City': 14.2,
    'Mumbai': 12.3,
    'Singapore': 10.9,
    'Chicago': 6.9,
}
EXPECTED = screened(VALUES, "at_least", 20.0)


def check(run):
    return check_answer(run, EXPECTED)
