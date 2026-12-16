"""Use case 005 of identifier-validator: a bookshop's new-supplier sheet of IBANs and ISBNs, checked into results.csv."""

from identifiers import check_files, results

EXPECTED = results("005", "new_suppliers.csv")


def check(run):
    return check_files(run, EXPECTED)
