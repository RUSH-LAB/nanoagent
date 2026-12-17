import csv

from warehouse_export import export_line


def test_export_can_be_read_as_csv():
    assert list(csv.reader(export_line([("a", 2), ("z", 0)]).splitlines())) == [["a", "2"], ["z", "0"]]
