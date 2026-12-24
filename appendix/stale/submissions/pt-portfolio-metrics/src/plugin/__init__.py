"""portfolio-metrics: the tools and the table that maps each contract.Tool to its implementation."""

from contract import Tool
from plugin.tools import get_nav, pin_metrics

# Each tool's implementation: (its input, the workspace) -> its output, as contract.TOOLS types them.
IMPLEMENTATIONS = {
    Tool.GET_NAV: get_nav,
    Tool.PIN_METRICS: pin_metrics,
}

__all__ = ["IMPLEMENTATIONS", "get_nav", "pin_metrics"]
