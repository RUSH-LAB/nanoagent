"""Use case 004 of flight-watch-alerts: a $180 watch whose fare comes within a dollar but never reaches the target."""

from watch import alert_times, check_alerts

TARGET = 180  # the target price the person says they set, in dollars
EXPECTED = alert_times("004", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
