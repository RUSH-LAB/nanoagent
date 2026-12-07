"""Use case 001 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images. Each cell is,
# pixel for pixel, the MNIST sample in the comment (its set and index), and its digit is that sample's label.
DIGITS = [
    "7232",  # day_01.png: test 4049, test 8721, test 8070, test 6193
    "7387",  # day_02.png: test 5795, test 8471, test 9420, test 5789
    "9854",  # day_03.png: test 8784, test 3845, test 8214, test 6367
    "5877",  # day_04.png: test 5160, test 2579, test 5540, test 8791
    "4880",  # day_05.png: test 7520, test 6248, test 8585, test 7289
    "8151",  # day_06.png: test 5589, test 3815, test 8878, test 3648
    "2823",  # day_07.png: test 3223, test 709, test 7497, test 8777
    "7402",  # day_08.png: test 494, test 7885, test 4631, test 3116
    "5521",  # day_09.png: test 6483, test 1471, test 418, test 6224
    "3004",  # day_10.png: test 6365, test 6133, test 6293, test 5362
    "7533",  # day_11.png: test 0, test 7142, test 6413, test 8713
    "6100",  # day_12.png: test 8831, test 1030, test 8671, test 5865
    "4009",  # day_13.png: test 9805, test 3325, test 8127, test 9292
    "3673",  # day_14.png: test 6982, test 3362, test 6960, test 5606
    "2109",  # day_15.png: test 8721, test 537, test 6280, test 8001
    "1032",  # day_16.png: test 4021, test 7289, test 686, test 6193
    "9934",  # day_17.png: test 7318, test 5388, test 8070, test 8121
    "3468",  # day_18.png: test 8471, test 6543, test 6207, test 2111
    "6183",  # day_19.png: test 8990, test 8740, test 718, test 8777
    "1323",  # day_20.png: test 2283, test 6365, test 3223, test 6413
    "5039",  # day_21.png: test 5400, test 4631, test 8713, test 4843
    "2683",  # day_22.png: test 8721, test 8041, test 9420, test 6982
    "2843",  # day_23.png: test 6193, test 3845, test 5817, test 5606
    "2028",  # day_24.png: test 3223, test 6133, test 7497, test 2579
    "6640",  # day_25.png: test 7949, test 8760, test 9047, test 6293
    "2706",  # day_26.png: test 3116, test 6361, test 8671, test 7042
    "8146",  # day_27.png: test 6248, test 2359, test 6367, test 5286
    "4417",  # day_28.png: test 7520, test 7885, test 3815, test 4049
    "2826",  # day_29.png: test 418, test 8585, test 8721, test 8831
    "9308",  # day_30.png: test 9142, test 686, test 5865, test 5589
    "9083",  # day_31.png: test 6318, test 3325, test 709, test 8070
    "7737",  # day_32.png: test 5795, test 5789, test 8471, test 5540
    "5905",  # day_33.png: test 3814, test 4184, test 8127, test 518
    "6452",  # day_34.png: test 3362, test 5362, test 8214, test 6193
    "8319",  # day_35.png: test 2111, test 8777, test 3648, test 8784
    "4689",  # day_36.png: test 9805, test 6207, test 718, test 9292
    "4734",  # day_37.png: test 8121, test 8791, test 6365, test 6543
    "4428",  # day_38.png: test 5817, test 9047, test 3223, test 9420
    "1922",  # day_39.png: test 6224, test 8001, test 8721, test 6193
    "3782",  # day_40.png: test 6413, test 494, test 3845, test 3223
    "7445",  # day_41.png: test 0, test 6367, test 7520, test 5160
    "4588",  # day_42.png: test 7885, test 8878, test 2579, test 6248
    "3901",  # day_43.png: test 8713, test 7318, test 6280, test 1030
    "1796",  # day_44.png: test 537, test 6960, test 5388, test 8990
    "2516",  # day_45.png: test 7497, test 6483, test 4021, test 8041
    "4920",  # day_46.png: test 5362, test 4843, test 3116, test 7289
    "7820",  # day_47.png: test 6361, test 8585, test 418, test 4631
    "3243",  # day_48.png: test 6982, test 8721, test 9805, test 5606
    "1326",  # day_49.png: test 8740, test 686, test 6193, test 7949
    "2025",  # day_50.png: test 3223, test 6133, test 8721, test 1471
]
EXPECTED = solve("add", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
