"""get_statement and get_books: what the model is shown must be one whole month of the asked case, each
id once, in date order within the month, with the processors' real fee rules. Neither shows a
counterparty, a match or a seed."""

from . import rules
from .checks import result


def verify_input(value):
    if not rules.in_range(value.case):
        return result(False, f"case must be from 0 to {rules.CASES - 1}, not {value.case}")
    return result(True, "the case exists")


def period_problem(input_value, output_value):
    if output_value.case != input_value.case:
        return f"shows case {output_value.case}, not the asked {input_value.case}"
    start, end = rules.period(input_value.case)
    if (output_value.period_start, output_value.period_end) != (start, end):
        return f"shows {output_value.period_start} to {output_value.period_end}, not the case's month {start} to {end}"
    return None


def statement_output(input_value, output_value, workspace):
    problem = period_problem(input_value, output_value)
    if problem is None and output_value.account != rules.ACCOUNT:
        problem = "shows another account"
    if problem is None and not rules.fee_rules_match(output_value.fee_rules):
        problem = "shows fee rules that are not the processors' rules"
    lines = output_value.lines
    if problem is None and not rules.MIN_LINES <= len(lines) <= rules.MAX_LINES:
        problem = f"shows {len(lines)} bank lines, not 12 to 16"
    if problem is None and sorted(line.id for line in lines) != rules.ids("b", len(lines)):
        problem = "the bank lines are not b01, b02, ... each once"
    if problem is None:
        problem = rules.dated_problem(lines, output_value.period_start, output_value.period_end)
    for line in lines if problem is None else []:
        if not line.descriptor.strip() or not rules.exact_cents(line.amount) or line.amount == 0:
            problem = f"{line.id} has no descriptor or no amount in cents"
        elif line.processor is not None and line.amount <= 0:
            problem = f"{line.id} is a processor payout of {line.amount}, not money in"
        if problem:
            break
    if problem:
        return result(False, f"get_statement {problem}")
    return result(True, f"case {output_value.case}: {len(lines)} bank lines of {output_value.period_start[:7]}")


def books_output(input_value, output_value, workspace):
    problem = period_problem(input_value, output_value)
    entries = output_value.entries
    if problem is None and not 1 <= len(entries) <= rules.MAX_ENTRIES_SHOWN:
        problem = f"shows {len(entries)} book entries, not 1 to {rules.MAX_ENTRIES_SHOWN}"
    if problem is None and sorted(entry.id for entry in entries) != rules.ids("e", len(entries)):
        problem = "the book entries are not e01, e02, ... each once"
    if problem is None:
        problem = rules.dated_problem(entries, output_value.period_start, output_value.period_end)
    for entry in entries if problem is None else []:
        if not entry.memo.strip() or not entry.vendor.strip() or not rules.exact_cents(entry.amount) or entry.amount == 0:
            problem = f"{entry.id} has no memo, vendor or amount in cents"
            break
    if problem:
        return result(False, f"get_books {problem}")
    return result(True, f"case {output_value.case}: {len(entries)} book entries of {output_value.period_start[:7]}")
