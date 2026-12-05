"""Use case 003 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images. Each cell is,
# pixel for pixel, the MNIST sample in the comment (its set and index), and its digit is that sample's label.
DIGITS = [
    "53",  # score_01.png: test 7142, test 6413
    "87",  # score_02.png: test 3845, test 0
    "41",  # score_03.png: test 6543, test 8740
    "76",  # score_04.png: test 6960, test 8041
    "57",  # score_05.png: test 5400, test 6361
    "68",  # score_06.png: test 7949, test 2579
    "74",  # score_07.png: test 4049, test 5817
    "78",  # score_08.png: test 5795, test 6248
    "89",  # score_09.png: test 8585, test 7318
    "53",  # score_10.png: test 3814, test 8713
    "91",  # score_11.png: test 5388, test 2283
    "83",  # score_12.png: test 5589, test 6982
    "48",  # score_13.png: test 9047, test 709
    "58",  # score_14.png: test 518, test 2111
    "42",  # score_15.png: test 6367, test 3116
    "98",  # score_16.png: test 4843, test 718
    "86",  # score_17.png: test 9420, test 8760
    "48",  # score_18.png: test 7520, test 3845
    "86",  # score_19.png: test 2579, test 7042
    "99",  # score_20.png: test 9142, test 6318
    "56",  # score_21.png: test 8214, test 5286
    "84",  # score_22.png: test 6248, test 7885
    "45",  # score_23.png: test 5362, test 5160
    "79",  # score_24.png: test 5789, test 4184
    "67",  # score_25.png: test 8831, test 5540
    "91",  # score_26.png: test 8784, test 2359
    "94",  # score_27.png: test 9292, test 9805
    "85",  # score_28.png: test 8585, test 8878
    "96",  # score_29.png: test 8001, test 3362
    "60",  # score_30.png: test 6207, test 4631
    "94",  # score_31.png: test 7318, test 8121
    "72",  # score_32.png: test 8791, test 418
    "56",  # score_33.png: test 6483, test 8990
    "70",  # score_34.png: test 494, test 6133
    "70",  # score_35.png: test 0, test 6293
    "45",  # score_36.png: test 6543, test 1471
    "98",  # score_37.png: test 5388, test 5589
    "76",  # score_38.png: test 6960, test 8041
    "86",  # score_39.png: test 709, test 7949
    "99",  # score_40.png: test 4843, test 9142
    "66",  # score_41.png: test 8760, test 7042
    "74",  # score_42.png: test 6361, test 5817
    "70",  # score_43.png: test 4049, test 8671
    "85",  # score_44.png: test 2111, test 7142
    "56",  # score_45.png: test 5400, test 5286
    "70",  # score_46.png: test 5795, test 5865
    "62",  # score_47.png: test 8831, test 8721
    "84",  # score_48.png: test 718, test 9047
    "79",  # score_49.png: test 5789, test 6318
    "85",  # score_50.png: test 9420, test 3814
    "61",  # score_51.png: test 3362, test 3815
    "68",  # score_52.png: test 6207, test 3845
    "54",  # score_53.png: test 518, test 6367
    "57",  # score_54.png: test 8214, test 5540
    "52",  # score_55.png: test 5160, test 6193
    "83",  # score_56.png: test 2579, test 5606
    "60",  # score_57.png: test 8990, test 3325
    "64",  # score_58.png: test 8041, test 7520
    "86",  # score_59.png: test 6248, test 7949
    "98",  # score_60.png: test 4184, test 8585
    "83",  # score_61.png: test 5589, test 686
    "68",  # score_62.png: test 8760, test 709
    "44",  # score_63.png: test 7885, test 5362
    "73",  # score_64.png: test 8791, test 8070
    "63",  # score_65.png: test 7042, test 8471
    "98",  # score_66.png: test 8784, test 2111
    "64",  # score_67.png: test 5286, test 9805
    "50",  # score_68.png: test 8878, test 8127
    "85",  # score_69.png: test 718, test 6483
    "92",  # score_70.png: test 9292, test 3223
    "88",  # score_71.png: test 9420, test 3845
    "68",  # score_72.png: test 8831, test 2579
    "97",  # score_73.png: test 8001, test 494
    "48",  # score_74.png: test 8121, test 6248
    "56",  # score_75.png: test 1471, test 3362
    "60",  # score_76.png: test 6207, test 6280
    "56",  # score_77.png: test 7142, test 8990
    "46",  # score_78.png: test 6543, test 8041
    "47",  # score_79.png: test 5817, test 0
    "52",  # score_80.png: test 5400, test 8721
]
EXPECTED = solve("average", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
