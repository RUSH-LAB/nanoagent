"""Use case 010 of flight-watch-alerts: a $780 watch across New Year and leap day: the 2% line to the dollar, exactly 12 hours."""

from watch import alert_times, check_alerts

TARGET = 780  # the target price the person says they set, in dollars
EXPECTED = alert_times("010", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
