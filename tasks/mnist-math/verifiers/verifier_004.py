"""Use case 004 of mnist-math."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "note.png": [
        "31900044",  # row 1: test 8777, test 3648, test 7318, test 7289, test 4631, test 6133, test 9047, test 6367
        "754",  # row 2: test 6960, test 3814, test 7520
    ],
}
EXPECTED = solve("divide", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
