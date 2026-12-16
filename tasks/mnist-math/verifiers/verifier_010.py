"""Use case 010 of mnist-math: one number on the first sheet less every number on the second, with a blank line between them."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "opening.png": [
        "3420",  # row 1: test 68, test 42, test 35, test 101
    ],
    "sales.png": [
        "385",  # row 1: test 87, test 134, test 102
        "1260",  # row 2: test 37, test 82, test 66, test 71
        "947",  # row 4: test 78, test 4, test 60
        "402",  # row 5: test 19, test 13, test 106
    ],
}
EXPECTED = solve("subtract", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
