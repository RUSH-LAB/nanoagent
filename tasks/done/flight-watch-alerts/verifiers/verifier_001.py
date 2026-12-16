"""Use case 001 of flight-watch-alerts: a $250 watch whose fare touches the target, then drifts down in small steps."""

from watch import alert_times, check_alerts

TARGET = 250  # the target price the person says they set, in dollars
EXPECTED = alert_times("001", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
