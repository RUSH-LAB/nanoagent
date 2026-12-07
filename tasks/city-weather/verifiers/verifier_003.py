"""Use case 003 of city-weather: precipitation_mm at_least 10 on 2025-02-10, for the cities the prompt names."""

from screen import check_answer, screened

# Each city's precipitation_sum on 2025-02-10 (its local day) as Open-Meteo's archive gave it at the city's first
# geocoding result, saved once by fetch.py in the task's generator folder.
VALUES = {
    'Sydney': 15.1,
    'Auckland': 4.6,
    'Jakarta': 6.8,
    'Paris': 8.4,
    'London': 3.5,
    'Amsterdam': 2.6,
    'Seoul': 0.2,
    'Seattle': 0.2,
    'Vancouver': 0.0,
}
EXPECTED = screened(VALUES, "at_least", 10.0)


def check(run):
    return check_answer(run, EXPECTED)
