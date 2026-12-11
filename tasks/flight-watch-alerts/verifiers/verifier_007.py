"""Use case 007 of flight-watch-alerts: a $320 watch over leap day: 1.93% is not 2%, 11h59m is not 12h."""

from watch import alert_times, check_alerts

TARGET = 320  # the target price the person says they set, in dollars
EXPECTED = alert_times("007", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
