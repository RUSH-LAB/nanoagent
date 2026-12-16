"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Ratio(Enum):
    CURRENT_RATIO = "current_ratio"
    RETURN_ON_ASSETS = "return_on_assets_percent"


class RatioStatus(Enum):
    CALCULATED = "calculated"
    MISSING_COMPONENTS = "missing_components"
    UNDEFINED_DENOMINATOR = "undefined_denominator"


@dataclass
class CalculateRatioInput:
    company: Annotated[str, "Exact fictional company"]
    fiscal_year: Annotated[str, "Target fiscal year"]
    ratio: Annotated[Ratio, "Only current_ratio or return_on_assets_percent"]


@dataclass
class RatioComponent:
    metric: Annotated[str, "Required metric"]
    fiscal_year: Annotated[str, "Exact component period"]
    source_id: Annotated[str, "Supporting source ID"]
    normalized_value: Annotated[str, "Value normalized to currency units"]
    currency: Annotated[str, "Component currency"]
