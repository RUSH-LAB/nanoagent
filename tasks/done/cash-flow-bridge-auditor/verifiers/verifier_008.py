from bridge import check_lines, expected
from contract import BridgeField

# The statement line each bridge figure is read from (None: the statement has no such line, so it is 0).
LINES = {
    BridgeField.OPENING_CASH: 'Cash and cash equivalents at January 1,',
    BridgeField.OPERATING: 'Net cash inflow from operating activities',
    BridgeField.INVESTING: 'Net cash inflow from investing activities',
    BridgeField.FINANCING: 'Net cash outflow from financing activities',
    BridgeField.FX_EFFECT: None,
    BridgeField.CLOSING_CASH: 'Cash and cash equivalents at December 31,',
}
# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: "355.551",
    BridgeField.OPERATING: "865.492",
    BridgeField.INVESTING: "43.611",
    BridgeField.FINANCING: "-930.422",
    BridgeField.FX_EFFECT: "0",
    BridgeField.CLOSING_CASH: "376.870",
}
EXPECTED = expected("008", "STNG cash flow 2024.csv", "Scorpio Tankers Inc.", "2023", LINES, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
