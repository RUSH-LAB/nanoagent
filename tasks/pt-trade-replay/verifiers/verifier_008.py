from replay import check_answer, expected

EXPECTED = expected("008", 501, {"PFE": 24.50})


def check(run):
    return check_answer(run, EXPECTED)
