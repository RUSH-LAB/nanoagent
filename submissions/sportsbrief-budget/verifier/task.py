"""The pack-briefing verdict: 8 constraints, in order, judged against the best selection re-derived from the
pinned briefing (never a stored answer). Any selection that reaches the best importance within the budget passes."""

from . import rules
from .checks import fail, hold, listed, plain, skip, verdict
from .pin import key_problem
from .snippets import read_receipt

TEXT = {
    "answer-key": "The answer key is pinned for this task",
    "answer-key-data": "The pinned snippets are the bundled briefing and the pinned best selection follows the rules on them",
    "task-echo": "The submission names the task's briefing and budget",
    "agent-read": "list_snippets was called in this run for this briefing, on the pinned briefing",
    "well-formed": "Every selected id is in the briefing, none is selected twice, and they are in id order",
    "within-budget": "The selected snippets' tokens add up to at most the budget",
    "totals-consistent": "total_tokens and total_importance are the selected snippets' sums",
    "optimal": "No selection within the budget is worth more",
}
INTEGRITY = ("answer-key", "answer-key-data", "task-echo", "agent-read")  # a failure here scores 0


def verify_task(arguments, output, reference, workspace):
    checks = []
    task, given = plain(arguments), plain(output)
    pin = None if reference is None else plain(reference)
    names = {"briefing": task["briefing"], "budget_tokens": task["budget_tokens"]}

    # 1 answer-key
    if pin is None:
        fail(checks, "answer-key", TEXT["answer-key"], "No answer key: pin_packing was not run for this task.", expected=names)
    elif any(pin[name] != value for name, value in names.items()):
        pinned = {name: pin[name] for name in names}
        fail(checks, "answer-key", TEXT["answer-key"], f"The answer key is for another task: {pinned}, not {names}.", expected=names, actual=pinned)
    else:
        hold(checks, "answer-key", TEXT["answer-key"], expected=names, actual=names)
    if not checks[-1]["ok"]:
        for name in list(TEXT)[1:]:
            skip(checks, name, TEXT[name], "answer-key")
        return verdict(checks, 0.0, "", expected=None, reached=0, best=0)

    # 2 answer-key-data
    problem = key_problem(pin)
    if problem:
        fail(checks, "answer-key-data", TEXT["answer-key-data"], f"{problem[0].upper()}{problem[1:]}.", expected=pin["briefing_sha256"])
        for name in list(TEXT)[2:]:
            skip(checks, name, TEXT[name], "answer-key-data")
        return verdict(checks, 0.0, "", expected=None, reached=0, best=0)
    hold(checks, "answer-key-data", TEXT["answer-key-data"], expected=pin["briefing_sha256"], actual=pin["briefing_sha256"])

    snippets = pin["snippets"]
    by_id = {snippet["id"]: snippet for snippet in snippets}
    budget = task["budget_tokens"]
    best_importance, best_tokens, best_selection = rules.best(snippets, budget)
    expected = {"best_importance": best_importance, "best_tokens": best_tokens, "best_selection": best_selection}

    # 3 task-echo
    echoed = {name: given[name] for name in names}
    if echoed != names:
        fail(checks, "task-echo", TEXT["task-echo"], f"The submission is for {echoed}, not the task {names}.", expected=names, actual=echoed)
    else:
        hold(checks, "task-echo", TEXT["task-echo"], expected=names, actual=echoed)

    # 4 agent-read
    receipt, problem = read_receipt(workspace, task["briefing"])
    if problem:
        fail(checks, "agent-read", TEXT["agent-read"], f"{problem[0].upper()}{problem[1:]}.", expected=pin["briefing_sha256"])
    elif receipt["briefing_sha256"] != pin["briefing_sha256"] or receipt["snippets"] != snippets:
        fail(checks, "agent-read", TEXT["agent-read"], "The briefing list_snippets read is not the pinned briefing.", expected=pin["briefing_sha256"], actual=receipt["briefing_sha256"])
    elif receipt["written_at"] < pin["pinned_at"]:
        fail(
            checks,
            "agent-read",
            TEXT["agent-read"],
            f"The receipt was written at {receipt['written_at']}, before the answer key was pinned at {pin['pinned_at']}: it is left over "
            "from an earlier run. Call list_snippets in this run.",
            expected=pin["pinned_at"],
            actual=receipt["written_at"],
        )
    else:
        hold(checks, "agent-read", TEXT["agent-read"], expected=pin["briefing_sha256"], actual=receipt["briefing_sha256"])

    # 5 well-formed
    selected = given["selected"]
    unknown = sorted({name for name in selected if name not in by_id})
    twice = sorted({name for name in selected if selected.count(name) > 1})
    if unknown or twice or selected != sorted(selected):
        problems = []
        if unknown:
            problems.append(f"{listed(unknown)} {'is' if len(unknown) == 1 else 'are'} not in the briefing (ids are s01, s02, ...)")
        if twice:
            problems.append(f"{listed(twice)} {'is' if len(twice) == 1 else 'are'} selected more than once")
        if not unknown and not twice:
            problems.append("the ids are not in id order")
        fail(checks, "well-formed", TEXT["well-formed"], "The selection is malformed: " + "; ".join(problems) + ".", expected=sorted(by_id), actual=selected)
        for name in list(TEXT)[5:]:
            skip(checks, name, TEXT[name], "well-formed")
        return verdict(checks, 0.0, "", expected=expected, reached=0, best=best_importance)
    hold(checks, "well-formed", TEXT["well-formed"], expected=sorted(by_id), actual=selected)

    # 6 within-budget
    used = sum(by_id[name]["tokens"] for name in selected)
    reached = sum(by_id[name]["importance"] for name in selected)
    if used > budget:
        fail(
            checks,
            "within-budget",
            TEXT["within-budget"],
            f"The selected snippets hold {used} tokens, {used - budget} over the budget of {budget}.",
            expected=budget,
            actual=used,
        )
    else:
        hold(checks, "within-budget", TEXT["within-budget"], expected=budget, actual=used)

    # 7 totals-consistent
    if (given["total_tokens"], given["total_importance"]) != (used, reached):
        fail(
            checks,
            "totals-consistent",
            TEXT["totals-consistent"],
            f"The submission says {given['total_tokens']} tokens and importance {given['total_importance']}, but the selected snippets add up to "
            f"{used} tokens and importance {reached}.",
            expected={"total_tokens": used, "total_importance": reached},
            actual={"total_tokens": given["total_tokens"], "total_importance": given["total_importance"]},
        )
    else:
        hold(checks, "totals-consistent", TEXT["totals-consistent"], expected={"total_tokens": used, "total_importance": reached}, actual={"total_tokens": used, "total_importance": reached})

    # 8 optimal, judged on the selection's own sums (never on what the submission claims)
    if used > budget:
        skip(checks, "optimal", TEXT["optimal"], "within-budget")
    elif reached < best_importance:
        fail(
            checks,
            "optimal",
            TEXT["optimal"],
            f"The selection reaches importance {reached}, but {listed(best_selection)} reaches {best_importance} in {best_tokens} tokens.",
            expected=best_importance,
            actual=reached,
        )
    else:
        hold(checks, "optimal", TEXT["optimal"], expected=best_importance, actual=reached)

    # The score: 0 when the data or the submission's integrity fails, or the budget is exceeded; otherwise the share of the best importance reached.
    if any(check["ok"] is False for check in checks if check["id"] in INTEGRITY) or used > budget:
        score = 0.0
    else:
        score = 1.0 if best_importance == 0 else reached / best_importance
    summary = f"the selection reaches the best importance, {best_importance}, within {budget} tokens of {task['briefing']}."
    return verdict(checks, score, summary, expected=expected, reached=reached, best=best_importance)
