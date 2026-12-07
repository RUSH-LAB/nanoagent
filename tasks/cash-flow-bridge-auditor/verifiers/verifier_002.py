"""Use case 002 of cash-flow-bridge-auditor: the draft its prompt gives, audited against Beacon Labs FY24 cash flow statement.csv."""

from bridge import check_lines, expected
from contract import BridgeField

# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: '0',
    BridgeField.OPERATING: '-10',
    BridgeField.INVESTING: '-25',
    BridgeField.FINANCING: '55',
    BridgeField.FX_EFFECT: '0',
    BridgeField.CLOSING_CASH: '20',
}
EXPECTED = expected("002", 'Beacon Labs FY24 cash flow statement.csv', 'Beacon Labs', DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
