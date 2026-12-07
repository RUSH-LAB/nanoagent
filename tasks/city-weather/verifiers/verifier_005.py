"""Use case 005 of city-weather: precipitation_mm at_least 5 on 2025-03-03, for the cities the prompt names."""

from screen import check_answer, screened

# Each city's precipitation_sum on 2025-03-03 (its local day) as Open-Meteo's archive gave it at the city's first
# geocoding result, saved once by fetch.py in the task's generator folder.
VALUES = {
    'Buenos Aires': 89.5,
    'Tokyo': 29.5,
    'Jakarta': 22.7,
    'Madrid': 14.5,
    'Shanghai': 10.7,
    'Seoul': 9.8,
    'Athens': 5.5,
    'Istanbul': 1.8,
    'Sydney': 1.6,
    'Singapore': 0.9,
}
EXPECTED = screened(VALUES, "at_least", 5.0)


def check(run):
    return check_answer(run, EXPECTED)
