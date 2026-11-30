"""trade-replay: the tools and the table that maps each contract.Tool to its implementation."""

from contract import Tool
from plugin.tools import get_trades, pin_replay

# Each tool's implementation: (its input, the workspace) -> its output, as contract.TOOLS types them.
IMPLEMENTATIONS = {
    Tool.GET_TRADES: get_trades,
    Tool.PIN_REPLAY: pin_replay,
}

__all__ = ["IMPLEMENTATIONS", "get_trades", "pin_replay"]
