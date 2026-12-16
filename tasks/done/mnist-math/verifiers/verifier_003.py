"""Use case 003 of mnist-math."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "marks_9b.png": [
        "53",  # row 1: test 7142, test 6413
        "87",  # row 2: test 3845, test 0
        "41",  # row 3: test 6543, test 8740
        "76",  # row 4: test 6960, test 8041
        "57",  # row 5: test 5400, test 6361
        "68",  # row 6: test 7949, test 2579
        "74",  # row 7: test 4049, test 5817
        "78",  # row 8: test 5795, test 6248
        "89",  # row 9: test 8585, test 7318
        "53",  # row 10: test 3814, test 8713
        "91",  # row 11: test 5388, test 2283
        "83",  # row 12: test 5589, test 6982
        "48",  # row 13: test 9047, test 709
        "58",  # row 14: test 518, test 2111
        "42",  # row 15: test 6367, test 3116
        "98",  # row 16: test 4843, test 718
        "86",  # row 17: test 9420, test 8760
        "48",  # row 18: test 7520, test 3845
        "86",  # row 19: test 2579, test 7042
        "99",  # row 20: test 9142, test 6318
        "56",  # row 21: test 8214, test 5286
        "84",  # row 22: test 6248, test 7885
        "45",  # row 23: test 5362, test 5160
        "79",  # row 24: test 5789, test 4184
        "67",  # row 25: test 8831, test 5540
        "91",  # row 26: test 8784, test 2359
        "94",  # row 27: test 9292, test 9805
        "85",  # row 28: test 8585, test 8878
        "96",  # row 29: test 8001, test 3362
        "60",  # row 30: test 6207, test 4631
        "94",  # row 31: test 7318, test 8121
        "72",  # row 32: test 8791, test 418
        "56",  # row 33: test 6483, test 8990
        "70",  # row 34: test 494, test 6133
        "70",  # row 35: test 0, test 6293
        "45",  # row 36: test 6543, test 1471
        "98",  # row 37: test 5388, test 5589
        "76",  # row 38: test 6960, test 8041
        "86",  # row 39: test 709, test 7949
        "99",  # row 40: test 4843, test 9142
    ],
    "marks_9a.png": [
        "66",  # row 1: test 8760, test 7042
        "74",  # row 2: test 6361, test 5817
        "70",  # row 3: test 4049, test 8671
        "85",  # row 4: test 2111, test 7142
        "56",  # row 5: test 5400, test 5286
        "70",  # row 6: test 5795, test 5865
        "62",  # row 7: test 8831, test 8721
        "84",  # row 8: test 718, test 9047
        "79",  # row 9: test 5789, test 6318
        "85",  # row 10: test 9420, test 3814
        "61",  # row 11: test 3362, test 3815
        "68",  # row 12: test 6207, test 3845
        "54",  # row 13: test 518, test 6367
        "57",  # row 14: test 8214, test 5540
        "52",  # row 15: test 5160, test 6193
        "83",  # row 16: test 2579, test 5606
        "60",  # row 17: test 8990, test 3325
        "64",  # row 18: test 8041, test 7520
        "86",  # row 19: test 6248, test 7949
        "98",  # row 20: test 4184, test 8585
        "83",  # row 21: test 5589, test 686
        "68",  # row 22: test 8760, test 709
        "44",  # row 23: test 7885, test 5362
        "73",  # row 24: test 8791, test 8070
        "63",  # row 25: test 7042, test 8471
        "98",  # row 26: test 8784, test 2111
        "64",  # row 27: test 5286, test 9805
        "50",  # row 28: test 8878, test 8127
        "85",  # row 29: test 718, test 6483
        "92",  # row 30: test 9292, test 3223
        "88",  # row 31: test 9420, test 3845
        "68",  # row 32: test 8831, test 2579
        "97",  # row 33: test 8001, test 494
        "48",  # row 34: test 8121, test 6248
        "56",  # row 35: test 1471, test 3362
        "60",  # row 36: test 6207, test 6280
        "56",  # row 37: test 7142, test 8990
        "46",  # row 38: test 6543, test 8041
        "47",  # row 39: test 5817, test 0
        "52",  # row 40: test 5400, test 8721
    ],
}
EXPECTED = solve("average", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
