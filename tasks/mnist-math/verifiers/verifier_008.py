"""Use case 008 of mnist-math: two sheets taken in the order named, not their file names, and an average of exactly 16.125 rounded half up."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "scan_2.png": [
        "17",  # row 1: test 57, test 60
        "20",  # row 2: test 82, test 101
        "14",  # row 4: test 2, test 42
        "19",  # row 5: test 40, test 78
    ],
    "scan_1.png": [
        "16",  # row 1: test 37, test 66
        "18",  # row 2: test 29, test 134
        "12",  # row 3: test 46, test 35
        "13",  # row 4: test 14, test 68
    ],
}
EXPECTED = solve("average", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
