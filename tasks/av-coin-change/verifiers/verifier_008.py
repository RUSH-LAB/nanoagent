"""Use case 008 of av-coin-change: fence panels of 90, 120, 180 and 240 cm for a 13.5 m run, so 1350 cm."""

from coins import answer, check_answer

SIZES = [90, 120, 180, 240]
AMOUNT = 1350  # 13.5 metres in centimetres, the panels' unit
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
