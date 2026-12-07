from tidewatch.gauge import outside_band


def test_band():
    assert list(outside_band([0.1, 1.0, 3.5], 0.2, 3.1)) == [0, 2]
