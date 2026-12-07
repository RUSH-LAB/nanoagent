"""Use case 002 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images. Each cell is,
# pixel for pixel, the MNIST sample in the comment (its set and index), and its digit is that sample's label.
DIGITS = [
    "236176",  # budget.png: test 6193, test 8070, test 8760, test 2283, test 4049, test 7042
    "8696",  # bill_01.png: test 5589, test 5286, test 9142, test 8831
    "6646",  # bill_02.png: test 3362, test 6207, test 8121, test 8990
    "6061",  # bill_03.png: test 8041, test 6293, test 7949, test 2359
    "6924",  # bill_04.png: test 8760, test 6318, test 3223, test 6543
    "7215",  # bill_05.png: test 5795, test 7497, test 3815, test 7142
    "6078",  # bill_06.png: test 7042, test 8671, test 5789, test 709
    "6857",  # bill_07.png: test 5286, test 2111, test 5400, test 5540
    "6252",  # bill_08.png: test 8831, test 3116, test 3814, test 418
    "5275",  # bill_09.png: test 518, test 8721, test 8791, test 8214
    "8956",  # bill_10.png: test 718, test 4184, test 5160, test 3362
    "4366",  # bill_11.png: test 5817, test 8471, test 6207, test 8990
    "9633",  # bill_12.png: test 8784, test 8041, test 8777, test 6365
    "8073",  # bill_13.png: test 9420, test 5865, test 494, test 6413
    "9246",  # bill_14.png: test 9292, test 6193, test 9047, test 7949
    "7601",  # bill_15.png: test 0, test 8760, test 3325, test 3648
    "5169",  # bill_16.png: test 8878, test 6224, test 7042, test 8001
    "9745",  # bill_17.png: test 7318, test 6960, test 6367, test 6483
    "4293",  # bill_18.png: test 7520, test 3223, test 5388, test 8713
    "5395",  # bill_19.png: test 1471, test 6982, test 4843, test 7142
    "6522",  # bill_20.png: test 5286, test 5400, test 8721, test 6193
    "6969",  # bill_21.png: test 8831, test 9142, test 3362, test 6318
    "9661",  # bill_22.png: test 4184, test 6207, test 8990, test 1030
    "6472",  # bill_23.png: test 8041, test 7885, test 6361, test 3223
    "3594",  # bill_24.png: test 5606, test 3814, test 8784, test 5362
    "8136",  # bill_25.png: test 3845, test 537, test 686, test 7949
    "5936",  # bill_26.png: test 518, test 9292, test 8070, test 8760
    "7845",  # bill_27.png: test 4049, test 2579, test 9805, test 8214
    "8086",  # bill_28.png: test 6248, test 8127, test 8585, test 7042
    "8877",  # bill_29.png: test 5589, test 709, test 5795, test 5789
    "5953",  # bill_30.png: test 5160, test 8001, test 8878, test 8471
    "5667",  # bill_31.png: test 6483, test 5286, test 8831, test 5540
    "3368",  # bill_32.png: test 8777, test 6365, test 3362, test 2111
    "4187",  # bill_33.png: test 8121, test 4021, test 718, test 8791
    "7526",  # bill_34.png: test 494, test 1471, test 7497, test 6207
    "6800",  # bill_35.png: test 8990, test 9420, test 6280, test 7289
]
EXPECTED = solve("subtract", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
