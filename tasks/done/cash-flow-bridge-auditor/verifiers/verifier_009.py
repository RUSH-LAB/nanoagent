from bridge import check_lines, expected
from contract import BridgeField

# The statement line each bridge figure is read from (None: the statement has no such line, so it is 0).
LINES = {
    BridgeField.OPENING_CASH: 'Cash and cash equivalents at beginning of period',
    BridgeField.OPERATING: 'Net cash flow from operating activities',
    BridgeField.INVESTING: 'Net cash flow from (used in) investing activities',
    BridgeField.FINANCING: 'Net cash flow used in financing activities',
    BridgeField.FX_EFFECT: 'Effect of exchange rate changes on cash and cash equivalents',
    BridgeField.CLOSING_CASH: 'Cash and cash equivalents at end of period',
}
# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: "102.876",
    BridgeField.OPERATING: "56.662",
    BridgeField.INVESTING: "44.450",
    BridgeField.FINANCING: "150.578",
    BridgeField.FX_EFFECT: "0.996",
    BridgeField.CLOSING_CASH: "52.414",
}
EXPECTED = expected("009", "Opera_CF_FY2024.csv", "Opera Limited", "2022", LINES, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
