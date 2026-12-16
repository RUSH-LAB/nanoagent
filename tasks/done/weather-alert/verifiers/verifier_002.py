"""Use case 002 of weather-alert: 2025-04-15, any of ['wind >= 25']."""

from weather import alert_lines, check_alerts

# Each city's local day on 2025-04-15 from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
    ['Tokyo', 24, 19.5, 10.6, 0.8, 40.2, 1431.0, 24, []],
    ['Seoul', 24, 13.5, 1.4, 0.0, 21.0, 1819.0, 24, []],
    ['Sydney', 24, 22.2, 16.6, 2.2, 20.7, 1719.0, 24, []],
    ['Auckland', 24, 20.9, 17.0, 0.0, 32.6, 1982.0, 24, []],
    ['Singapore', 24, 31.4, 25.5, 17.9, 8.5, 2073.0, 24, []],
    ['Perth', 24, 23.9, 16.4, 0.0, 22.5, 1660.0, 24, []],
]
CONDITIONS = ['wind >= 25']
MATCH = "any"
UNITS = ('C', 'mph', 'mm')  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
