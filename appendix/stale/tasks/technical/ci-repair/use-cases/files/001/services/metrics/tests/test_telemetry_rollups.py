from telemetry_rollups import average


def test_typical_input():
    assert average([1, 2, 6]) == 3


def test_edge_input():
    assert average([]) == 0
