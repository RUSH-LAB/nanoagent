"""Use case 003 of city-weather: precipitation_mm at_least 10 on 2025-02-10, for the desk's cities."""

from screen import check_answer, screened

# Each city's precipitation_sum on 2025-02-10 (its local day) as Open-Meteo's archive gave it, saved once by
# fetch.py in the task's generator folder.
VALUES = {
    'Amsterdam': 2.6,
    'Athens': 0.0,
    'Auckland': 4.6,
    'Bangkok': 0.0,
    'Beijing': 0.0,
    'Berlin': 0.0,
    'Buenos Aires': 0.0,
    'Cairo': 0.0,
    'Cape Town': 0.0,
    'Chicago': 0.0,
    'Delhi': 0.0,
    'Dubai': 0.0,
    'Hong Kong': 0.0,
    'Honolulu': 0.1,
    'Istanbul': 1.7,
    'Jakarta': 6.8,
    'Lagos': 2.8,
    'Lima': 0.0,
    'London': 3.5,
    'Los Angeles': 0.0,
    'Madrid': 0.1,
    'Mexico City': 0.0,
    'Moscow': 0.0,
    'Mumbai': 0.0,
    'Nairobi': 0.0,
    'New York': 0.0,
    'Paris': 12.1,
    'Rome': 0.0,
    'San Francisco': 0.0,
    'Santiago': 0.0,
    'Sao Paulo': 2.2,
    'Seattle': 0.2,
    'Seoul': 0.2,
    'Shanghai': 0.0,
    'Singapore': 0.3,
    'Stockholm': 0.0,
    'Sydney': 15.1,
    'Tokyo': 0.0,
    'Toronto': 0.0,
    'Vancouver': 0.0,
}
EXPECTED = screened(VALUES, "at_least", 10.0)


def check(run):
    return check_answer(run, EXPECTED)
