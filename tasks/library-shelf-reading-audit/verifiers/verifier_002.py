from shelf_audit import CASE_FILES, check_report, expected_report

CASE = CASE_FILES / "002"
EXPECTED = expected_report(CASE)


def check(run):
    return check_report(run, CASE, EXPECTED)
