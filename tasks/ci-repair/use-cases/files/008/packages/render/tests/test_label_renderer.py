from label_renderer import print_label


def test_typical_input():
    assert print_label("wood-2", "B3") == "B3 / wood-2"


def test_edge_input():
    assert print_label("wire-1", "rc") == "RC / wire-1"
