"""Use case 007 of mnist-math: spending more than was saved, so the result is negative and the order is never swapped."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "savings.png": [
        "1500",  # row 1: test 37, test 102, test 101, test 71
        "320",  # row 2: test 68, test 35, test 13
        "475",  # row 3: test 42, test 60, test 45
        "260",  # row 5: test 82, test 66, test 28
        "199",  # row 6: test 29, test 78, test 9
        "410",  # row 7: test 4, test 46, test 69
    ],
}
EXPECTED = solve("subtract", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
