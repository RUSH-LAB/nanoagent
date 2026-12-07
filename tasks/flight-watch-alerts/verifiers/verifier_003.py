"""Use case 003 of flight-watch-alerts: the student's fare watch AUS-SEA-FEB."""

from watch import alert_times, check_alerts

TARGET = 300  # the target price the person says they set, in dollars
EXPECTED = alert_times("003", "fare_history.csv", TARGET)


def check(run):
    return check_alerts(run, EXPECTED)
