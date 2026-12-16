from inventory_api import available


def test_typical_input():
    assert available(10, 3) == 7


def test_edge_input():
    assert available(1, 3) == 0
