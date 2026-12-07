"""Use case 004 of weather-alert: 2025-10-26, any of ['wind >= 25', 'humidity >= 90']."""

from weather import alert_lines, check_alerts

# Each city's local day on 2025-10-26 from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
    ['London', 25, 11.8, 4.6, 1.0, 25.4, 2051.0, 25, []],
    ['Madrid', 25, 17.8, 8.2, 3.8, 11.8, 1624.0, 25, []],
    ['Athens', 25, 24.1, 18.2, 0.0, 11.8, 1731.0, 25, []],
    ['Oslo', 25, 10.1, 6.3, 0.1, 6.7, 2300.0, 25, []],
    ['Reykjavik', 24, 1.9, -2.0, 8.1, 20.8, 2085.0, 24, []],
]
CONDITIONS = ['wind >= 25', 'humidity >= 90']
MATCH = "any"
UNITS = ('C', 'kmh', 'mm')  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
