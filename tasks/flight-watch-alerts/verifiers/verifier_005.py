"""Use case 005 of flight-watch-alerts: the student's fare watch DFW-BOS-LEAP."""

from watch import alert_times, check_alerts

TARGET = 205  # the target price the person says they set, in dollars
EXPECTED = alert_times("005", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
