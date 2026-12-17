from harbor_reports import cargo_total


def test_typical_input():
    assert cargo_total([{"tonnes": 5}, {"tonnes": 9}]) == 14


def test_edge_input():
    assert cargo_total([]) == 0
