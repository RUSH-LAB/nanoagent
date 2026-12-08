"""Use case 009 of identifier-validator: a book fair's vendor sheet: UK for GB, a dot, an ISSN barcode, a blank cell and a
mistyped check digit, beside valid ones."""

from identifiers import check_files, results

EXPECTED = results("009", "book_fair_vendors.csv")


def check(run):
    return check_files(run, EXPECTED)
