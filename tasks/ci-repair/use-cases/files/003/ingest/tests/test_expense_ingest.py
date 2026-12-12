from expense_ingest import parse_cents


def test_typical_input():
    assert parse_cents("10.25") == 1025


def test_edge_input():
    assert parse_cents("-0.05") == -5
