"""Use case 004 of cash-flow-bridge-auditor: the FY2023 draft its prompt gives, audited against DHT statement of cash flow FY23.csv."""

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
    BridgeField.OPENING_CASH: '125.948',
    BridgeField.OPERATING: '251.411',
    BridgeField.INVESTING: '-124.977',
    BridgeField.FINANCING: '-177.763',
    BridgeField.FX_EFFECT: '0',
    BridgeField.CLOSING_CASH: '74.738',
}
EXPECTED = expected("004", 'DHT statement of cash flow FY23.csv', 'DHT Holdings, Inc.', '2023', LINES, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
