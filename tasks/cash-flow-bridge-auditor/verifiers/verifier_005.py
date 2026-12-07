"""Use case 005 of cash-flow-bridge-auditor: the draft its prompt gives, audited against aurora_media_cash_flow_2024.csv."""

from bridge import check_lines, expected
from contract import BridgeField

# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: '100',
    BridgeField.OPERATING: '50',
    BridgeField.INVESTING: '-20',
    BridgeField.FINANCING: '10',
    BridgeField.FX_EFFECT: '-5',
    BridgeField.CLOSING_CASH: '140',
}
EXPECTED = expected("005", 'aurora_media_cash_flow_2024.csv', 'Aurora Media', DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
