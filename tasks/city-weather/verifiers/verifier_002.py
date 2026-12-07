"""Use case 002 of city-weather: precipitation_mm at_least 20 on 2025-07-20, for the desk's cities."""

from screen import check_answer, screened

# Each city's precipitation_sum on 2025-07-20 (its local day) as Open-Meteo's archive gave it, saved once by
# fetch.py in the task's generator folder.
VALUES = {
    'Amsterdam': 17.8,
    'Athens': 0.0,
    'Auckland': 1.3,
    'Bangkok': 8.2,
    'Beijing': 27.1,
    'Berlin': 0.0,
    'Buenos Aires': 0.0,
    'Cairo': 0.0,
    'Cape Town': 0.0,
    'Chicago': 6.9,
    'Delhi': 0.0,
    'Dubai': 0.0,
    'Hong Kong': 85.7,
    'Honolulu': 0.3,
    'Istanbul': 0.0,
    'Jakarta': 2.2,
    'Lagos': 1.0,
    'Lima': 0.0,
    'London': 2.7,
    'Los Angeles': 0.0,
    'Madrid': 0.0,
    'Mexico City': 14.2,
    'Moscow': 0.6,
    'Mumbai': 12.3,
    'Nairobi': 0.0,
    'New York': 4.1,
    'Paris': 16.7,
    'Rome': 0.4,
    'San Francisco': 0.0,
    'Santiago': 0.0,
    'Sao Paulo': 0.0,
    'Seattle': 0.0,
    'Seoul': 22.4,
    'Shanghai': 0.5,
    'Singapore': 5.2,
    'Stockholm': 0.0,
    'Sydney': 0.0,
    'Tokyo': 0.0,
    'Toronto': 2.4,
    'Vancouver': 0.0,
}
EXPECTED = screened(VALUES, "at_least", 20.0)


def check(run):
    return check_answer(run, EXPECTED)
