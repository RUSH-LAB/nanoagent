"""Use case 001 of weather-alert: 2025-09-04, all of ['max_temp >= 95', 'humidity >= 50']."""

from weather import alert_lines, check_alerts

# Each city's local day on 2025-09-04 from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
    ['Phoenix', 24, 35.0, 24.9, 0.8, 14.9, 1245.0, 24, []],
    ['Houston', 24, 33.7, 22.8, 0.0, 13.8, 1818.0, 24, []],
    ['Denver', 24, 30.2, 13.7, 0.0, 19.2, 908.0, 24, []],
    ['Mexico City', 24, 23.7, 14.2, 5.0, 8.7, 1941.0, 24, []],
    ['Toronto', 24, 18.8, 10.8, 13.4, 20.8, 1813.0, 24, []],
    ['Vancouver', 24, 23.6, 15.6, 0.0, 7.2, 2066.0, 24, []],
    ['Cairo', 24, 35.0, 23.4, 0.0, 14.7, 1373.0, 24, []],
]
CONDITIONS = ['max_temp >= 95', 'humidity >= 50']
MATCH = "all"
UNITS = ('F', 'mph', 'in')  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
