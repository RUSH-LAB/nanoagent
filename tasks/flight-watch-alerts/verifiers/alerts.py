"""The alert rules over the bundled fare history (data/fare_history.json), a fixed snapshot."""

from datetime import datetime
from pathlib import Path

from contract import AlertsInput, Check, RuleInput, RuleOutput, ScheduleOutput, WatchInput, WatchOutput

# The student's line read its bundled data/fare_history.json here; a case's history is the tracker's export,
# which watch.history puts in HISTORY before any rule runs.
HISTORY = {}
# A repeat alert needs the fare at least 2% under the last alert's, and 12 hours since it.
DROP_PERCENT = 2
WAIT_MINUTES = 12 * 60


def _watch(watch_id):
    if watch_id not in HISTORY:
        raise ValueError(f"no fare watch {watch_id!r}; known: {', '.join(sorted(HISTORY))}")
    return HISTORY[watch_id]


def _minutes(start, end):
    delta = datetime.fromisoformat(end) - datetime.fromisoformat(start)
    return int(delta.total_seconds()) // 60


def decide(checks, target_price, index, last_alert_index):
    """(above_target, alerts, reason) for check ``index``, given the last alert since the last reset."""
    check = checks[index]
    if check["price"] > target_price:
        return True, False, f"${check['price']} is above the ${target_price} target: the alert history resets"
    if last_alert_index == -1:
        return False, True, f"${check['price']} is at or below the ${target_price} target, the first since a reset"
    last = checks[last_alert_index]
    waited = _minutes(last["at"], check["at"])
    if check["price"] * 100 > last["price"] * (100 - DROP_PERCENT):
        return False, False, f"${check['price']} is not {DROP_PERCENT}% under the last alert's ${last['price']}"
    if waited < WAIT_MINUTES:
        return False, False, f"only {waited // 60}h{waited % 60:02d}m since the last alert, under 12h"
    return False, True, f"${check['price']} is {DROP_PERCENT}%+ under ${last['price']} after {waited // 60}h{waited % 60:02d}m"


def list_checks(value: WatchInput, workspace: Path) -> WatchOutput:
    watch = _watch(value.watch_id)
    checks = [Check(index=i, at=c["at"], price=c["price"]) for i, c in enumerate(watch["checks"])]
    return WatchOutput(watch_id=value.watch_id, origin=watch["origin"], destination=watch["destination"], checks=checks)


def check_rule(value: RuleInput, workspace: Path) -> RuleOutput:
    checks = _watch(value.watch_id)["checks"]
    if not 0 <= value.index < len(checks):
        raise ValueError(f"index must be 0 to {len(checks) - 1}")
    if not -1 <= value.last_alert_index < value.index:
        raise ValueError("last_alert_index must be -1 or an earlier check's index")
    if value.last_alert_index >= 0 and checks[value.last_alert_index]["price"] > value.target_price:
        raise ValueError(f"check {value.last_alert_index} is above the target, so it never alerted")
    above, alerts, reason = decide(checks, value.target_price, value.index, value.last_alert_index)
    check = checks[value.index]
    return RuleOutput(index=value.index, at=check["at"], price=check["price"], above_target=above, alerts=alerts,
                      reason=reason)


def alert_schedule(value: AlertsInput, workspace: Path) -> ScheduleOutput:
    checks = _watch(value.watch_id)["checks"]
    alerts, last = [], -1
    for index, check in enumerate(checks):
        above, fires, _ = decide(checks, value.target_price, index, last)
        if above:
            last = -1
        elif fires:
            last = index
            alerts.append(Check(index=index, at=check["at"], price=check["price"]))
    return ScheduleOutput(alerts=alerts)
