"""Use case 005 of weather-alert: 2025-06-18, any of ['min_temp < 0', 'wind >= 8']."""

from weather import alert_lines, check_alerts

# Each city's local day on 2025-06-18 from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
    ['Santiago', 24, 16.2, 0.0, 0.0, 8.5, 1572.0, 24, []],
    ['Buenos Aires', 24, 14.5, 6.8, 0.0, 18.2, 1944.0, 24, []],
    ['Cape Town', 24, 16.3, 11.8, 3.1, 13.8, 1914.0, 24, []],
    ['Perth', 24, 18.8, 16.6, 25.0, 31.5, 2092.0, 24, []],
    ['Sydney', 24, 16.5, 2.0, 0.0, 8.5, 1700.0, 24, []],
    ['Auckland', 24, 14.6, 9.3, 0.0, 9.3, 1915.0, 24, []],
]
CONDITIONS = ['min_temp < 0', 'wind >= 8']
MATCH = "any"
UNITS = ('C', 'ms', 'mm')  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
