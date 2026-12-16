"""Use case 009 of mnist-math: a fixed-box form whose leading zeros don't count, divided with a remainder."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "fair_form.png": [
        "01875",  # row 1: test 101, test 37, test 134, test 60, test 102
        "00016",  # row 2: test 71, test 13, test 28, test 29, test 66
    ],
}
EXPECTED = solve("divide", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
