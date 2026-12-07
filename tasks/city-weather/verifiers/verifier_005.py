"""Use case 005 of city-weather: precipitation_mm at_least 25 on 2025-03-03, for the desk's cities."""

from screen import check_answer, screened

# Each city's precipitation_sum on 2025-03-03 (its local day) as Open-Meteo's archive gave it, saved once by
# fetch.py in the task's generator folder.
VALUES = {
    'Amsterdam': 0.0,
    'Athens': 5.5,
    'Auckland': 0.2,
    'Bangkok': 0.0,
    'Beijing': 0.0,
    'Berlin': 0.0,
    'Buenos Aires': 89.5,
    'Cairo': 0.0,
    'Cape Town': 0.0,
    'Chicago': 0.0,
    'Delhi': 0.0,
    'Dubai': 0.0,
    'Hong Kong': 0.2,
    'Honolulu': 0.0,
    'Istanbul': 1.7,
    'Jakarta': 22.7,
    'Lagos': 4.4,
    'Lima': 0.0,
    'London': 0.0,
    'Los Angeles': 0.0,
    'Madrid': 14.5,
    'Mexico City': 0.2,
    'Moscow': 1.2,
    'Mumbai': 0.0,
    'Nairobi': 0.0,
    'New York': 0.0,
    'Paris': 0.0,
    'Rome': 0.0,
    'San Francisco': 0.0,
    'Santiago': 0.0,
    'Sao Paulo': 0.0,
    'Seattle': 0.4,
    'Seoul': 9.8,
    'Shanghai': 4.7,
    'Singapore': 1.1,
    'Stockholm': 0.0,
    'Sydney': 1.6,
    'Tokyo': 29.5,
    'Toronto': 0.0,
    'Vancouver': 0.2,
}
EXPECTED = screened(VALUES, "at_least", 25.0)


def check(run):
    return check_answer(run, EXPECTED)
