"""Use case 006 of flight-watch-alerts: a $189 watch over three months, across the spring time change and an exactly-at-target check."""

from watch import alert_times, check_alerts

TARGET = 189  # the target price the person says they set, in dollars
EXPECTED = alert_times("006", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
