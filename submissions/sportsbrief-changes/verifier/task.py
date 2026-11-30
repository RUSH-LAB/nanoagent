"""The brief-changes verdict: 11 constraints, in order, judged against the brief re-derived from the
pinned feed (never a stored answer)."""

from . import rules
from .checks import f1, fail, hold, listed, plain, shown, skip, verdict
from .events import read_receipt
from .pin import key_problem

TEXT = {
    "answer-key": "The answer key is pinned for this task",
    "answer-key-data": "The pinned events are the bundled feed and the pinned brief follows the rules on them",
    "task-echo": "The submission names the task's feed, teams and since",
    "agent-read": "list_events was called in this run for this feed and since, on the pinned feed",
    "well-formed": "No game is listed twice among the finals or among the schedule changes, and no player twice",
    "finals-complete": "Every followed game with a final after the visit is listed",
    "no-extra-finals": "No other game is listed as a final",
    "finals-exact": "Each final carries the latest score for its game, its teams and its time",
    "schedule-exact": "The schedule changes are exactly the followed games whose latest event after the visit is a schedule change",
    "availability-exact": "The availability entries are exactly the followed players' latest status after the visit",
    "unchanged-flag": "unchanged is true exactly when the three lists are empty",
}
INTEGRITY = ("answer-key", "answer-key-data", "task-echo", "agent-read")  # a failure here scores 0


def final_key(entry):
    return (entry["game"], entry["home"], entry["away"], entry["home_score"], entry["away_score"], entry["at"])


def change_key(entry):
    return (entry["game"], entry["home"], entry["away"], entry["status"], entry["new_date"], entry["at"])


def availability_key(entry):
    return (entry["player"], entry["team"], entry["status"], entry["at"])


def why_not_final(game, events, teams, since, news):
    """Why ``game`` has no final in the brief: not in the feed, not a followed team, or before the visit."""
    about = [event for event in events if event["game"] == game and event["kind"] == "final"]
    if not about:
        return f"the feed has no final for {game}"
    if not any(rules.about(event, teams) for event in about):
        return f"{game} is between {about[-1]['home']} and {about[-1]['away']}, neither of them followed"
    if not any(event["at"] > since for event in about):
        return f"{game}'s final was published at {about[-1]['at']}, not after the visit at {since}"
    return f"{game} is not a final in the brief"


def verify_task(arguments, output, reference, workspace):
    checks = []
    task, given = plain(arguments), plain(output)
    pin = None if reference is None else plain(reference)
    names = {"feed": task["feed"], "teams": task["teams"], "since": task["since"]}

    # 1 answer-key
    if pin is None:
        fail(checks, "answer-key", TEXT["answer-key"], "No answer key: pin_changes was not run for this task.", expected=names)
    elif any(pin[name] != value for name, value in names.items()):
        pinned = {name: pin[name] for name in names}
        fail(checks, "answer-key", TEXT["answer-key"], f"The answer key is for another task: {pinned}, not {names}.", expected=names, actual=pinned)
    else:
        hold(checks, "answer-key", TEXT["answer-key"], expected=names, actual=names)
    if not checks[-1]["ok"]:
        for name in list(TEXT)[1:]:
            skip(checks, name, TEXT[name], "answer-key")
        return verdict(checks, 0.0, "", expected=None, f1={})

    # 2 answer-key-data
    problem = key_problem(pin)
    if problem:
        fail(checks, "answer-key-data", TEXT["answer-key-data"], f"{problem[0].upper()}{problem[1:]}.", expected=pin["feed_sha256"])
        for name in list(TEXT)[2:]:
            skip(checks, name, TEXT[name], "answer-key-data")
        return verdict(checks, 0.0, "", expected=None, f1={})
    hold(checks, "answer-key-data", TEXT["answer-key-data"], expected=pin["feed_sha256"], actual=pin["feed_sha256"])

    events, teams, since = pin["events"], task["teams"], task["since"]
    expected = rules.brief(events, teams, since)
    news = [event for event in rules.after(events, since) if rules.about(event, teams)]

    # 3 task-echo
    echoed = {name: given[name] for name in names}
    if echoed != names:
        fail(checks, "task-echo", TEXT["task-echo"], f"The submission is for {echoed}, not the task {names}.", expected=names, actual=echoed)
    else:
        hold(checks, "task-echo", TEXT["task-echo"], expected=names, actual=echoed)

    # 4 agent-read
    receipt, problem = read_receipt(workspace, task["feed"], since)
    if problem:
        fail(checks, "agent-read", TEXT["agent-read"], f"{problem[0].upper()}{problem[1:]}.", expected=pin["feed_sha256"])
    elif receipt["feed_sha256"] != pin["feed_sha256"] or receipt["events"] != events:
        fail(checks, "agent-read", TEXT["agent-read"], "The feed list_events read is not the pinned feed.", expected=pin["feed_sha256"], actual=receipt["feed_sha256"])
    elif receipt["written_at"] < pin["pinned_at"]:
        fail(
            checks,
            "agent-read",
            TEXT["agent-read"],
            f"The receipt was written at {receipt['written_at']}, before the answer key was pinned at {pin['pinned_at']}: it is left over "
            "from an earlier run. Call list_events in this run.",
            expected=pin["pinned_at"],
            actual=receipt["written_at"],
        )
    else:
        hold(checks, "agent-read", TEXT["agent-read"], expected=pin["feed_sha256"], actual=receipt["feed_sha256"])

    # 5 well-formed
    final_games = [entry["game"] for entry in given["finals"]]
    change_games = [entry["game"] for entry in given["schedule_changes"]]
    listed_players = [entry["player"] for entry in given["availability"]]
    problems = []
    for what, values in (("finals", final_games), ("schedule_changes", change_games), ("availability", listed_players)):
        twice = sorted({value for value in values if values.count(value) > 1})
        if twice:
            problems.append(f"{listed(twice)} {'is' if len(twice) == 1 else 'are'} listed more than once under {what}")
    if problems:
        fail(checks, "well-formed", TEXT["well-formed"], "The brief is malformed: " + "; ".join(problems) + ".", expected=None, actual=None)
        for name in list(TEXT)[5:]:
            skip(checks, name, TEXT[name], "well-formed")
        return verdict(checks, 0.0, "", expected=expected, f1={})
    hold(checks, "well-formed", TEXT["well-formed"])

    # 6 finals-complete
    expected_finals = {entry["game"]: entry for entry in expected["finals"]}
    missing = [game for game in expected_finals if game not in final_games]
    if missing:
        first = expected_finals[missing[0]]
        fail(
            checks,
            "finals-complete",
            TEXT["finals-complete"],
            f"{first['game']} ({first['home']} {first['home_score']}, {first['away']} {first['away_score']}, final at {first['at']}) is not listed."
            + (f" Also missing: {listed(missing[1:])}." if len(missing) > 1 else ""),
            expected=list(expected_finals),
            actual=final_games,
        )
    else:
        hold(checks, "finals-complete", TEXT["finals-complete"], expected=list(expected_finals), actual=final_games)

    # 7 no-extra-finals
    extra = [game for game in final_games if game not in expected_finals]
    if extra:
        fail(
            checks,
            "no-extra-finals",
            TEXT["no-extra-finals"],
            f"{extra[0]} is listed as a final but is not news: {why_not_final(extra[0], events, teams, since, news)}."
            + (f" Also extra: {listed(extra[1:])}." if len(extra) > 1 else ""),
            expected=list(expected_finals),
            actual=final_games,
        )
    else:
        hold(checks, "no-extra-finals", TEXT["no-extra-finals"], expected=list(expected_finals), actual=final_games)

    # 8 finals-exact, over the games both sides list
    wrong = [entry for entry in given["finals"] if entry["game"] in expected_finals and final_key(entry) != final_key(expected_finals[entry["game"]])]
    order = [entry["game"] for entry in given["finals"] if entry["game"] in expected_finals]
    if wrong or order != [game for game in expected_finals if game in final_games]:
        if wrong:
            first, right = wrong[0], expected_finals[wrong[0]["game"]]
            corrections = [event for event in news if event["game"] == first["game"] and event["kind"] == "final"]
            why = f"the feed's latest final for it (event {right['at']}) says {right['home']} {right['home_score']}, {right['away']} {right['away_score']}"
            if len(corrections) > 1:
                why += f"; an earlier final was corrected {len(corrections) - 1} time{'s' if len(corrections) > 2 else ''}"
            message = (
                f"{first['game']} is listed as {first['home']} {first['home_score']}, {first['away']} {first['away_score']} at {first['at']}, but {why}."
                + (f" Also wrong: {listed(entry['game'] for entry in wrong[1:])}." if len(wrong) > 1 else "")
            )
        else:
            message = "The finals are not in order of time, then game."
        fail(checks, "finals-exact", TEXT["finals-exact"], message, expected=shown(final_key(entry) for entry in expected["finals"]), actual=shown(final_key(entry) for entry in given["finals"]))
    else:
        hold(checks, "finals-exact", TEXT["finals-exact"], expected=shown(final_key(entry) for entry in expected["finals"]), actual=shown(final_key(entry) for entry in given["finals"]))

    # 9 schedule-exact
    expected_changes = {entry["game"]: entry for entry in expected["schedule_changes"]}
    submitted_changes = {entry["game"]: entry for entry in given["schedule_changes"]}
    if [change_key(entry) for entry in given["schedule_changes"]] != [change_key(entry) for entry in expected["schedule_changes"]]:
        missing = [game for game in expected_changes if game not in submitted_changes]
        extra = [game for game in submitted_changes if game not in expected_changes]
        differing = [game for game in submitted_changes if game in expected_changes and change_key(submitted_changes[game]) != change_key(expected_changes[game])]
        if missing:
            first = expected_changes[missing[0]]
            message = f"{first['game']} ({first['home']} v {first['away']}) was {first['status']} at {first['at']} and has no later final: list it."
        elif extra:
            game = extra[0]
            about = [event for event in news if event["game"] == game]
            final = rules.latest([event for event in about if event["kind"] == "final"])
            if final is not None:
                message = f"{game} is listed as a schedule change, but its final at {final['at']} came later and settles it."
            elif not about:
                message = f"{game} is listed as a schedule change, but no followed team's schedule event after the visit concerns it."
            else:
                message = f"{game} is listed as a schedule change, but is not one in the brief."
        elif differing:
            game, right = differing[0], expected_changes[differing[0]]
            message = f"{game} is listed as {submitted_changes[game]['status']} with new_date {submitted_changes[game]['new_date']}, but its latest schedule event says {right['status']} with new_date {right['new_date']} at {right['at']}."
        else:
            message = "The schedule changes are not in order of time, then game."
        fail(checks, "schedule-exact", TEXT["schedule-exact"], message, expected=shown(change_key(entry) for entry in expected["schedule_changes"]), actual=shown(change_key(entry) for entry in given["schedule_changes"]))
    else:
        hold(checks, "schedule-exact", TEXT["schedule-exact"], expected=shown(change_key(entry) for entry in expected["schedule_changes"]), actual=shown(change_key(entry) for entry in given["schedule_changes"]))

    # 10 availability-exact
    expected_players = {entry["player"]: entry for entry in expected["availability"]}
    submitted_players = {entry["player"]: entry for entry in given["availability"]}
    if [availability_key(entry) for entry in given["availability"]] != [availability_key(entry) for entry in expected["availability"]]:
        missing = [player for player in expected_players if player not in submitted_players]
        extra = [player for player in submitted_players if player not in expected_players]
        differing = [player for player in submitted_players if player in expected_players and availability_key(submitted_players[player]) != availability_key(expected_players[player])]
        if missing:
            first = expected_players[missing[0]]
            message = f"{first['player']} ({first['team']}) was listed {first['status']} at {first['at']}, after the visit: include it."
        elif extra:
            player = extra[0]
            about = [event for event in events if event["player"] == player]
            if about and about[-1]["team"] not in teams:
                message = f"{player} plays for {about[-1]['team']}, which is not followed."
            elif about:
                message = f"{player}'s last status was published at {about[-1]['at']}, not after the visit at {since}."
            else:
                message = f"{player} is not in the feed."
        elif differing:
            player, right = differing[0], expected_players[differing[0]]
            updates = [event for event in news if event["player"] == player]
            message = (
                f"{player} is listed {submitted_players[player]['status']} at {submitted_players[player]['at']}, but the latest of the {len(updates)} "
                f"updates after the visit, at {right['at']}, says {right['status']}."
            )
        else:
            message = "The availability entries are not in order of player name."
        fail(checks, "availability-exact", TEXT["availability-exact"], message, expected=shown(availability_key(entry) for entry in expected["availability"]), actual=shown(availability_key(entry) for entry in given["availability"]))
    else:
        hold(checks, "availability-exact", TEXT["availability-exact"], expected=shown(availability_key(entry) for entry in expected["availability"]), actual=shown(availability_key(entry) for entry in given["availability"]))

    # 11 unchanged-flag
    empty = not (given["finals"] or given["schedule_changes"] or given["availability"])
    if given["unchanged"] != empty:
        fail(checks, "unchanged-flag", TEXT["unchanged-flag"], f"unchanged is {str(given['unchanged']).lower()}, but the lists are {'empty' if empty else 'not empty'}.", expected=empty, actual=given["unchanged"])
    else:
        hold(checks, "unchanged-flag", TEXT["unchanged-flag"], expected=empty, actual=given["unchanged"])

    # The score: 0 when the data or the submission's integrity fails; otherwise one F1 over the entries of all three lists
    # pooled (each tagged with its list), so an empty brief for a week with news scores 0 however quiet two of the lists were.
    def pooled(brief):
        return (
            [("final", final_key(entry)) for entry in brief["finals"]]
            + [("schedule", change_key(entry)) for entry in brief["schedule_changes"]]
            + [("availability", availability_key(entry)) for entry in brief["availability"]]
        )

    scores = {
        "finals": f1([final_key(entry) for entry in expected["finals"]], [final_key(entry) for entry in given["finals"]]),
        "schedule_changes": f1([change_key(entry) for entry in expected["schedule_changes"]], [change_key(entry) for entry in given["schedule_changes"]]),
        "availability": f1([availability_key(entry) for entry in expected["availability"]], [availability_key(entry) for entry in given["availability"]]),
        "pooled": f1(pooled(expected), pooled(given)),
    }
    score = 0.0 if any(check["ok"] is False for check in checks if check["id"] in INTEGRITY) else scores["pooled"]
    summary = (
        f"after {since}, {listed(teams)} {'has' if len(teams) == 1 else 'have'} {len(expected['finals'])} final(s), "
        f"{len(expected['schedule_changes'])} schedule change(s) and {len(expected['availability'])} availability update(s) in {task['feed']}."
    )
    return verdict(checks, score, summary, expected=expected, f1=scores)
