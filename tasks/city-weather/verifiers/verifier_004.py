"""Use case 004 of city-weather: temperature_min_c at_most 0 on 2025-11-18, for the cities the prompt names."""

from screen import check_answer, screened

# Each city's temperature_2m_min on 2025-11-18 (its local day) as Open-Meteo's archive gave it at the city's first
# geocoding result, saved once by fetch.py in the task's generator folder.
VALUES = {
    'Dubai': 18.0,
    'London': -0.1,
    'Madrid': 4.9,
    'New York': 0.8,
    'Paris': -0.5,
    'Seoul': -2.9,
    'Singapore': 24.4,
    'Stockholm': -5.1,
    'Sydney': 14.1,
    'Tokyo': 6.8,
    'Toronto': 0.1,
}
EXPECTED = screened(VALUES, "at_most", 0.0)


def check(run):
    return check_answer(run, EXPECTED)
