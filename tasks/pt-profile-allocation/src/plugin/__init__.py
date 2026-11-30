"""profile-allocation: the tools and the table that maps each contract.Tool to its implementation."""

from contract import Tool
from plugin.tools import get_universe, pin_optimum

# Each tool's implementation: (its input, the workspace) -> its output, as contract.TOOLS types them.
IMPLEMENTATIONS = {
    Tool.GET_UNIVERSE: get_universe,
    Tool.PIN_OPTIMUM: pin_optimum,
}

__all__ = ["IMPLEMENTATIONS", "get_universe", "pin_optimum"]
