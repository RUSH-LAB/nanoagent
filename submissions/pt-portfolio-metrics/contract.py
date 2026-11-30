"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_NAV = "get_nav"
    PIN_METRICS = "pin_metrics"


class Task(Enum):
    COMPUTE_METRICS = "compute-metrics"


class Case(Enum):
    MAIN = "main"
    FLAT = "flat"
    TWO_ROWS = "two-rows"
    BAD_NAV = "bad-nav"


class Status(Enum):
    OK = "ok"
    INVALID_INPUT = "invalid-input"


CASE = (
    "Which fixed NAV series: main (60 trading days), flat (4 equal NAVs), two-rows (a single return) or bad-nav "
    "(a series holding a NAV of 0)"
)


@dataclass
class MetricsInput(Output):
    case: Annotated[Case, CASE]


@dataclass
class NavRow(Output):
    date: Annotated[str, "A trading day, YYYY-MM-DD"]
    nav: Annotated[float, "The portfolio's net asset value at that day's close"]


@dataclass
class NavSummary(Output):
    n_returns: Annotated[int, "How many daily returns the series holds: rows minus 1"]
    cumulative_return: Annotated[float | None, "last NAV / first NAV - 1, exact to 12 decimals; null when the series is invalid"]
    mean_daily_return: Annotated[float | None, "Mean of the simple daily returns, exact to 12 decimals; null when invalid"]
    daily_std: Annotated[
        float | None,
        "Sample standard deviation (n-1 denominator) of the daily returns, exact to 12 decimals; null when there are "
        "fewer than 2 returns or the series is invalid",
    ]
    max_drawdown: Annotated[
        float | None,
        "The lowest value of NAV / running peak NAV - 1, exact to 12 decimals: 0 or below; null when invalid",
    ]


@dataclass
class NavOutput(Output):
    case: Annotated[Case, "The case that was read"]
    risk_free_annual: Annotated[float, "The annual risk-free rate, e.g. 0.02"]
    periods_per_year: Annotated[int, "Trading periods per year, e.g. 252"]
    series: Annotated[list[NavRow], "The NAV series in file order"]
    summary: Annotated[NavSummary, "Exact numbers computed from the series by rules; use them as given"]


@dataclass
class MetricsOutput(Output):
    case: Annotated[Case, "The case this report is for, copied from the task"]
    status: Annotated[Status, "ok, or invalid-input when the series breaks the input rules"]
    cumulative_return: Annotated[float | None, "last NAV / first NAV - 1, 6 decimals; null when status is invalid-input"]
    annualized_volatility: Annotated[
        float | None, "daily_std x sqrt(periods_per_year), 6 decimals; null when there is no daily_std or status is invalid-input"
    ]
    sharpe_ratio: Annotated[
        float | None,
        "(mean_daily_return x periods_per_year - risk_free_annual) / annualized_volatility, 6 decimals; null when the "
        "volatility is null or 0, or status is invalid-input",
    ]
    max_drawdown: Annotated[float | None, "From the summary, 6 decimals; null when status is invalid-input"]


@dataclass
class PinOutput(Output):
    case: Annotated[Case, "The case pinned"]
    expected: Annotated[MetricsOutput, "The answer key for the case"]


TOOLS = {
    Tool.GET_NAV: (MetricsInput, NavOutput),
    Tool.PIN_METRICS: (MetricsInput, PinOutput),
}
TASKS = {
    Task.COMPUTE_METRICS: (MetricsInput, MetricsOutput),
}
