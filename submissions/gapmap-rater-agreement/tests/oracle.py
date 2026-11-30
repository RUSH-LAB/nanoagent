"""An independent implementation of the rules, written from the task's instructions alone with the textbook
Fleiss definition (P-bar the mean of per-gap agreement, Pe the sum of squared label proportions, kappa =
(P-bar - Pe) / (1 - Pe), in exact Fractions) and collections.Counter for the majority. The plugin uses the
integer formula and gcd, and this imports nothing of it, so the tests compare two readings of the same rules."""

from collections import Counter
from fractions import Fraction


def oracle(labels, gaps, selected):
    """{complete_gaps, label_totals, kappa, gaps} for a raw table and a rater selection."""
    n = len(selected)
    complete = [gap for gap in gaps if set(selected) <= set(gap["ratings"])]
    votes = [Counter(gap["ratings"][rater] for rater in selected) for gap in complete]
    totals = sum(votes, Counter())
    kappa = None
    if complete:
        p_bar = sum(Fraction(sum(count * (count - 1) for count in found.values()), n * (n - 1)) for found in votes) / len(complete)
        p_e = sum(Fraction(totals[label], len(complete) * n) ** 2 for label in labels)
        if p_e != 1:
            value = (p_bar - p_e) / (1 - p_e)
            kappa = {"numerator": value.numerator, "denominator": value.denominator}
    results = []
    for gap in sorted(gaps, key=lambda gap: gap["gap_id"]):
        found = Counter(gap["ratings"][rater] for rater in selected if rater in gap["ratings"])
        top = found.most_common(2)
        majority = top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None
        unanimous = len(found) == 1 and sum(found.values()) == n
        results.append({"gap_id": gap["gap_id"], "majority": majority, "unanimous": unanimous})
    return {
        "complete_gaps": len(complete),
        "label_totals": [{"label": label, "votes": totals[label]} for label in labels],
        "kappa": kappa,
        "gaps": results,
    }
