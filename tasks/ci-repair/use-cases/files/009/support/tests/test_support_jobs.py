from support_jobs import count_open


def test_typical_input():
    assert count_open([{"status": "open"}, {"status": "done"}]) == 1


def test_edge_input():
    assert count_open([]) == 0
