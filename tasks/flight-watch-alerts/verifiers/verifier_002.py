"""Use case 002 of flight-watch-alerts: a $200 watch where a repeat alert comes exactly 2% lower and exactly 12 hours later."""

from watch import alert_times, check_alerts

TARGET = 200  # the target price the person says they set, in dollars
EXPECTED = alert_times("002", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
