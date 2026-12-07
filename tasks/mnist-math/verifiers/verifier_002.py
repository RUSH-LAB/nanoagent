"""Use case 002 of mnist-math."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "budget.png": [
        "236176",  # row 1: test 6193, test 8070, test 8760, test 2283, test 4049, test 7042
        "8696",  # row 3: test 5589, test 5286, test 9142, test 8831
        "6646",  # row 4: test 3362, test 6207, test 8121, test 8990
        "6061",  # row 5: test 8041, test 6293, test 7949, test 2359
        "6924",  # row 6: test 8760, test 6318, test 3223, test 6543
        "7215",  # row 7: test 5795, test 7497, test 3815, test 7142
        "6078",  # row 8: test 7042, test 8671, test 5789, test 709
        "6857",  # row 9: test 5286, test 2111, test 5400, test 5540
        "6252",  # row 10: test 8831, test 3116, test 3814, test 418
        "5275",  # row 11: test 518, test 8721, test 8791, test 8214
        "8956",  # row 12: test 718, test 4184, test 5160, test 3362
        "4366",  # row 13: test 5817, test 8471, test 6207, test 8990
        "9633",  # row 14: test 8784, test 8041, test 8777, test 6365
        "8073",  # row 15: test 9420, test 5865, test 494, test 6413
        "9246",  # row 16: test 9292, test 6193, test 9047, test 7949
        "7601",  # row 17: test 0, test 8760, test 3325, test 3648
        "5169",  # row 18: test 8878, test 6224, test 7042, test 8001
        "9745",  # row 19: test 7318, test 6960, test 6367, test 6483
        "4293",  # row 20: test 7520, test 3223, test 5388, test 8713
        "5395",  # row 21: test 1471, test 6982, test 4843, test 7142
        "6522",  # row 22: test 5286, test 5400, test 8721, test 6193
        "6969",  # row 23: test 8831, test 9142, test 3362, test 6318
        "9661",  # row 24: test 4184, test 6207, test 8990, test 1030
        "6472",  # row 25: test 8041, test 7885, test 6361, test 3223
        "3594",  # row 26: test 5606, test 3814, test 8784, test 5362
        "8136",  # row 27: test 3845, test 537, test 686, test 7949
        "5936",  # row 28: test 518, test 9292, test 8070, test 8760
        "7845",  # row 29: test 4049, test 2579, test 9805, test 8214
        "8086",  # row 30: test 6248, test 8127, test 8585, test 7042
        "8877",  # row 31: test 5589, test 709, test 5795, test 5789
        "5953",  # row 32: test 5160, test 8001, test 8878, test 8471
        "5667",  # row 33: test 6483, test 5286, test 8831, test 5540
        "3368",  # row 34: test 8777, test 6365, test 3362, test 2111
        "4187",  # row 35: test 8121, test 4021, test 718, test 8791
        "7526",  # row 36: test 494, test 1471, test 7497, test 6207
        "6800",  # row 37: test 8990, test 9420, test 6280, test 7289
    ],
}
EXPECTED = solve("subtract", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
