"""Use case 002 of flight-watch-alerts: the student's fare watch HOU-LAX-NOV."""

from watch import alert_times, check_alerts

TARGET = 200  # the target price the person says they set, in dollars
EXPECTED = alert_times("002", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
