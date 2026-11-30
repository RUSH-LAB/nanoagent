"""pin_reconciliation: the answer key must be the asked case, from the pinned generator, whole, and a
matching that obeys the rules with the case's fixed shape."""

from . import rules
from .checks import constraint, explain, failed, plain_matches, result

TEXT = {
    "answer-key": "The task has an answer key",
    "key-case": "The answer key is for the task's case",
    "key-generator": "The answer key comes from the pinned generator version",
    "key-data": "The answer key holds the case's whole statement and books (12 to 16 bank lines, ids each once, in date"
    " order within the month, the fee rules, every item's counterparty) and its case digest matches them",
    "key-matching": "The answer key's matching uses every id once, obeys the amount, fee and date rules, has exactly"
    " one split and leaves at least one bank line and one book entry unmatched",
    "key-clock": "The answer key names when it was pinned and the runs already in the workspace",
}


def data_problem(case, key):
    """What is wrong with the key's copy of the case; None when nothing is."""
    start, end = rules.period(case)
    if (key.period_start, key.period_end) != (start, end):
        return f"its period is {key.period_start} to {key.period_end}, not {start} to {end}"
    if key.account != rules.ACCOUNT:
        return "its account is not the studio's"
    if not rules.fee_rules_match(key.fee_rules):
        return "its fee rules differ from the processors' rules"
    if not rules.MIN_LINES <= len(key.lines) <= rules.MAX_LINES:
        return f"it has {len(key.lines)} bank lines, not 12 to 16"
    if sorted(line.id for line in key.lines) != rules.ids("b", len(key.lines)):
        return "its bank lines are not b01, b02, ... each once"
    if not 1 <= len(key.entries) <= rules.MAX_ENTRIES_SHOWN:
        return f"it has {len(key.entries)} book entries, not 1 to {rules.MAX_ENTRIES_SHOWN}"
    if sorted(entry.id for entry in key.entries) != rules.ids("e", len(key.entries)):
        return "its book entries are not e01, e02, ... each once"
    problem = rules.dated_problem(key.lines, start, end) or rules.dated_problem(key.entries, start, end)
    if problem:
        return problem
    for line in key.lines:
        if not line.descriptor.strip() or not rules.exact_cents(line.amount) or line.amount == 0:
            return f"{line.id} has no descriptor or no amount in cents"
        if line.processor is not None and line.amount <= 0:
            return f"{line.id} is a processor payout of {line.amount}, not money in"
    for entry in key.entries:
        if not entry.memo.strip() or not entry.vendor.strip() or not rules.exact_cents(entry.amount) or entry.amount == 0:
            return f"{entry.id} has no memo, vendor or amount in cents"
    named = [party.id for party in key.parties]
    if named != [line.id for line in key.lines] + [entry.id for entry in key.entries]:
        return "its counterparties are not one per bank line and book entry, in order"
    if any(not party.counterparty.strip() for party in key.parties):
        return "a counterparty is blank"
    if key.case_sha256 != rules.case_sha256(key):
        return "its case digest does not match its statement and books"
    return None


def matching_problem(key):
    """What is wrong with the key's matching; None when nothing is."""
    matches = [(match.bank, list(match.entries)) for match in key.matches]
    found = rules.problems(*rules.rule_inputs(key), matches, list(key.unmatched_bank), list(key.unmatched_books))
    if found:
        return found[0]
    if plain_matches(key.matches) != matches:
        return "its matches are not in bank id order, each with its entries in order"
    if sorted(key.unmatched_bank) != list(key.unmatched_bank) or sorted(key.unmatched_books) != list(key.unmatched_books):
        return "its unmatched ids are not in order"
    splits = sum(len(match.entries) == rules.MAX_ENTRIES for match in key.matches)
    if splits != 1:
        return f"it has {splits} splits, not exactly one"
    if not key.unmatched_bank or not key.unmatched_books:
        return "it leaves no bank line or no book entry unmatched"
    return None


def clock_problem(key):
    if not rules.STAMP.fullmatch(key.pinned_at):
        return f"pinned_at {key.pinned_at!r} is not a UTC time to the millisecond"
    runs = list(key.prior_runs)
    if runs != sorted(set(runs)) or not all(rules.RUN_TOKEN.fullmatch(run) for run in runs):
        return "its prior runs are not distinct run tokens, in order"
    return None


def key_constraints(case, key):
    """The answer key's checks, in order; a check after a failing one is not run (ok None)."""
    if key is None:
        return [constraint("answer-key", TEXT["answer-key"], False, "pinned", "missing")]
    rows = [
        constraint("key-case", TEXT["key-case"], key.case == case, case, key.case),
        constraint("key-generator", TEXT["key-generator"], key.generator == rules.GENERATOR_VERSION, rules.GENERATOR_VERSION, key.generator),
    ]
    if failed(rows):
        return rows + [constraint(name, TEXT[name], None) for name in ("key-data", "key-matching", "key-clock")]
    problem = data_problem(case, key)
    rows.append(constraint("key-data", TEXT["key-data"], problem is None, None, problem))
    if problem is not None:
        return rows + [constraint(name, TEXT[name], None) for name in ("key-matching", "key-clock")]
    problem = matching_problem(key)
    rows.append(constraint("key-matching", TEXT["key-matching"], problem is None, None, problem))
    problem = clock_problem(key)
    rows.append(constraint("key-clock", TEXT["key-clock"], problem is None, None, problem))
    return rows


def verify_input(value):
    if not rules.in_range(value.case):
        return result(False, f"case must be from 0 to {rules.CASES - 1}, not {value.case}")
    return result(True, "the case exists")


def verify_output(input_value, output_value, workspace):
    problems = failed(key_constraints(input_value.case, output_value))
    if problems:
        return result(False, explain(problems[0]), constraints=problems)
    return result(True, f"answer key for case {input_value.case} is pinned")
