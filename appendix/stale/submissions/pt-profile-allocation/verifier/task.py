"""The allocate-portfolio verdict: every hard constraint, then the objective against the exact optimum.

Any allocation that obeys the limits and reaches the optimum passes: several allocations can tie.
"""

from contract import Status

from .checks import finish, is_number

TOLERANCE = 1e-6


def verify_task(arguments, output, reference, workspace):
    checks = [
        ("case", output.case == arguments.case, f"report is for {output.case.value}, task is {arguments.case.value}"),
        ("status", output.status == reference.status, f"status is {output.status.value}, expected {reference.status.value}"),
    ]
    if reference.status == Status.INVALID_INPUT:
        checks.append(("nothing-allocated", not output.weights and output.cash is None, "an invalid case must have no weights and cash null"))
        return finish(checks, f"the invalid case {arguments.case.value} is refused")
    if output.status != Status.OK or output.cash is None:
        checks.append(("allocation-present", False, "a valid case needs status ok, weights and a cash number"))
        return finish(checks, "")

    sector = {row.ticker: row.sector for row in reference.universe}
    score = {row.ticker: row.score for row in reference.universe}
    weights, cash = output.weights, output.cash
    unknown = sorted(t for t in weights if t not in sector)
    checks.append(("tickers-in-universe", not unknown, f"not in the universe: {unknown}"))
    checks.append(("weights-are-numbers", all(is_number(w) for w in weights.values()) and is_number(cash), "a weight or the cash is not a finite number"))
    if unknown or not all(is_number(w) for w in weights.values()) or not is_number(cash):
        return finish(checks, "")
    over = sorted(t for t, w in weights.items() if w > reference.max_position + TOLERANCE)
    totals = {}
    for ticker, weight in weights.items():
        totals[sector[ticker]] = totals.get(sector[ticker], 0.0) + weight
    crowded = sorted(s for s, total in totals.items() if total > reference.max_sector + TOLERANCE)
    invested = sum(weights.values())
    objective = sum(weight * score[ticker] for ticker, weight in weights.items())
    checks += [
        ("no-short-positions", all(w >= -TOLERANCE for w in weights.values()), "a weight is below 0"),
        ("max-position", not over, f"above the cap {reference.max_position}: {over}"),
        ("max-sector", not crowded, f"above the sector cap {reference.max_sector}: {crowded}"),
        ("min-cash", cash >= reference.min_cash - TOLERANCE, f"cash {cash} is below the floor {reference.min_cash}"),
        ("weights-plus-cash-is-one", abs(invested + cash - 1.0) <= TOLERANCE, f"weights and cash add up to {invested + cash:.6f}, not 1"),
        ("objective-is-optimal", objective >= reference.best_objective - TOLERANCE,
         f"the objective is {objective:.6f}, the best possible is {reference.best_objective:.6f}"),
    ]
    return finish(checks, f"a feasible allocation reaching the optimum {reference.best_objective:.3f} in case {arguments.case.value}")
