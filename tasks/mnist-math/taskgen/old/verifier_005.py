"""Use case 005 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images. Each cell is,
# pixel for pixel, the MNIST sample in the comment (its set and index), and its digit is that sample's label.
DIGITS = [
    "0814",  # line_01.png: test 6293, test 8585, test 6224, test 7885
    "0157",  # line_02.png: test 8671, test 1030, test 518, test 6361
    "0356",  # line_03.png: test 5865, test 6365, test 8214, test 7949
    "0683",  # line_04.png: test 3325, test 8760, test 5589, test 6413
    "0112",  # line_05.png: test 8127, test 537, test 4021, test 6193
    "0091",  # line_06.png: test 6280, test 7289, test 5388, test 8740
    "0571",  # line_07.png: test 4631, test 5160, test 4049, test 2283
    "0052",  # line_08.png: test 6133, test 6293, test 8878, test 3223
    "0293",  # line_09.png: test 8671, test 7497, test 4843, test 8713
    "0205",  # line_10.png: test 5865, test 3116, test 3325, test 6483
    "0384",  # line_11.png: test 8127, test 6982, test 709, test 5362
    "0899",  # line_12.png: test 6280, test 2111, test 9142, test 6318
    "0512",  # line_13.png: test 7289, test 1471, test 2359, test 418
    "0275",  # line_14.png: test 4631, test 8721, test 5795, test 7142
    "0550",  # line_15.png: test 6133, test 5400, test 3814, test 6293
    "0767",  # line_16.png: test 8671, test 5789, test 7042, test 5540
    "0921",  # line_17.png: test 5865, test 4184, test 6193, test 3815
    "0747",  # line_18.png: test 3325, test 8791, test 9805, test 494
    "0200",  # line_19.png: test 8127, test 3223, test 6280, test 7289
    "0363",  # line_20.png: test 4631, test 5606, test 5286, test 686
    "0427",  # line_21.png: test 6133, test 8121, test 8721, test 0
    "0007",  # line_22.png: test 6293, test 8671, test 5865, test 6960
    "0794",  # line_23.png: test 3325, test 6361, test 8784, test 6543
    "0679",  # line_24.png: test 8127, test 8831, test 4049, test 9292
    "0582",  # line_25.png: test 6280, test 518, test 718, test 6193
    "0489",  # line_26.png: test 7289, test 5817, test 9420, test 8001
    "0045",  # line_27.png: test 4631, test 6133, test 9047, test 8214
    "0179",  # line_28.png: test 6293, test 3648, test 5795, test 7318
    "0279",  # line_29.png: test 8671, test 3223, test 5789, test 5388
    "0051",  # line_30.png: test 5865, test 3325, test 5160, test 6224
    "0877",  # line_31.png: test 8127, test 3845, test 5540, test 8791
    "0403",  # line_32.png: test 6280, test 6367, test 7289, test 8070
    "0605",  # line_33.png: test 4631, test 3362, test 6133, test 8878
    "0166",  # line_34.png: test 6293, test 1030, test 6207, test 8990
    "0231",  # line_35.png: test 8671, test 7497, test 8471, test 537
    "0749",  # line_36.png: test 5865, test 494, test 7520, test 4843
    "0122",  # line_37.png: test 3325, test 4021, test 3116, test 418
    "0510",  # line_38.png: test 8127, test 6483, test 8740, test 6280
    "0280",  # line_39.png: test 7289, test 8721, test 2579, test 4631
    "0328",  # line_40.png: test 6133, test 8777, test 6193, test 6248
]
EXPECTED = solve("add", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
