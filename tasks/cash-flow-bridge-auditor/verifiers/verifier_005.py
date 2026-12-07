"""Use case 005 of cash-flow-bridge-auditor: the FY2023 draft its prompt gives, audited against Opera_CF_FY2024.csv."""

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
    BridgeField.OPENING_CASH: '52.414',
    BridgeField.OPERATING: '82.761',
    BridgeField.INVESTING: '-19.999',
    BridgeField.FINANCING: '-59.843',
    BridgeField.FX_EFFECT: '-1.469',
    BridgeField.CLOSING_CASH: '93.863',
}
EXPECTED = expected("005", 'Opera_CF_FY2024.csv', 'Opera Limited', '2023', LINES, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
