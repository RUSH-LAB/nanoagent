"""The agreement rules, G1 to G6, and the checks on a ratings table and a rater selection they need, in
standard-library code on plain values (strings, ints, lists and dicts) with integer arithmetic only and no
file I/O. verifier/rules.py is a byte-for-byte copy: the server builds the answer key with it and the
verifier recomputes the answer with it."""

import math

DATASETS = ("small", "standard", "edge-cases")
FEWEST_LABELS, FEWEST_RATERS = 2, 2  # a table's labels, and a selection's raters
MOST_NAMED = 5  # the wrong fields a verdict's message names


def list_problem(items, what):
    """What is wrong with a list meant to be non-empty strings, unique and sorted ascending, or None."""
    for item in items:
        if not isinstance(item, str) or item == "":
            return f"{what} {item!r} is not a non-empty string"
    repeated = sorted({item for item in items if items.count(item) > 1})
    if repeated:
        return f"{what} {repeated[0]!r} is listed more than once"
    if items != sorted(items):
        first = next(index for index in range(len(items) - 1) if items[index] > items[index + 1])
        return f"{what}s are not sorted ascending: {items[first]!r} comes before {items[first + 1]!r}"
    return None


def ratings_problem(labels, raters, gaps):
    """What is wrong with a ratings table, in words, or None: at least 2 unique non-empty labels (in any
    fixed order), raters unique and sorted, and gaps {gap_id, pair, ratings} with unique sorted ids, a pair
    of strings, and ratings mapping known raters to known labels (a rater may be missing)."""
    if len(labels) < FEWEST_LABELS:
        return f"a table needs at least {FEWEST_LABELS} labels, not {len(labels)}"
    for label in labels:
        if not isinstance(label, str) or label == "":
            return f"label {label!r} is not a non-empty string"
    repeated = sorted({label for label in labels if labels.count(label) > 1})
    if repeated:
        return f"label {repeated[0]!r} is listed more than once"
    problem = list_problem(raters, "rater")
    if problem:
        return problem
    for gap in gaps:
        gap_id = gap["gap_id"]
        if not isinstance(gap_id, str) or gap_id == "":
            return f"gap id {gap_id!r} is not a non-empty string"
        if len(gap["pair"]) != 2 or not all(isinstance(concept, str) and concept for concept in gap["pair"]):
            return f"gap {gap_id}'s pair must be two non-empty strings"
        for rater, label in gap["ratings"].items():
            if rater not in raters:
                return f"gap {gap_id} is rated by {rater!r}, who is not a rater of the table"
            if label not in labels:
                return f"gap {gap_id}'s rating by {rater} is {label!r}, which is not a label of the table"
    return list_problem([gap["gap_id"] for gap in gaps], "gap id")


def selection_shape_problem(selected):
    """What is wrong with a rater selection on its own, or None: at least 2 distinct strings, sorted."""
    if len(selected) < FEWEST_RATERS:
        return f"raters must name at least {FEWEST_RATERS} raters, not {len(selected)}"
    problem = list_problem(selected, "selected rater")
    return problem and f"raters: {problem}"


def selection_problem(raters, selected):
    """What is wrong with a rater selection against the table's raters, or None."""
    problem = selection_shape_problem(selected)
    if problem:
        return problem
    unknown = [rater for rater in selected if rater not in raters]
    return f"raters: {unknown[0]!r} is not a rater of the table" if unknown else None


def counts(gap, labels, selected):
    """G1: the votes of the selected raters on a gap, per label in labels order."""
    votes = [gap["ratings"][rater] for rater in selected if rater in gap["ratings"]]
    return [votes.count(label) for label in labels]


def kappa(labels, gaps, selected):
    """G2-G4: (N, label_totals, kappa) over the complete gaps, kappa reduced to {numerator, denominator}
    with a positive denominator, or None when M squared equals T."""
    n = len(selected)
    complete = [counts(gap, labels, selected) for gap in gaps if all(rater in gap["ratings"] for rater in selected)]
    big_m = len(complete) * n
    s = sum(count * count for row in complete for count in row)
    totals = [sum(row[index] for row in complete) for index in range(len(labels))]
    t = sum(total * total for total in totals)
    denominator = (n - 1) * (big_m * big_m - t)
    if denominator == 0:
        return len(complete), totals, None
    numerator = big_m * (s - big_m) - (n - 1) * t
    common = math.gcd(numerator, denominator)
    return len(complete), totals, {"numerator": numerator // common, "denominator": denominator // common}


def gap_result(gap, labels, selected):
    """G5: a gap's majority (the label with strictly the most selected votes; None on a tie or with no
    votes) and whether it is unanimous (complete, and every selected rater gave one label)."""
    found = counts(gap, labels, selected)
    most = max(found)
    leaders = [label for label, count in zip(labels, found, strict=True) if count == most]
    majority = leaders[0] if most > 0 and len(leaders) == 1 else None
    return {"gap_id": gap["gap_id"], "majority": majority, "unanimous": most == len(selected)}


def agreement(labels, gaps, selected):
    """G1-G6: the output's computed fields, {complete_gaps, label_totals, kappa, gaps}."""
    complete, totals, found = kappa(labels, gaps, selected)
    return {
        "complete_gaps": complete,
        "label_totals": [{"label": label, "votes": total} for label, total in zip(labels, totals, strict=True)],
        "kappa": found,
        "gaps": [gap_result(gap, labels, selected) for gap in sorted(gaps, key=lambda gap: gap["gap_id"])],
    }
