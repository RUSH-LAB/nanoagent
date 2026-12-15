from bridge import check_lines, expected
from contract import BridgeField

# The statement line each bridge figure is read from (None: the statement has no such line, so it is 0).
LINES = {
    BridgeField.OPENING_CASH: 'Cash and cash equivalents at the beginning of the period (Note 6)',
    BridgeField.OPERATING: 'Net cash flows generated from operating activities',
    BridgeField.INVESTING: 'Net cash generated from investing activities',
    BridgeField.FINANCING: 'Net cash flows used in financing activities',
    BridgeField.FX_EFFECT: 'Effect of exchange rate changes on the balance of cash held in foreign currencies',
    BridgeField.CLOSING_CASH: 'Cash and cash equivalents at the end of the period (Note 6)',
}
# The draft bridge as the prompt writes it, in USD million.
DRAFT = {
    BridgeField.OPENING_CASH: "104.243",
    BridgeField.OPERATING: "186.029",
    BridgeField.INVESTING: "0.098",
    BridgeField.FINANCING: "-243.142",
    BridgeField.FX_EFFECT: "-0.171",
    BridgeField.CLOSING_CASH: "46.561",
}
EXPECTED = expected("007", "grindrod_cfs_2023.csv", "Grindrod Shipping Holdings Ltd.", "2022", LINES, DRAFT)


def check(run):
    return check_lines(run, EXPECTED)
