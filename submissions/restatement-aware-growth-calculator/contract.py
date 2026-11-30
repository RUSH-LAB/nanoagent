"""Typed tool and task declarations."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_REVENUE_FILINGS = "list_revenue_filings"
    READ_REVENUE_FILING = "read_revenue_filing"


class Task(Enum):
    CALCULATE_GROWTH = "calculate-growth"


class GrowthStatus(Enum):
    CALCULATED = "calculated"
    MISSING_EVIDENCE = "missing_evidence"
    UNDEFINED_BASE = "undefined_base"


@dataclass
class ListRevenueFilingsInput(Output):
    company: Annotated[str, "Exact fictional company name; empty lists all sources"]


@dataclass
class RevenueMetadata(Output):
    source_id: Annotated[str, "Unique source identifier"]
    company: Annotated[str, "Exact fictional company name"]
    fiscal_year: Annotated[str, "Fiscal year covered by the annual revenue fact"]
    published_date: Annotated[str, "ISO publication date"]
    filing_kind: Annotated[str, "Original or amended annual filing"]
    currency: Annotated[str, "Reported currency"]
    unit_scale: Annotated[str, "Reported scale: units, thousand, or million"]


@dataclass
class ListRevenueFilingsOutput(Output):
    filings: Annotated[list[RevenueMetadata], "Matching metadata without revenue values"]


@dataclass
class ReadRevenueFilingInput(Output):
    source_id: Annotated[str, "A source ID returned by list_revenue_filings"]


@dataclass
class ReadRevenueFilingOutput(Output):
    source_id: Annotated[str, "Requested source ID"]
    excerpt: Annotated[str, "Complete fictional filing excerpt"]


@dataclass
class CalculateGrowthInput(Output):
    company: Annotated[str, "Exact fictional company name"]
    earlier_year: Annotated[str, "Earlier fiscal year as FY plus four ASCII digits"]
    later_year: Annotated[str, "Later fiscal year as FY plus four ASCII digits; must exceed earlier_year"]
    as_of_date: Annotated[str, "Real YYYY-MM-DD date; only filings published on or before it apply"]


@dataclass
class CalculateGrowthOutput(Output):
    status: Annotated[GrowthStatus, "calculated, missing_evidence, or undefined_base"]
    earlier_source_id: Annotated[str, "Selected earlier source, or empty when evidence is missing"]
    later_source_id: Annotated[str, "Selected later source, or empty when evidence is missing"]
    earlier_value: Annotated[str, "Earlier revenue normalized to currency units"]
    later_value: Annotated[str, "Later revenue normalized to currency units"]
    currency: Annotated[str, "Shared currency, or empty when evidence is missing"]
    growth_percent: Annotated[str, "Two-decimal percentage, or empty unless calculated"]


TOOLS = {
    Tool.LIST_REVENUE_FILINGS: (ListRevenueFilingsInput, ListRevenueFilingsOutput),
    Tool.READ_REVENUE_FILING: (ReadRevenueFilingInput, ReadRevenueFilingOutput),
}
TASKS = {Task.CALCULATE_GROWTH: (CalculateGrowthInput, CalculateGrowthOutput)}
