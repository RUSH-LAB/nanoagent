"""Use case 004 of cash-flow-bridge-auditor: the draft its prompt gives, audited against delta_arts_statement_of_cash_flows.csv."""

from bridge import check_lines, expected
from contract import BridgeField

# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: '50',
    BridgeField.OPERATING: '0',
    BridgeField.INVESTING: '0',
    BridgeField.FINANCING: '0',
    BridgeField.FX_EFFECT: '1.25',
    BridgeField.CLOSING_CASH: '50',
}
EXPECTED = expected("004", 'delta_arts_statement_of_cash_flows.csv', 'Delta Arts', DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
