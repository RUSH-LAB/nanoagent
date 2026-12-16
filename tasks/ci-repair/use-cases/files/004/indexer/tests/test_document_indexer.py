from document_indexer import terms


def test_typical_input():
    assert terms("Red red BLUE") == ["blue", "red"]


def test_edge_input():
    assert terms(" ") == []
