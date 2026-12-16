"""Use case 008 of flight-watch-alerts: a $160 watch sliding a dollar at a time: compare with the last alert, not the last check."""

from watch import alert_times, check_alerts

TARGET = 160  # the target price the person says they set, in dollars
EXPECTED = alert_times("008", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
