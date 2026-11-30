"""The audit-uc-expense-report verdict, and the checks of its reference tool compute_uc_audit.

The verifier audits the scenario's report itself (rules.audit_lines over the bundled fixture) and checks
the submission against that in stages, each a list of constraints with stable ids (the reason codes):

0. answer key: the pinned reference equals the verifier's own oracle (else the plugin is broken);
1. referential integrity: every flagged line_id is a line of this report, and none is flagged twice;
2. internal consistency: the total lies within the claim, and agrees with the flags (unflagged lines are
   paid in full and each flagged line loses at least one cent);
3. audit against the oracle: exactly the right lines flagged, each with the right reason, and the right total.

A stage is checked only when every earlier stage holds. The message names the first failing constraint,
its first failing line with the rule and the numbers involved, and how many more checks fail. Shape
problems (types, Enum values, missing or extra fields) never get here: NanoAgent's build_output refuses
them first; anything else unexpected is a "verifier-error" verdict, never an exception.

Score (partial credit; `valid` stays strict and is true only when every constraint holds, score 1.0):
the share of the decisions the submission gets right, where the decisions are every line flagged by the
oracle or by the submission, plus the total. A flagged line is right when the submission flags it with the
oracle's reason; a line only one side flags is wrong; a line neither side flags earns nothing, so an empty
flag list earns no credit for the lines it should have flagged. The total is one decision, right only when
exact, so a cent too many and a cent too few score the same, as does a total outside the claim: every
wrong total costs the same one decision, whatever the direction or the consistency check it fails.
Two exceptions: a wrong pinned answer key (stage 0) scores 0.0, because the plugin itself is broken; and an
integrity failure (stage 1: an unknown line_id or a line flagged twice) caps the score at INTEGRITY_CAP,
with the unknown line counted as a wrong decision and a repeated line counted once.
"""

from contract import AuditReason

from .checks import fixtures, plain, result
from .rules import audit_lines, oracle

REASONS = sorted(member.value for member in AuditReason)

TEXT = {
    "reference-matches-oracle": "The pinned answer key equals the verifier's own oracle",
    "flag-lines-known": "Every flagged line_id is a line of this report",
    "flag-lines-unique": "No line is flagged twice",
    "total-within-claim": "0 <= total_reimbursable_cents <= the report's claimed total",
    "total-consistent-with-flags": "Unflagged lines are paid in full and each flagged line loses at least 1 cent (C11)",
    "flagged-lines-correct": "Exactly the lines not paid in full are flagged (C1-C11)",
    "reasons-correct": "Each flagged line carries the first rule it fails (C1)",
    "total-correct": "total_reimbursable_cents is the sum of what every line pays (C11)",
}
SCORED_ZERO = ("reference-matches-oracle",)  # a broken answer key: no credit can be measured
INTEGRITY = ("flag-lines-known", "flag-lines-unique")  # a failed stage 1 caps the score
INTEGRITY_CAP = 0.5


def verify_input(value):
    return result(True, "input is valid")  # a scenario Enum member is all the input there is


def verify_output(input_value, output_value, workspace):
    key = oracle(fixtures(plain(input_value)["scenario"]))
    given = normalized(plain(output_value))
    if given != key:
        return result(False, "compute_uc_audit differs from the verifier's oracle", expected=key)
    return result(True, "the answer key matches the verifier's oracle")


def verify_task(arguments, output, reference, workspace):
    report = fixtures(plain(arguments)["scenario"])
    pinned = None if reference is None else normalized(plain(reference))
    given = plain(output)
    problem = shape_problem(given)
    if problem is not None:
        return result(False, f"verifier-error: {problem}")
    return judge(report, pinned, given)


def normalized(audit):
    """An audit with its flags sorted by line_id (flag order never matters)."""
    shape = shape_problem(audit)
    if shape is not None:
        raise ValueError(shape)
    flags = sorted(audit["flags"], key=lambda flag: (flag["line_id"], flag["reason"]))
    return {"flags": flags, "total_reimbursable_cents": audit["total_reimbursable_cents"]}


def shape_problem(given):
    """What is wrong with the submission's shape (NanoAgent's build_output normally refuses it first), or None."""
    if not isinstance(given, dict) or sorted(given) != ["flags", "total_reimbursable_cents"]:
        return "the output is not {flags, total_reimbursable_cents}"
    total = given["total_reimbursable_cents"]
    if not isinstance(total, int) or isinstance(total, bool):
        return "total_reimbursable_cents is not an int"
    flags = given["flags"]
    if not isinstance(flags, list):
        return "flags is not a list"
    for flag in flags:
        if not isinstance(flag, dict) or sorted(flag) != ["line_id", "reason"]:
            return "a flag is not {line_id, reason}"
        if not isinstance(flag["line_id"], str) or not isinstance(flag["reason"], str):
            return "a flag's line_id or reason is not a string"
        if flag["reason"] not in REASONS:
            return f"a flag's reason {flag['reason']!r} is not an AuditReason ({', '.join(REASONS)})"
    return None


def judge(report, pinned, given):
    """The verdict on a well-shaped submission: the stages above, against the verifier's own audit of the report."""
    lines = audit_lines(report)  # every line's reimbursable cents, reason and why, in line_id order
    audited = {item["line_id"]: item for item in lines}
    key = oracle(report)  # the same audit as the flagged lines and the corrected total
    flags = given["flags"]
    stages = [
        [("reference-matches-oracle", lambda: reference_problem(key, pinned))],
        [
            ("flag-lines-known", lambda: known_problem(audited, flags)),
            ("flag-lines-unique", lambda: unique_problem(flags)),
        ],
        [
            ("total-within-claim", lambda: within_problem(audited, given)),
            ("total-consistent-with-flags", lambda: consistent_problem(audited, given)),
        ],
        [
            ("flagged-lines-correct", lambda: flagged_problem(audited, flags)),
            ("reasons-correct", lambda: reasons_problem(audited, flags)),
            ("total-correct", lambda: total_problem(audited, key, given)),
        ],
    ]
    constraints, blocked = [], None
    for stage in stages:
        for identifier, check in stage:
            if blocked is not None:
                constraints.append(entry(identifier, None, None, None, f"not checked: {blocked} failed"))
                continue
            problem = check()
            constraints.append(entry(identifier, True, None, None, "") if problem is None else entry(identifier, False, *problem))
        failed = [item for item in constraints if item["ok"] is False]
        if failed and blocked is None:
            blocked = failed[0]["id"]
    failed = [item for item in constraints if item["ok"] is False]
    if not failed:
        return result(
            True,
            f"the audit is right: {len(key['flags'])} of {len(audited)} lines flagged, "
            f"{key['total_reimbursable_cents']} cents reimbursable",
            constraints=constraints,
            expected=key,
            lines=lines,
        )
    if any(item["id"] in SCORED_ZERO for item in failed):
        score = 0.0
    else:
        score = partial_score(key, flags, given["total_reimbursable_cents"])
        if any(item["id"] in INTEGRITY for item in failed):
            score = min(score, INTEGRITY_CAP)
    more = f" (+{len(failed) - 1} more failing checks)" if len(failed) > 1 else ""
    return result(
        False,
        f"{failed[0]['id']}: {failed[0]['message']}{more}",
        score=score,
        constraints=constraints,
        expected=key,
        lines=lines,
    )


def partial_score(key, flags, total):
    """The share of right decisions: every line flagged by the oracle or by the submission (right only with the
    oracle's reason; a line flagged twice counts once, with its first reason; an unknown line is a wrong
    decision; a line neither side flags earns nothing), plus the total (right only when exact)."""
    wanted = {flag["line_id"]: flag["reason"] for flag in key["flags"]}
    offered = {}
    for flag in flags:
        offered.setdefault(flag["line_id"], flag["reason"])
    decisions = sorted(set(wanted) | set(offered))
    right = sum(offered.get(lid) == wanted.get(lid) for lid in decisions)
    right += total == key["total_reimbursable_cents"]
    return right / (len(decisions) + 1)


def entry(identifier, ok, expected, actual, message):
    return {"id": identifier, "constraint": TEXT[identifier], "ok": ok, "expected": expected, "actual": actual, "message": message}


def listed(items, more_word="more"):
    """The first item, and how many more there are."""
    return items[0] + (f" (+{len(items) - 1} {more_word})" if len(items) > 1 else "")


def reference_problem(key, pinned):
    if pinned is not None and pinned != key:
        return key, pinned, "the pinned answer key differs from the verifier's oracle, so the plugin itself is broken"
    return None


def known_problem(audited, flags):
    unknown = sorted({flag["line_id"] for flag in flags if flag["line_id"] not in audited})
    if unknown:
        return sorted(audited), unknown, f"{', '.join(unknown)} not a line of this report, whose lines are {', '.join(audited)}"
    return None


def unique_problem(flags):
    ids = [flag["line_id"] for flag in flags]
    repeated = sorted({lid for lid in ids if ids.count(lid) > 1})
    if repeated:
        return None, repeated, f"flagged more than once: {', '.join(repeated)}"
    return None


def within_problem(audited, given):
    claimed = sum(item["amount_cents"] for item in audited.values())
    total = given["total_reimbursable_cents"]
    if not 0 <= total <= claimed:
        return [0, claimed], total, f"total {total} is outside 0 to the claimed {claimed} cents"
    return None


def consistent_problem(audited, given):
    flagged = {flag["line_id"] for flag in given["flags"]}
    claimed = sum(item["amount_cents"] for item in audited.values())
    unflagged = sum(item["amount_cents"] for lid, item in audited.items() if lid not in flagged)
    ceiling = claimed - len(flagged)
    total = given["total_reimbursable_cents"]
    if total < unflagged:
        return [unflagged, ceiling], total, (
            f"total {total} is below {unflagged}, the sum of the unflagged lines, which are paid in full (C11)"
        )
    if total > ceiling:
        return [unflagged, ceiling], total, (
            f"total {total} is above {ceiling}: claimed {claimed} minus at least 1 cent for each of the {len(flagged)} "
            "flagged lines (C11)"
        )
    return None


def flagged_problem(audited, flags):
    given = {flag["line_id"] for flag in flags}
    wanted = {lid for lid, item in audited.items() if item["reason"]}
    missing = [lid for lid in audited if lid in wanted - given]
    extra = [lid for lid in audited if lid in given - wanted]
    if not missing and not extra:
        return None
    messages = [f"{lid} should be flagged {audited[lid]['reason']}: {audited[lid]['why']}" for lid in missing]
    messages += [f"{lid} is paid in full, so it is not flagged: {audited[lid]['why']}" for lid in extra]
    return sorted(wanted), sorted(given), listed(messages, "more lines")


def reasons_problem(audited, flags):
    wrong = [
        flag for flag in flags if audited[flag["line_id"]]["reason"] and flag["reason"] != audited[flag["line_id"]]["reason"]
    ]
    wrong.sort(key=lambda flag: flag["line_id"])
    if not wrong:
        return None
    expected = {flag["line_id"]: audited[flag["line_id"]]["reason"] for flag in wrong}
    actual = {flag["line_id"]: flag["reason"] for flag in wrong}
    messages = [
        f"{flag['line_id']} reason {flag['reason']} instead of {expected[flag['line_id']]}: {audited[flag['line_id']]['why']}"
        for flag in wrong
    ]
    return expected, actual, listed(messages, "more lines")


def total_problem(audited, key, given):
    total, wanted = given["total_reimbursable_cents"], key["total_reimbursable_cents"]
    if total == wanted:
        return None
    claimed = sum(item["amount_cents"] for item in audited.values())
    cuts = [
        f"{lid} -{item['amount_cents'] - item['reimbursable_cents']}"
        for lid, item in audited.items()
        if item["reimbursable_cents"] < item["amount_cents"]
    ]
    how = f"claimed {claimed} {' '.join(cuts)} = {wanted}" if cuts else f"every line is paid in full: {claimed}"
    return wanted, total, f"total {total} instead of {wanted} ({how}; off by {total - wanted:+d})"
