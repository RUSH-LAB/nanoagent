"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PRICE_CHANGES = "price_changes"
    SCREEN_DROPS = "screen_drops"


class Task(Enum):
    FIND_DROPS = "find-drops"


AS_OF = "The last trading day of the window, YYYY-MM-DD, a day whose market has closed (before today in New York)"
DAYS = "How many trading days the window spans, 1 to 20: 5 is a week"
MIN_DROP = "How far a stock must have fallen, in percent, to count as a drop, e.g. 5 for 5% or more"


@dataclass
class PriceChange(Output):
    symbol: Annotated[str, "The stock's Nasdaq symbol"]
    name: Annotated[str, "The company's name, as Nasdaq lists it"]
    start_date: Annotated[str, "The trading day the window starts on, YYYY-MM-DD: `days` trading days before as_of"]
    start_close: Annotated[float, "The closing price on start_date, in dollars"]
    end_close: Annotated[float, "The closing price on as_of, in dollars"]
    change_percent: Annotated[float, "The change from start_close to end_close in percent, to 2 decimals"]


@dataclass
class ChangesInput(Output):
    as_of: Annotated[str, AS_OF]
    days: Annotated[int, DAYS]


@dataclass
class ChangesOutput(Output):
    as_of: Annotated[str, "The window's last trading day, as given"]
    days: Annotated[int, "The window's trading days, as given"]
    changes: Annotated[list[PriceChange], "Every current Nasdaq-100 stock's change over the window, by symbol"]


@dataclass
class DropsInput(Output):
    as_of: Annotated[str, AS_OF]
    days: Annotated[int, DAYS]
    min_drop_percent: Annotated[float, MIN_DROP]


@dataclass
class DropsOutput(Output):
    as_of: Annotated[str, "The window's last trading day, as given"]
    days: Annotated[int, "The window's trading days, as given"]
    min_drop_percent: Annotated[float, "The drop that counts, as given"]
    drops: Annotated[
        list[PriceChange],
        "Every current Nasdaq-100 stock whose change_percent is -min_drop_percent or lower, largest drop first,"
        " ties by symbol",
    ]


TOOLS = {
    Tool.PRICE_CHANGES: (ChangesInput, ChangesOutput),
    Tool.SCREEN_DROPS: (DropsInput, DropsOutput),
}
TASKS = {Task.FIND_DROPS: (DropsInput, DropsOutput)}
