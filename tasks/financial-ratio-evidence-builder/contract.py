"""Typed declarations for ratio evidence and results."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_FINANCIAL_FACTS = "list_financial_facts"
    READ_FINANCIAL_FACT = "read_financial_fact"


class Task(Enum):
    CALCULATE_RATIO = "calculate-ratio"


class Ratio(Enum):
    CURRENT_RATIO = "current_ratio"
    RETURN_ON_ASSETS = "return_on_assets_percent"


class RatioStatus(Enum):
    CALCULATED = "calculated"
    MISSING_COMPONENTS = "missing_components"
    UNDEFINED_DENOMINATOR = "undefined_denominator"


@dataclass
class ListFinancialFactsInput(Output):
    company: Annotated[str, "Exact fictional company name; empty lists all"]


@dataclass
class FactMetadata(Output):
    source_id: Annotated[str, "Unique source ID"]
    company: Annotated[str, "Exact fictional company"]
    fiscal_year: Annotated[str, "Fiscal year"]
    metric: Annotated[str, "Financial statement metric"]
    period_basis: Annotated[str, "year-end instant or full fiscal year"]
    currency: Annotated[str, "Reported currency"]
    unit_scale: Annotated[str, "Reported unit scale"]


@dataclass
class ListFinancialFactsOutput(Output):
    facts: Annotated[list[FactMetadata], "Value-free fact metadata"]


@dataclass
class ReadFinancialFactInput(Output):
    source_id: Annotated[str, "Listed source ID"]


@dataclass
class ReadFinancialFactOutput(Output):
    source_id: Annotated[str, "Requested source ID"]
    excerpt: Annotated[str, "Complete fictional excerpt"]


@dataclass
class CalculateRatioInput(Output):
    company: Annotated[str, "Exact fictional company"]
    fiscal_year: Annotated[str, "Target fiscal year"]
    ratio: Annotated[Ratio, "Only current_ratio or return_on_assets_percent"]


@dataclass
class RatioComponent(Output):
    metric: Annotated[str, "Required metric"]
    fiscal_year: Annotated[str, "Exact component period"]
    source_id: Annotated[str, "Supporting source ID"]
    normalized_value: Annotated[str, "Value normalized to currency units"]
    currency: Annotated[str, "Component currency"]


@dataclass
class CalculateRatioOutput(Output):
    status: Annotated[RatioStatus, "calculated, missing_components, or undefined_denominator"]
    components: Annotated[list[RatioComponent], "Exact required components in documented order"]
    ratio_value: Annotated[str, "Two-decimal ratio, or empty unless calculated"]


TOOLS = {
    Tool.LIST_FINANCIAL_FACTS: (ListFinancialFactsInput, ListFinancialFactsOutput),
    Tool.READ_FINANCIAL_FACT: (ReadFinancialFactInput, ReadFinancialFactOutput),
}
TASKS = {Task.CALCULATE_RATIO: (CalculateRatioInput, CalculateRatioOutput)}
