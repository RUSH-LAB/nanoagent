"""Use case 001 of mnist-math."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "lemonade.png": [
        "7232",  # row 1: test 4049, test 8721, test 8070, test 6193
        "7387",  # row 2: test 5795, test 8471, test 9420, test 5789
        "9854",  # row 3: test 8784, test 3845, test 8214, test 6367
        "5877",  # row 4: test 5160, test 2579, test 5540, test 8791
        "4880",  # row 5: test 7520, test 6248, test 8585, test 7289
        "8151",  # row 6: test 5589, test 3815, test 8878, test 3648
        "2823",  # row 7: test 3223, test 709, test 7497, test 8777
        "7402",  # row 9: test 494, test 7885, test 4631, test 3116
        "5521",  # row 10: test 6483, test 1471, test 418, test 6224
        "3004",  # row 11: test 6365, test 6133, test 6293, test 5362
        "7533",  # row 12: test 0, test 7142, test 6413, test 8713
        "6100",  # row 13: test 8831, test 1030, test 8671, test 5865
        "4009",  # row 14: test 9805, test 3325, test 8127, test 9292
        "3673",  # row 15: test 6982, test 3362, test 6960, test 5606
        "2109",  # row 17: test 8721, test 537, test 6280, test 8001
        "1032",  # row 18: test 4021, test 7289, test 686, test 6193
        "9934",  # row 19: test 7318, test 5388, test 8070, test 8121
        "3468",  # row 20: test 8471, test 6543, test 6207, test 2111
        "6183",  # row 21: test 8990, test 8740, test 718, test 8777
        "1323",  # row 22: test 2283, test 6365, test 3223, test 6413
        "5039",  # row 23: test 5400, test 4631, test 8713, test 4843
        "2683",  # row 25: test 8721, test 8041, test 9420, test 6982
        "2843",  # row 26: test 6193, test 3845, test 5817, test 5606
        "2028",  # row 27: test 3223, test 6133, test 7497, test 2579
        "6640",  # row 28: test 7949, test 8760, test 9047, test 6293
        "2706",  # row 29: test 3116, test 6361, test 8671, test 7042
        "8146",  # row 30: test 6248, test 2359, test 6367, test 5286
        "4417",  # row 31: test 7520, test 7885, test 3815, test 4049
        "2826",  # row 33: test 418, test 8585, test 8721, test 8831
        "9308",  # row 34: test 9142, test 686, test 5865, test 5589
        "9083",  # row 35: test 6318, test 3325, test 709, test 8070
        "7737",  # row 36: test 5795, test 5789, test 8471, test 5540
        "5905",  # row 37: test 3814, test 4184, test 8127, test 518
        "6452",  # row 38: test 3362, test 5362, test 8214, test 6193
        "8319",  # row 39: test 2111, test 8777, test 3648, test 8784
        "4689",  # row 41: test 9805, test 6207, test 718, test 9292
        "4734",  # row 42: test 8121, test 8791, test 6365, test 6543
        "4428",  # row 43: test 5817, test 9047, test 3223, test 9420
        "1922",  # row 44: test 6224, test 8001, test 8721, test 6193
        "3782",  # row 45: test 6413, test 494, test 3845, test 3223
        "7445",  # row 46: test 0, test 6367, test 7520, test 5160
        "4588",  # row 47: test 7885, test 8878, test 2579, test 6248
        "3901",  # row 49: test 8713, test 7318, test 6280, test 1030
        "1796",  # row 50: test 537, test 6960, test 5388, test 8990
        "2516",  # row 51: test 7497, test 6483, test 4021, test 8041
        "4920",  # row 52: test 5362, test 4843, test 3116, test 7289
        "7820",  # row 53: test 6361, test 8585, test 418, test 4631
        "3243",  # row 54: test 6982, test 8721, test 9805, test 5606
        "1326",  # row 55: test 8740, test 686, test 6193, test 7949
        "2025",  # row 57: test 3223, test 6133, test 8721, test 1471
    ],
}
EXPECTED = solve("add", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
