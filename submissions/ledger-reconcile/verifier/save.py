"""save_reconciliation: each call's summary must name the receipt this run just wrote, for the asked case,
holding exactly the reconciliation it was given, and carry that receipt's digest and counts."""

from . import rules
from .checks import counts_of, plain_matches, read_receipt, result, shown


def verify_input(value):
    if not rules.in_range(value.case):
        return result(False, f"case must be from 0 to {rules.CASES - 1}, not {value.case}")
    banks = [match.bank for match in value.matches] + list(value.unmatched_bank)
    entries = [entry for match in value.matches for entry in match.entries] + list(value.unmatched_books)
    bad = [item for item in banks if not rules.BANK_ID.fullmatch(item)]
    bad += [item for item in entries if not rules.ENTRY_ID.fullmatch(item)]
    if bad:
        return result(False, f"bank lines are named b01, b02, ... and book entries e01, e02, ...; not {shown(bad[:5])}")
    return result(True, "the reconciliation names ids of the right forms")


def verify_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, f"saved case {output_value.case}, not the asked {input_value.case}")
    receipt, problem = read_receipt(workspace, output_value.receipt)
    if problem is not None:
        return result(False, f"save_reconciliation's receipt: {problem}")
    run = rules.RECEIPT_PATH.fullmatch(output_value.receipt).group(1)
    case = int(rules.RECEIPT_PATH.fullmatch(output_value.receipt).group(2))
    if receipt["run"] != run or receipt["case"] != input_value.case or case != input_value.case:
        return result(False, "the receipt's run and case are not those its path and the call name")
    if receipt["generator"] != rules.GENERATOR_VERSION:
        return result(False, f"the receipt is from generator {receipt['generator']}, not {rules.GENERATOR_VERSION}")
    given = plain_matches(input_value.matches)
    saved = sorted((match["bank"], sorted(match["entries"])) for match in receipt["matches"])
    lists = (sorted(input_value.unmatched_bank), sorted(input_value.unmatched_books))
    if saved != given or (receipt["unmatched_bank"], receipt["unmatched_books"]) != lists:
        return result(False, "the receipt does not hold the reconciliation the call gave")
    if rules.digest(receipt) != output_value.digest:
        return result(False, "the summary's digest is not the receipt's")
    counts = {"matched": output_value.matched, "unmatched_bank": output_value.unmatched_bank, "unmatched_books": output_value.unmatched_books}
    if counts != counts_of(receipt):
        return result(False, f"the summary's counts {counts} are not the receipt's {counts_of(receipt)}")
    return result(True, f"saved {output_value.receipt}: {output_value.matched} matches")
