"""The metric rules, in code. The tools use them; the model never has to guess a rule."""

import math
import re

DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_valid(case):
    """The input rules: 2+ rows, finite NAV above 0, dates YYYY-MM-DD strictly increasing."""
    series = case["series"]
    if len(series) < 2 or case["periods_per_year"] <= 0:
        return False
    previous = ""
    for row in series:
        nav = row["nav"]
        if not math.isfinite(nav) or nav <= 0:
            return False
        if not DAY.match(row["date"]) or row["date"] <= previous:  # ISO dates sort as text
            return False
        previous = row["date"]
    return True


def summary(case):
    """Exact numbers (12 decimals) from the series, or all null for an invalid series."""
    series = case["series"]
    empty = {"n_returns": max(len(series) - 1, 0), "cumulative_return": None, "mean_daily_return": None,
             "daily_std": None, "max_drawdown": None}
    if not is_valid(case):
        return empty
    navs = [row["nav"] for row in series]
    returns = [navs[i] / navs[i - 1] - 1.0 for i in range(1, len(navs))]
    peak, worst = navs[0], 0.0
    for nav in navs:
        peak = max(peak, nav)
        worst = min(worst, nav / peak - 1.0)
    mean = sum(returns) / len(returns)
    std = None
    if len(returns) >= 2:
        std = math.sqrt(sum((r - mean) ** 2 for r in returns) / (len(returns) - 1))
    return {
        "n_returns": len(returns),
        "cumulative_return": round(navs[-1] / navs[0] - 1.0, 12),
        "mean_daily_return": round(mean, 12),
        "daily_std": None if std is None else round(std, 12),
        "max_drawdown": round(worst, 12),
    }


def expected(case):
    """The answer key: the four metrics (full precision) and the status."""
    if not is_valid(case):
        return {"status": "invalid-input", "cumulative_return": None, "annualized_volatility": None,
                "sharpe_ratio": None, "max_drawdown": None}
    navs = [row["nav"] for row in case["series"]]
    returns = [navs[i] / navs[i - 1] - 1.0 for i in range(1, len(navs))]
    peak, worst = navs[0], 0.0
    for nav in navs:
        peak = max(peak, nav)
        worst = min(worst, nav / peak - 1.0)
    volatility = sharpe = None
    if len(returns) >= 2:
        mean = sum(returns) / len(returns)
        std = math.sqrt(sum((r - mean) ** 2 for r in returns) / (len(returns) - 1))
        if std > 1e-12:
            volatility = std * math.sqrt(case["periods_per_year"])
            sharpe = (mean * case["periods_per_year"] - case["risk_free_annual"]) / volatility
        else:
            volatility = 0.0
    return {"status": "ok", "cumulative_return": navs[-1] / navs[0] - 1.0, "annualized_volatility": volatility,
            "sharpe_ratio": sharpe, "max_drawdown": worst}
