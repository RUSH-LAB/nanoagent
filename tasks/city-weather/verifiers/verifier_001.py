"""Use case 001 of city-weather: temperature_max_c at_least 32 on 2025-01-15, for the desk's cities."""

from screen import check_answer, screened

# Each city's temperature_2m_max on 2025-01-15 (its local day) as Open-Meteo's archive gave it, saved once by
# fetch.py in the task's generator folder.
VALUES = {
    'Amsterdam': 8.8,
    'Athens': 10.6,
    'Auckland': 24.3,
    'Bangkok': 34.6,
    'Beijing': 0.9,
    'Berlin': 4.2,
    'Buenos Aires': 32.4,
    'Cairo': 22.1,
    'Cape Town': 20.9,
    'Chicago': -7.4,
    'Delhi': 18.4,
    'Dubai': 24.3,
    'Hong Kong': 21.4,
    'Honolulu': 27.3,
    'Istanbul': 7.9,
    'Jakarta': 32.0,
    'Lagos': 33.3,
    'Lima': 24.2,
    'London': 10.0,
    'Los Angeles': 21.2,
    'Madrid': 9.1,
    'Mexico City': 23.1,
    'Moscow': 1.5,
    'Mumbai': 30.2,
    'Nairobi': 25.3,
    'New York': -1.0,
    'Paris': 5.6,
    'Rome': 8.0,
    'San Francisco': 16.4,
    'Santiago': 32.0,
    'Sao Paulo': 28.7,
    'Seattle': 7.2,
    'Seoul': -2.5,
    'Shanghai': 7.2,
    'Singapore': 30.0,
    'Stockholm': 2.6,
    'Sydney': 28.2,
    'Tokyo': 12.1,
    'Toronto': -3.5,
    'Vancouver': 7.7,
}
EXPECTED = screened(VALUES, "at_least", 32.0)


def check(run):
    return check_answer(run, EXPECTED)
