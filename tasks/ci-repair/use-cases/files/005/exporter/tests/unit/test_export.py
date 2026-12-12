from warehouse_export import export_line


def test_single_row():
    assert export_line([("m-1", 3)]) == "m-1,3"
