"""reconcile-month: the reconciliation this run saved, graded against the generator's true matching.

The submitted output is only a summary: the verifier reads the receipt it names from the workspace,
checks that it is this run's (its run is not one the answer key saw in the workspace, and it was saved
after the key was pinned), that the summary's digest and counts are the receipt's, and that the
receipt obeys the rules. Any failure among these gates scores 0.

Grading compares meaning, not ids. Each bank line and book entry is keyed by (date, amount,
counterparty): two items with one key are interchangeable (a twin pair of charges), so either pairing
is right. The score is the F1 of the matched (bank line, book entry) pairs, a split counting as two
pairs, times the Jaccard similarity of the unmatched items. Leaving everything unmatched scores 0;
matching by amount and date alone loses the tie groups. The verdict is valid only when both are exact.
"""

from collections import Counter

from . import rules
from .checks import constraint, counts_of, explain, failed, read_receipt, receipt_reconciliation, result
from .pin import key_constraints

TEXT = {
    "output-case": "The output answers the task's case",
    "receipt-path": "The output names this case's receipt, ledger-reconcile/<run>/case-<case>.json",
    "receipt-read": "The receipt is in the workspace and is a ledger-reconcile receipt",
    "this-run": "The receipt was saved by this task's run, after its answer key was pinned, not left by an earlier run",
    "receipt-case": "The receipt is for this case, from the answer key's generator version and case data",
    "digest-matches": "The output's digest is the receipt's",
    "counts-match": "The output's counts are the receipt's",
    "receipt-rules": "The saved reconciliation uses every id once and obeys the amount, fee, date and split rules",
    "matches-right": "Every bank line is matched to the book entries it pays (interchangeable items count as one)",
    "unmatched-right": "Exactly the bank lines and book entries with no counterpart are left unmatched",
}
GATES = (
    "output-case",
    "receipt-path",
    "receipt-read",
    "this-run",
    "receipt-case",
    "digest-matches",
    "counts-match",
    "receipt-rules",
)
SHOWN_PAIRS = 10


def item_keys(key):
    """Each id's key: (side, date, cents, counterparty). Items with one key are interchangeable."""
    party = {item.id: item.counterparty for item in key.parties}
    keys = {line.id: ("bank", line.date, rules.to_cents(line.amount), party[line.id]) for line in key.lines}
    keys.update({entry.id: ("book", entry.date, rules.to_cents(entry.amount), party[entry.id]) for entry in key.entries})
    return keys


def pairs_of(matches):
    return [(bank, entry) for bank, entries in matches for entry in entries]


def size(counter):
    return sum(counter.values())


def unmatched_by_id(pairs, other, keys):
    """The pairs, by id, whose keyed pair ``other`` lacks (a multiset difference, in order)."""
    left = Counter(other)
    missing = []
    for bank, entry in pairs:
        keyed = (keys[bank], keys[entry])
        if left[keyed] > 0:
            left[keyed] -= 1
        else:
            missing.append(f"{bank} → {entry}")
    return missing


def plural(count, one, many=None):
    return f"{count} {one if count == 1 else (many or one + 's')}"


def given_keys(key, matches):
    keys = item_keys(key)
    return [(keys[bank], keys[entry]) for bank, entry in pairs_of(matches)]


def grade(key, matches, unmatched_bank, unmatched_books):
    keys = item_keys(key)
    truth_pairs = pairs_of([(match.bank, list(match.entries)) for match in key.matches])
    given_pairs = pairs_of(matches)
    truth = Counter((keys[bank], keys[entry]) for bank, entry in truth_pairs)
    given = Counter((keys[bank], keys[entry]) for bank, entry in given_pairs)
    right = size(truth & given)
    f1 = 2 * right / (size(truth) + size(given)) if size(truth) + size(given) else 1.0
    alone_truth = Counter(keys[item] for item in list(key.unmatched_bank) + list(key.unmatched_books))
    alone_given = Counter(keys[item] for item in unmatched_bank + unmatched_books)
    union = size(alone_truth | alone_given)
    jaccard = size(alone_truth & alone_given) / union if union else 1.0
    return {
        "score": round(f1 * jaccard, 4),
        "pairs_f1": round(f1, 4),
        "unmatched_jaccard": round(jaccard, 4),
        "true_pairs": size(truth),
        "right_pairs": right,
        "wrong": unmatched_by_id(given_pairs, truth, keys)[:SHOWN_PAIRS],
        "missed": unmatched_by_id(truth_pairs, given, keys)[:SHOWN_PAIRS],
        "unmatched_right": size(alone_truth & alone_given),
        "unmatched_true": size(alone_truth),
        "exact_pairs": truth == given,
        "exact_unmatched": alone_truth == alone_given,
    }


def verify_task(arguments, output, reference, workspace):
    case = arguments.case
    rows = key_constraints(case, reference)
    if failed(rows):
        rows += [constraint(name, TEXT[name], None) for name in TEXT]
        return result(False, explain(failed(rows)[0]), score=0.0, constraints=rows)

    found = {}

    def gate(name, ok, expected=None, actual=None):
        rows.append(constraint(name, TEXT[name], ok, expected, actual))
        found[name] = ok
        return ok

    receipt = None
    if gate("output-case", output.case == case, case, output.case):
        path = rules.RECEIPT_PATH.fullmatch(output.receipt)
        expected = f"ledger-reconcile/<run>/case-{case}.json"
        if gate("receipt-path", path is not None and int(path.group(2)) == case, expected, output.receipt):
            receipt, problem = read_receipt(workspace, output.receipt)
            if gate("receipt-read", receipt is not None, None, problem):
                run = path.group(1)
                problem = None
                if receipt["run"] != run:
                    problem = f"the receipt names run {receipt['run']}, but sits in run {run}'s folder"
                elif run in reference.prior_runs:
                    problem = f"run {run}'s receipt was already in the workspace when this task began: save this task's reconciliation and submit its summary"
                elif receipt["saved_at"] <= reference.pinned_at:
                    problem = f"run {run} saved it at {receipt['saved_at']}, not after this task began at {reference.pinned_at}: save this task's reconciliation and submit its summary"
                if gate("this-run", problem is None, None, problem):
                    same = (receipt["case"], receipt["generator"], receipt["case_sha256"])
                    wanted = (case, reference.generator, reference.case_sha256)
                    gate("receipt-case", same == wanted, list(wanted), list(same))
    if receipt is not None and found.get("receipt-case"):
        gate("digest-matches", rules.digest(receipt) == output.digest, rules.digest(receipt), output.digest)
        given = {"matched": output.matched, "unmatched_bank": output.unmatched_bank, "unmatched_books": output.unmatched_books}
        gate("counts-match", given == counts_of(receipt), counts_of(receipt), given)
        broken = rules.problems(*rules.rule_inputs(reference), *receipt_reconciliation(receipt))
        gate("receipt-rules", not broken, [], broken)
    if not all(found.get(name) for name in GATES):
        rows += [constraint(name, TEXT[name], None) for name in TEXT if name not in found]
        return result(False, explain(failed(rows)[0]), score=0.0, constraints=rows)

    matches, unmatched_bank, unmatched_books = receipt_reconciliation(receipt)
    graded = grade(reference, matches, unmatched_bank, unmatched_books)
    rows.append(constraint("matches-right", TEXT["matches-right"], graded["exact_pairs"], graded["missed"], graded["wrong"]))
    unmatched_ok = graded["exact_unmatched"]
    truth_alone = sorted(list(reference.unmatched_bank) + list(reference.unmatched_books))
    rows.append(constraint("unmatched-right", TEXT["unmatched-right"], unmatched_ok, truth_alone, sorted(unmatched_bank + unmatched_books)))
    valid = graded["exact_pairs"] and unmatched_ok
    details = {key: graded[key] for key in ("pairs_f1", "unmatched_jaccard", "true_pairs", "right_pairs", "unmatched_right", "unmatched_true")}
    if valid:
        message = (
            f"All {len(rows)} checks hold: {plural(len(matches), 'bank line')} matched to {plural(graded['true_pairs'], 'book entry', 'book entries')}, "
            f"{plural(len(unmatched_bank), 'bank line')} and {plural(len(unmatched_books), 'book entry', 'book entries')} rightly left unmatched."
        )
        return result(True, message, score=1.0, constraints=rows, **details)
    wrong = size(Counter(given_keys(reference, matches))) - graded["right_pairs"]
    message = (
        f"{graded['right_pairs']} of {graded['true_pairs']} matched pairs right ({wrong} wrong, "
        f"{graded['true_pairs'] - graded['right_pairs']} missed); {graded['unmatched_right']} of {graded['unmatched_true']} unmatched items right"
    )
    return result(False, message, score=min(graded["score"], 0.99), constraints=rows, **details)
