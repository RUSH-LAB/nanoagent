from schema_validator import missing_fields


def test_typical_input():
    assert missing_fields({"sku": "a"}, {"sku", "units"}) == ["units"]


def test_edge_input():
    assert missing_fields({}, set()) == []
