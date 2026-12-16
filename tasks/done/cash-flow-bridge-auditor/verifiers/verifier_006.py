from bridge import check_lines, expected
from contract import BridgeField

# The statement line each bridge figure is read from (None: the statement has no such line, so it is 0).
LINES = {
    BridgeField.OPENING_CASH: 'Cash and cash equivalents at beginning of period',
    BridgeField.OPERATING: 'Net cash provided by operating activities',
    BridgeField.INVESTING: 'Net cash (used in)/provided by investing activities',
    BridgeField.FINANCING: 'Net cash (used in)/provided by financing activities',
    BridgeField.FX_EFFECT: 'Net foreign exchange difference',
    BridgeField.CLOSING_CASH: 'Cash and cash equivalents at end of period',
}
# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: "68.641",
    BridgeField.OPERATING: "60.562",
    BridgeField.INVESTING: "-86.512",
    BridgeField.FINANCING: "17.967",
    BridgeField.FX_EFFECT: "0.00",
    BridgeField.CLOSING_CASH: "60.658",
}
EXPECTED = expected("006", "DHT statement of cash flow FY23.csv", "DHT Holdings, Inc.", "2021", LINES, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
