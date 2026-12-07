"""Use case 003 of cash-flow-bridge-auditor: the draft its prompt gives, audited against cedar_cfs_fy2024.csv."""

from bridge import check_lines, expected
from contract import BridgeField

# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: '200.0',
    BridgeField.OPERATING: '30',
    BridgeField.INVESTING: '-40',
    BridgeField.FINANCING: '-10',
    BridgeField.FX_EFFECT: '5.0',
    BridgeField.CLOSING_CASH: '185',
}
EXPECTED = expected("003", 'cedar_cfs_fy2024.csv', 'Cedar Shipping', DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
