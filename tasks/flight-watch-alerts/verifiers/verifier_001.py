"""Use case 001 of flight-watch-alerts: the student's fare watch IAH-JFK-DEC."""

from watch import alert_times, check_alerts

TARGET = 250  # the target price the person says they set, in dollars
EXPECTED = alert_times("001", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
