"""Use case 004 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images. Each cell is,
# pixel for pixel, the MNIST sample in the comment (its set and index), and its digit is that sample's label.
DIGITS = [
    "31900044",  # total.png: test 8777, test 3648, test 7318, test 7289, test 4631, test 6133, test 9047, test 6367
    "754",  # people.png: test 6960, test 3814, test 7520
]
EXPECTED = solve("divide", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
