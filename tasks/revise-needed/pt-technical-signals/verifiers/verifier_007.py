from signals import answer, bars, check_answer

EXPECTED = answer(bars("007", "HistoricalData_INTC.csv"), "2025-02-17", 5, 20, 21)


def check(run):
    return check_answer(run, EXPECTED)
