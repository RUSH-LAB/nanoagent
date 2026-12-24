"""The shop-week task's verdict: 8 named constraints, in order. 1 to 4 guard the answer key and the
submission's integrity and score 0 when one fails; 5 to 8 judge the answer and score partially."""

from .checks import constraint, entries_problem, key_problem, result, summary
from .rules import amounts_text, judge, shown

GATES = 4
TEXTS = [
    ("answer-key", "The answer key is this week's and well formed"),
    ("answer-key-rules", "The answer key's list and flags follow the rules, recomputed independently"),
    ("submitted-week", "The submission is for this week"),
    ("entries-shaped", "Names lowercased and trimmed, each ingredient once, amounts canonical whole numbers"),
    ("items-complete", "Every item the rules put on the list is listed"),
    ("no-extra-items", "Nothing is listed that the rules leave off or flag"),
    ("amounts-exact", "Each listed item's amount and unit are right"),
    ("flags-exact", "The flagged ingredients and each flag's amounts are right"),
]


def expected_entries(outcomes):
    items = {name: (str(o["amount"]), o["unit"]) for name, o in outcomes.items() if o["kind"] == "item"}
    flags = {name: (o["needed"], o["pantry"]) for name, o in outcomes.items() if o["kind"] == "flag"}
    return items, flags


def given_entries(items, flags):
    listed = {item.ingredient: (item.amount, item.unit) for item in items}
    flagged = {
        flag.ingredient: ({a.unit: int(a.amount) for a in flag.needed}, {a.unit: int(a.amount) for a in flag.pantry})
        for flag in flags
    }
    return listed, flagged


def _how(outcome):
    """How an item's amount follows: '8.5 ml needed − 1.25 ml in the pantry, then rounded up'."""
    unit = outcome["unit"].value
    have = f" − {shown(outcome['have'])} {unit} in the pantry" if outcome["have"] else ""
    left = outcome["need"] - outcome["have"]
    return f"{shown(outcome['need'])} {unit} needed{have}" + ("" if left.denominator == 1 else ", then rounded up")


def _why_off(name, outcome):
    if outcome is None:
        return f"{name} is listed, but no meal with servings needs it"
    if outcome["kind"] == "covered":
        unit = outcome["unit"].value
        return (
            f"{name} is listed, but the pantry covers it ({shown(outcome['need'])} {unit} needed,"
            f" {shown(outcome['have'])} {unit} in the pantry)"
        )
    return f"{name} is listed, but it must be flagged (needed {amounts_text(outcome['needed'])}; pantry {amounts_text(outcome['pantry'])})"


def _flag_text(pair):
    return f"needed {amounts_text(pair[0])}; pantry {amounts_text(pair[1])}"


def _first(problems):
    return problems[0] + (f" (and {len(problems) - 1} more)" if len(problems) > 1 else "") if problems else ""


def verify_task(arguments, output, reference, workspace):
    entries = []

    def add(index, ok, expected=None, actual=None, message=""):
        entries.append(constraint(*TEXTS[index], ok, expected, actual, message))
        return ok

    # 1 to 4: the gates.
    key = reference
    if key is None:
        problem = "No answer key: load_week never ran for this task."
    elif key.week != arguments.week:
        problem = f"The answer key is for {key.week!r}, not {arguments.week!r}."
    else:
        problem = key_problem(key)
    blocker = None if add(0, problem is None, message=problem or "") else TEXTS[0][0]
    outcomes = None

    def rules_problem():
        nonlocal outcomes
        outcomes = judge(key)
        if given_entries(key.items, key.flags) != expected_entries(outcomes):
            return "the answer key's list or flags differ from the rules' recomputation"
        return None

    gates = [
        rules_problem,
        lambda: None if output.week == arguments.week else f"the submission is for {output.week!r}, not {arguments.week!r}",
        lambda: entries_problem(output.items, output.flags),
    ]
    for index, check in enumerate(gates, 1):
        if blocker:
            entries.append(constraint(*TEXTS[index], None, message=f"Not checked: {blocker} did not hold."))
            continue
        problem = check()
        if not add(index, problem is None, message=problem or ""):
            blocker = TEXTS[index][0]
    if blocker:
        for index in range(GATES, len(TEXTS)):
            entries.append(constraint(*TEXTS[index], None, message=f"Not checked: {blocker} did not hold."))
        return result(False, summary(entries), score=0.0, constraints=entries)

    # 5 to 8: the answer, against the verifier's own recomputation.
    want_items, want_flags = expected_entries(outcomes)
    got_items, got_flags = given_entries(output.items, output.flags)

    missing = sorted(set(want_items) - set(got_items))
    add(
        4, not missing, [f"{n} {want_items[n][0]} {want_items[n][1].value}" for n in missing], None,
        _first([
            f"{n} is not listed: the rules give {want_items[n][0]} {want_items[n][1].value} ({_how(outcomes[n])})"
            + ("; it is flagged instead" if n in got_flags else "")
            for n in missing
        ]),
    )
    extra = sorted(set(got_items) - set(want_items))
    add(5, not extra, None, extra, _first([_why_off(n, outcomes.get(n)) for n in extra]))
    wrong = sorted(n for n in set(want_items) & set(got_items) if want_items[n] != got_items[n])
    add(
        6, not wrong,
        [f"{n} {want_items[n][0]} {want_items[n][1].value}" for n in wrong],
        [f"{n} {got_items[n][0]} {got_items[n][1].value}" for n in wrong],
        _first([
            f"{n} is reported {got_items[n][0]} {got_items[n][1].value}, but the rules give"
            f" {want_items[n][0]} {want_items[n][1].value} ({_how(outcomes[n])})"
            for n in wrong
        ]),
    )
    flag_problems = []
    for n in sorted(set(want_flags) | set(got_flags)):
        if n not in got_flags:
            flag_problems.append(f"{n} must be flagged ({_flag_text(want_flags[n])})")
        elif n not in want_flags:
            flag_problems.append(f"{n} is flagged, but the rules do not flag it")
        elif got_flags[n] != want_flags[n]:
            flag_problems.append(f"{n} is flagged with {_flag_text(got_flags[n])}, but the rules give {_flag_text(want_flags[n])}")
    add(7, not flag_problems, sorted(want_flags), sorted(got_flags), _first(flag_problems))

    names = set(want_items) | set(want_flags) | set(got_items) | set(got_flags)
    right = sum(
        1 for n in names
        if (n in want_items and got_items.get(n) == want_items[n]) or (n in want_flags and got_flags.get(n) == want_flags[n])
    )
    if all(entry["ok"] for entry in entries):
        message = f"All 8 checks hold: {len(want_items)} items to buy and {len(want_flags)} flagged."
        return result(True, message, constraints=entries)
    score = min(right / len(names), 0.99) if names else 0.0
    return result(False, summary(entries), score=score, constraints=entries)
