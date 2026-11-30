"""list_events, and the list-events task: the events are the bundled feed's after since, with a receipt of the whole feed."""

from pathlib import Path

from . import rules
from .checks import plain, read_json, result

RECEIPT_KEYS = ("feed", "since", "feed_sha256", "events", "written_at")


def receipt_path(workspace, feed, since):
    return Path(workspace) / rules.RECEIPTS / rules.receipt_name(feed, since)


def receipt_problem(receipt, feed, since):
    """What is wrong with ``receipt`` as list_events's record of reading ``feed`` after ``since``, or None."""
    if not isinstance(receipt, dict) or sorted(receipt) != sorted(RECEIPT_KEYS):
        return "the receipt does not hold exactly feed, since, feed_sha256, events and written_at"
    if receipt["feed"] != feed or receipt["since"] != since:
        return f"the receipt is for {receipt['feed']!r} after {receipt['since']!r}"
    problem = rules.stamp_problem(receipt["written_at"])
    if problem:
        return f"the receipt's written_at is not a UTC time: {problem}"
    events = receipt["events"]
    if not isinstance(events, list) or not all(
        isinstance(event, dict)
        and tuple(sorted(event)) == tuple(sorted(rules.EVENT_KEYS))
        and isinstance(event["seq"], int)
        and isinstance(event["at"], str)
        and isinstance(event["kind"], str)
        and all(event[key] is None or isinstance(event[key], str) for key in ("game", "home", "away", "new_date", "player", "team", "status"))
        and all(event[key] is None or (isinstance(event[key], int) and not isinstance(event[key], bool)) for key in ("home_score", "away_score"))
        for event in events
    ):
        return "the receipt's events are not event records"
    problem = rules.feed_problem(feed, events)
    if problem:
        return f"the receipt's events are not the bundled {feed}: {problem}"
    if receipt["feed_sha256"] != rules.sha256(events):
        return "the receipt's events do not match their own sha256"
    return None


def read_receipt(workspace, feed, since):
    """``(receipt, problem)``: the receipt list_events wrote for the feed and since, or why there is none."""
    path = receipt_path(workspace, feed, since)
    receipt = read_json(path)
    if receipt is None:
        return None, f"no readable receipt at {rules.RECEIPTS}/{path.name}: list_events was not called for this feed and since"
    problem = receipt_problem(receipt, feed, since)
    if problem:
        return None, f"the receipt {rules.RECEIPTS}/{path.name} was altered after list_events: {problem}"
    return receipt, None


def output_problem(given, made, workspace):
    for name in ("feed", "since"):
        if made[name] != given[name]:
            return f"the events are for {name} {made[name]!r}, not the requested {given[name]!r}"
    receipt, problem = read_receipt(workspace, given["feed"], given["since"])
    if problem:
        return problem
    if made["feed_sha256"] != receipt["feed_sha256"]:
        return "feed_sha256 is not the receipt's"
    if made["events"] != rules.after(receipt["events"], given["since"]):
        return "the events are not the receipt's events published strictly after since, in feed order"
    return None


def verify_input(value):
    problem = rules.stamp_problem(value.since)
    return result(False, f"since: {problem}") if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    problem = output_problem(plain(input_value), plain(output_value), workspace)
    if problem:
        return result(False, problem)
    return result(True, "the events are the bundled feed's after since", events=len(output_value.events))


def verify_task(arguments, output, reference, workspace):
    problem = output_problem(plain(arguments), plain(output), workspace)
    if problem:
        return result(False, problem)
    return result(True, f"the {len(output.events)} events of {output.feed.value} after {output.since} are listed, unchanged", events=len(output.events))
