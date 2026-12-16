"""Use case 009 of flight-watch-alerts: a $129 watch bouncing around the target: every fare above it re-arms the alert."""

from watch import alert_times, check_alerts

TARGET = 129  # the target price the person says they set, in dollars
EXPECTED = alert_times("009", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
