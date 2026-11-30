"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_TRADES = "get_trades"
    PIN_REPLAY = "pin_replay"


class Task(Enum):
    REPLAY_TRADES = "replay-trades"


class Case(Enum):
    MAIN = "main"
    ALL_REJECTED = "all-rejected"
    SAME_DAY = "same-day"
    BAD_ROWS = "bad-rows"
    DUPLICATE_IDS = "duplicate-ids"


class Status(Enum):
    OK = "ok"
    INVALID_INPUT = "invalid-input"


CASE = "Which fixed trade log: main, all-rejected, same-day, bad-rows or duplicate-ids"


@dataclass
class ReplayInput(Output):
    case: Annotated[Case, CASE]


@dataclass
class Trade(Output):
    id: Annotated[str, "The trade's id, such as t4"]
    date: Annotated[str, "YYYY-MM-DD"]
    ticker: str
    side: Annotated[str, "buy or sell; any other value makes the row malformed"]
    qty: Annotated[int, "Shares; a quantity of 0 or below makes the row malformed"]
    price: Annotated[float, "Price per share"]
    fee: Annotated[float, "Fee in cash, charged on every executed trade"]


@dataclass
class TradesOutput(Output):
    case: Annotated[Case, "The case that was read"]
    initial_cash: Annotated[float, "The cash before the first trade"]
    final_prices: Annotated[dict[str, float], "Each traded ticker's price at the end, to value the final positions"]
    trades: Annotated[list[Trade], "The trade log in FILE order, which is not date order"]


@dataclass
class ReplayOutput(Output):
    case: Annotated[Case, "The case this report is for, copied from the task"]
    status: Annotated[Status, "ok, or invalid-input when the log breaks the input rules"]
    positions: Annotated[dict[str, int], "Ticker to shares held at the end; leave out tickers with 0 shares; {} when invalid-input"]
    cash: Annotated[float | None, "Cash at the end, 2 decimals; null when invalid-input"]
    realized_pnl: Annotated[float | None, "FIFO realized profit before fees, 2 decimals; null when invalid-input"]
    total_fees: Annotated[float | None, "Fees of the executed trades, 2 decimals; null when invalid-input"]
    turnover: Annotated[float | None, "Executed traded value / initial cash, 4 decimals; null when invalid-input"]
    hhi: Annotated[float | None, "Sum of squared position value weights at final prices, 4 decimals; null with no positions or when invalid"]
    cash_exposure: Annotated[float | None, "cash / (cash + position value), 4 decimals; null when invalid-input"]
    rejected_trade_ids: Annotated[list[str], "The ids of the trades that were not executed; [] for none or when invalid-input"]


@dataclass
class PinOutput(Output):
    case: Annotated[Case, "The case pinned"]
    expected: Annotated[ReplayOutput, "The answer key for the case"]


TOOLS = {
    Tool.GET_TRADES: (ReplayInput, TradesOutput),
    Tool.PIN_REPLAY: (ReplayInput, PinOutput),
}
TASKS = {
    Task.REPLAY_TRADES: (ReplayInput, ReplayOutput),
}
