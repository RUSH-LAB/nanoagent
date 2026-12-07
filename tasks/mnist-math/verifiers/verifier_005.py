"""Use case 005 of mnist-math."""

from answer import check_answer, solve

# The numbers written on each sheet, in the order the prompt names the sheets, top row first, each with the row of
# boxes it sits on (row 0 is the top one). Each digit box is the MNIST sample in the comment (its set and index) with
# its pixels inverted, and its digit is that sample's label.
SHEETS = {
    "stock_count.png": [
        "0814",  # row 1: test 6293, test 8585, test 6224, test 7885
        "0157",  # row 2: test 8671, test 1030, test 518, test 6361
        "0356",  # row 3: test 5865, test 6365, test 8214, test 7949
        "0683",  # row 4: test 3325, test 8760, test 5589, test 6413
        "0112",  # row 5: test 8127, test 537, test 4021, test 6193
        "0091",  # row 6: test 6280, test 7289, test 5388, test 8740
        "0571",  # row 7: test 4631, test 5160, test 4049, test 2283
        "0052",  # row 8: test 6133, test 6293, test 8878, test 3223
        "0293",  # row 9: test 8671, test 7497, test 4843, test 8713
        "0205",  # row 10: test 5865, test 3116, test 3325, test 6483
        "0384",  # row 11: test 8127, test 6982, test 709, test 5362
        "0899",  # row 12: test 6280, test 2111, test 9142, test 6318
        "0512",  # row 13: test 7289, test 1471, test 2359, test 418
        "0275",  # row 14: test 4631, test 8721, test 5795, test 7142
        "0550",  # row 15: test 6133, test 5400, test 3814, test 6293
        "0767",  # row 16: test 8671, test 5789, test 7042, test 5540
        "0921",  # row 17: test 5865, test 4184, test 6193, test 3815
        "0747",  # row 18: test 3325, test 8791, test 9805, test 494
        "0200",  # row 19: test 8127, test 3223, test 6280, test 7289
        "0363",  # row 20: test 4631, test 5606, test 5286, test 686
        "0427",  # row 21: test 6133, test 8121, test 8721, test 0
        "0007",  # row 22: test 6293, test 8671, test 5865, test 6960
        "0794",  # row 23: test 3325, test 6361, test 8784, test 6543
        "0679",  # row 24: test 8127, test 8831, test 4049, test 9292
        "0582",  # row 25: test 6280, test 518, test 718, test 6193
        "0489",  # row 26: test 7289, test 5817, test 9420, test 8001
        "0045",  # row 27: test 4631, test 6133, test 9047, test 8214
        "0179",  # row 28: test 6293, test 3648, test 5795, test 7318
        "0279",  # row 29: test 8671, test 3223, test 5789, test 5388
        "0051",  # row 30: test 5865, test 3325, test 5160, test 6224
        "0877",  # row 31: test 8127, test 3845, test 5540, test 8791
        "0403",  # row 32: test 6280, test 6367, test 7289, test 8070
        "0605",  # row 33: test 4631, test 3362, test 6133, test 8878
        "0166",  # row 34: test 6293, test 1030, test 6207, test 8990
        "0231",  # row 35: test 8671, test 7497, test 8471, test 537
        "0749",  # row 36: test 5865, test 494, test 7520, test 4843
        "0122",  # row 37: test 3325, test 4021, test 3116, test 418
        "0510",  # row 38: test 8127, test 6483, test 8740, test 6280
        "0280",  # row 39: test 7289, test 8721, test 2579, test 4631
        "0328",  # row 40: test 6133, test 8777, test 6193, test 6248
    ],
}
EXPECTED = solve("add", SHEETS)


def check(run):
    return check_answer(run, EXPECTED)
