"""Use case 001 of city-weather: temperature_max_c at_least 32 on 2025-01-15, for the cities the prompt names."""

from screen import check_answer, screened

# Each city's temperature_2m_max on 2025-01-15 (its local day) as Open-Meteo's archive gave it at the city's first
# geocoding result, saved once by fetch.py in the task's generator folder.
VALUES = {
    'Bangkok': 34.6,
    'Buenos Aires': 32.4,
    'Santiago': 32.0,
    'Jakarta': 32.0,
    'Lagos': 31.8,
    'Mumbai': 30.2,
    'Singapore': 29.0,
    'Sydney': 28.2,
    'Dubai': 25.1,
}
EXPECTED = screened(VALUES, "at_least", 32.0)


def check(run):
    return check_answer(run, EXPECTED)
