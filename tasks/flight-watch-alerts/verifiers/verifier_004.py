"""Use case 004 of flight-watch-alerts: the student's fare watch IAH-ORD-JAN."""

from watch import alert_times, check_alerts

TARGET = 150  # the target price the person says they set, in dollars
EXPECTED = alert_times("004", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
