"""Use case 003 of weather-alert: 2025-09-06, any of ['rain >= 1', 'humidity >= 90']."""

from weather import alert_lines, check_alerts

# Each city's local day on 2025-09-06 from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
    ['Bangkok', 24, 32.3, 26.2, 25.3, 9.3, 2054.0, 24, []],
    ['Jakarta', 24, 30.8, 24.5, 13.7, 8.1, 1955.0, 24, []],
    ['Singapore', 24, 30.8, 25.6, 2.5, 15.3, 1944.0, 24, []],
    ['Mumbai', 24, 27.4, 25.7, 16.0, 20.5, 2146.0, 24, []],
    ['Seoul', 24, 29.9, 25.0, 24.4, 20.1, 2183.0, 24, []],
    ['Tokyo', 24, 31.2, 22.6, 0.0, 18.2, 1769.0, 24, []],
]
CONDITIONS = ['rain >= 1', 'humidity >= 90']
MATCH = "any"
UNITS = ('C', 'kmh', 'in')  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
