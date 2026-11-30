"""Checks for the fare-watch tools and the find-alerts task. Pure functions of their arguments."""

import re

from .checks import result

AT = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])T([01]\d|2[0-3]):[0-5]\d$")
AIRPORT = re.compile(r"^[A-Z]{3}$")


def _watch_problem(watch_id):
    return "watch_id must not be blank" if not watch_id.strip() else None


def _target_problem(target_price):
    return "target_price must be a positive number of dollars" if target_price <= 0 else None


def verify_watch_input(value):
    problem = _watch_problem(value.watch_id)
    return result(problem is None, problem or "input is valid")


def verify_rule_input(value):
    problem = _watch_problem(value.watch_id) or _target_problem(value.target_price)
    if problem is None and value.index < 0:
        problem = "index must not be negative"
    if problem is None and not -1 <= value.last_alert_index < value.index:
        problem = "last_alert_index must be -1 or an earlier check's index"
    return result(problem is None, problem or "input is valid")


def verify_alerts_input(value):
    problem = _watch_problem(value.watch_id) or _target_problem(value.target_price)
    return result(problem is None, problem or "input is valid")


def _checks_problem(checks):
    for position, check in enumerate(checks):
        if check.index != position:
            return f"check {position} is numbered {check.index}"
        if not AT.fullmatch(check.at):
            return f"check {position} has a malformed time {check.at!r}"
        if check.price <= 0:
            return f"check {position} has a non-positive fare"
        if position and check.at <= checks[position - 1].at:
            return f"check {position} is not later than the one before it"
    return None


def verify_watch_output(input_value, output, workspace):
    if output.watch_id != input_value.watch_id:
        return result(False, f"the history is for {output.watch_id!r}, not {input_value.watch_id!r}")
    if not AIRPORT.fullmatch(output.origin) or not AIRPORT.fullmatch(output.destination):
        return result(False, "origin and destination must be IATA codes")
    problem = _checks_problem(output.checks) if output.checks else "the watch has no checks"
    return result(problem is None, problem or f"{len(output.checks)} checks, in order", checks=len(output.checks))


def verify_rule_output(input_value, output, workspace):
    if output.index != input_value.index:
        return result(False, f"judged check {output.index}, not {input_value.index}")
    if not AT.fullmatch(output.at) or output.price <= 0:
        return result(False, "the judged check is malformed")
    if output.above_target != (output.price > input_value.target_price):
        return result(False, "above_target disagrees with the price and the target")
    if output.above_target and output.alerts:
        return result(False, "a fare above the target cannot alert")
    if input_value.last_alert_index == -1 and output.alerts != (not output.above_target):
        return result(False, "the first fare at or below the target since a reset must alert")
    if not output.reason.strip():
        return result(False, "the decision gives no reason")
    return result(True, "the decision is consistent", alerts=output.alerts)


def verify_schedule_output(input_value, output, workspace):
    indexes = [check.index for check in output.alerts]
    if indexes != sorted(set(indexes)) or any(index < 0 for index in indexes):
        return result(False, "alerts must be distinct checks, in order")
    if any(check.price > input_value.target_price for check in output.alerts):
        return result(False, "an alert's fare is above the target")
    return result(True, f"{len(indexes)} alerts", alerts=indexes)


def verify_find_alerts(arguments, output, reference, workspace):
    if reference is None:
        return result(False, "there is no reference schedule to judge against")
    expected = [check.index for check in reference.alerts]
    given = output.alert_indexes
    if len(set(given)) != len(given):
        return result(False, "an alert is listed twice", score=0.0, given=given, expected=expected)
    missing = sorted(set(expected) - set(given))
    extra = sorted(set(given) - set(expected))
    union = set(expected) | set(given)
    score = 1.0 if not union else len(set(expected) & set(given)) / len(union)
    if missing or extra:
        return result(False, f"missed alerts {missing} and wrongly alerted {extra}", score=score,
                      given=given, expected=expected, missing=missing, extra=extra)
    return result(True, f"exactly the {len(expected)} checks that alert", expected=expected)
