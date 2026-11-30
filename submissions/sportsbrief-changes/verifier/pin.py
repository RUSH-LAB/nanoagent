"""pin_changes, the brief-changes reference: its input is in range and its answer key follows the rules."""

from . import rules
from .checks import plain, result


def input_problem(value):
    problem = rules.stamp_problem(value.since)
    if problem:
        return f"since: {problem}"
    return rules.teams_problem([team.value for team in value.teams])


def key_problem(pin):
    """What is wrong with the plain answer key ``pin``, or None: its events are the bundled feed and
    its brief is what the rules give on them for its teams after its since."""
    problem = rules.stamp_problem(pin["since"]) or rules.teams_problem(pin["teams"])
    if problem:
        return f"the pinned task is not valid: {problem}"
    problem = rules.stamp_problem(pin["pinned_at"])
    if problem:
        return f"the pinned time is not a UTC time: {problem}"
    problem = rules.feed_problem(pin["feed"], pin["events"])
    if problem:
        return f"the pinned events are not the bundled {pin['feed']}: {problem}"
    if pin["feed_sha256"] != rules.sha256(pin["events"]):
        return "the pinned events do not match their own sha256"
    found = rules.brief(pin["events"], pin["teams"], pin["since"])
    if any(pin[name] != found[name] for name in ("finals", "schedule_changes", "availability", "unchanged")):
        return "the pinned brief is not what the rules give on the pinned events"
    return None


def verify_input(value):
    problem = input_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    given, pin = plain(input_value), plain(output_value)
    for name in ("feed", "teams", "since"):
        if pin[name] != given[name]:
            return result(False, f"the answer key's {name} is {pin[name]!r}, not the task's {given[name]!r}")
    problem = key_problem(pin)
    if problem:
        return result(False, problem)
    return result(
        True,
        "the answer key follows the rules",
        finals=len(pin["finals"]),
        schedule_changes=len(pin["schedule_changes"]),
        availability=len(pin["availability"]),
    )
