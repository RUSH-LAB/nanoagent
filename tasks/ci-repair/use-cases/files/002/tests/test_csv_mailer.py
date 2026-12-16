from csv_mailer import normalize_address


def test_typical_input():
    assert normalize_address(" OPS@Example.org ") == "ops@example.org"


def test_edge_input():
    assert normalize_address("") == ""
