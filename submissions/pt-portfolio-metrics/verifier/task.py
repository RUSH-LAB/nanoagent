"""The compute-metrics verdict: the submitted metrics against the pinned answer key, field by field."""

from contract import Status

from .checks import close, finish, is_number

TOLERANCE = 1e-4  # absolute, on every metric (the task asks for 6 decimals)
FIELDS = ("cumulative_return", "annualized_volatility", "sharpe_ratio", "max_drawdown")


def verify_task(arguments, output, reference, workspace):
    expected = reference.expected
    checks = []
    checks.append(("case", output.case == arguments.case, f"report is for {output.case.value}, task is {arguments.case.value}"))
    checks.append(("status", output.status == expected.status,
                   f"status is {output.status.value}, expected {expected.status.value}"))
    pairs = {
        "cumulative_return": (output.cumulative_return, expected.cumulative_return),
        "annualized_volatility": (output.annualized_volatility, expected.annualized_volatility),
        "sharpe_ratio": (output.sharpe_ratio, expected.sharpe_ratio),
        "max_drawdown": (output.max_drawdown, expected.max_drawdown),
    }
    for field in FIELDS:
        got, want = pairs[field]
        if want is None:
            checks.append((field, got is None, f"expected null, got {got!r}: undefined values are reported as null"))
        elif not is_number(got):
            checks.append((field, False, f"expected a number near {want:.6f}, got {got!r}"))
        else:
            checks.append((field, close(got, want, TOLERANCE), f"expected {want:.6f}, got {got:.6f}"))
    drawdown = output.max_drawdown
    if output.status == Status.OK and is_number(drawdown):
        checks.append(("drawdown-range", -1.0 <= drawdown <= 0.0, f"max_drawdown {drawdown} must be between -1 and 0"))
    return finish(checks, f"the {expected.status.value} case {arguments.case.value} is reported correctly")
