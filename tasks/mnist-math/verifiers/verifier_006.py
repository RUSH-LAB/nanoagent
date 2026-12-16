"""Use case 006 of mnist-math: three numbers multiplied."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "delivery_note.png": [
        "6",  # row 1: test 66
        "48",  # row 2: test 42, test 134
        "24",  # row 3: test 35, test 4
    ],
}
EXPECTED = solve("multiply", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
