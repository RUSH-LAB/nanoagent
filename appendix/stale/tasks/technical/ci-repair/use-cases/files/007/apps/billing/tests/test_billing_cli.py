from billing_cli import invoice_total


def test_typical_input():
    assert invoice_total([(2, 5), (1, 3)]) == 13


def test_edge_input():
    assert invoice_total([]) == 0
