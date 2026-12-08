"""Use case 010 of identifier-validator: two copies of an Irish IBAN, one with two digits swapped. The skill gives no
order for several identifiers in a message, so either order of the two four-line groups is right."""

from identifiers import check_lines, lines

# What the message gives: the two IBANs as written, first then second.
FIRST = lines("iban", "IE29 AIBK 9311 5212 3456 78")
SECOND = lines("iban", "IE29 AIBK 9311 5221 3456 78")
EXPECTED = FIRST + SECOND


def check(run):
    result = check_lines(run, EXPECTED)
    if not result["correct"] and check_lines(run, SECOND + FIRST)["correct"]:
        return {"correct": True, "reason": "the answer matches, the second IBAN first"}
    return result
