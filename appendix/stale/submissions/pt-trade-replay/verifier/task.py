"""The replay-trades verdict: every reported field against the pinned answer key."""

from .checks import close, finish

MONEY = 0.005  # cash, realized_pnl, total_fees: the task asks for 2 decimals
RATIO = 5e-4  # turnover, hhi, cash_exposure: the task asks for 4 decimals


def verify_task(arguments, output, reference, workspace):
    expected = reference.expected
    checks = [
        ("case", output.case == arguments.case, f"report is for {output.case.value}, task is {arguments.case.value}"),
        ("status", output.status == expected.status, f"status is {output.status.value}, expected {expected.status.value}"),
        ("positions", output.positions == expected.positions, f"expected {expected.positions}, got {output.positions}"),
        ("rejected-trade-ids", sorted(output.rejected_trade_ids) == sorted(expected.rejected_trade_ids)
         and len(set(output.rejected_trade_ids)) == len(output.rejected_trade_ids),
         f"expected {sorted(expected.rejected_trade_ids)}, got {sorted(output.rejected_trade_ids)}"),
    ]
    numbers = (
        ("cash", output.cash, expected.cash, MONEY),
        ("realized-pnl", output.realized_pnl, expected.realized_pnl, MONEY),
        ("total-fees", output.total_fees, expected.total_fees, MONEY),
        ("turnover", output.turnover, expected.turnover, RATIO),
        ("hhi", output.hhi, expected.hhi, RATIO),
        ("cash-exposure", output.cash_exposure, expected.cash_exposure, RATIO),
    )
    for name, got, want, tolerance in numbers:
        shown = "null" if want is None else f"{want:.4f}"
        checks.append((name, close(got, want, tolerance), f"expected {shown}, got {got!r}"))
    return finish(checks, f"the replay of case {arguments.case.value} is reported correctly")
