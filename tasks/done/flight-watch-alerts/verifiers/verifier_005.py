"""Use case 005 of flight-watch-alerts: a $205 watch with a repeat alert 12 hours later across a month end."""

from watch import alert_times, check_alerts

TARGET = 205  # the target price the person says they set, in dollars
EXPECTED = alert_times("005", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
