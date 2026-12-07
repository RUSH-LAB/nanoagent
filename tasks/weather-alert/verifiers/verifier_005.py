"""Use case 005 of weather-alert: 2025-06-14, any of ['min_temp < 0', 'wind >= 8']."""

from weather import alert_lines, check_alerts

# Each city's local day on 2025-06-14 from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
    ['Santiago', 24, 16.2, -0.6, 0.0, 11.7, 1386.0, 24, []],
    ['Buenos Aires', 24, 13.1, 10.2, 17.0, 29.7, 2179.0, 24, []],
    ['Cape Town', 24, 25.1, 8.1, 0.0, 20.2, 1472.0, 24, []],
    ['Perth', 24, 18.2, 9.1, 0.5, 14.7, 1901.0, 24, []],
    ['Sydney', 24, 16.6, 7.3, 0.8, 13.5, 1981.0, 24, []],
    ['Auckland', 24, 15.8, 11.2, 2.8, 16.2, 2174.0, 24, []],
]
CONDITIONS = ['min_temp < 0', 'wind >= 8']
MATCH = "any"
UNITS = ('C', 'ms', 'mm')  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
