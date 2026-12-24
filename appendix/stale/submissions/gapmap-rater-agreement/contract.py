"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_AGREEMENT = "pin_agreement"
    GET_RATINGS = "get_ratings"


class Task(Enum):
    RATER_AGREEMENT = "rater-agreement"


class Dataset(Enum):
    SMALL = "small"
    STANDARD = "standard"
    EDGE_CASES = "edge-cases"


DATASET = "Which bundled ratings table (synthetic fixtures): small (simple cases), standard (realistic gap pairs) or edge-cases (every boundary case)"
RATERS = "The raters to include: at least 2, distinct, sorted ascending, each a rater of the table"


@dataclass
class DatasetInput(Output):
    dataset: Annotated[Dataset, DATASET]


@dataclass
class AgreementInput(Output):
    dataset: Annotated[Dataset, DATASET]
    raters: Annotated[list[str], RATERS]


@dataclass
class Gap(Output):
    gap_id: Annotated[str, "The gap's id, unique within the table"]
    pair: Annotated[list[str], "The two concepts the proposed gap joins: context only, nothing is computed from it"]
    ratings: Annotated[dict[str, str], "Each rater's label for the gap, by rater id; a rater who did not rate it is absent"]


@dataclass
class RatingsOutput(Output):
    labels: Annotated[list[str], "The table's labels, in their fixed order (the order of label_totals)"]
    raters: Annotated[list[str], "The table's raters, sorted ascending"]
    gaps: Annotated[list[Gap], "Every gap of the table, exactly as stored, sorted by gap_id"]


@dataclass
class LabelTotal(Output):
    label: Annotated[str, "A label of the table"]
    votes: Annotated[int, "The selected raters' votes for the label over the complete gaps only, possibly 0"]


@dataclass
class Kappa(Output):
    numerator: Annotated[int, "The numerator, carrying the sign"]
    denominator: Annotated[int, "The denominator, positive; the fraction is in lowest terms"]


@dataclass
class GapResult(Output):
    gap_id: Annotated[str, "A gap of the table"]
    majority: Annotated[str | None, "The label with strictly more selected votes than any other, or null on a tie or with no selected vote"]
    unanimous: Annotated[bool, "True only if every selected rater rated the gap and all gave the same label"]


@dataclass
class AgreementOutput(Output):
    dataset: Annotated[Dataset, "The task's dataset, copied unchanged"]
    raters: Annotated[list[str], "The task's raters, copied unchanged"]
    complete_gaps: Annotated[int, "N: the number of gaps every selected rater rated"]
    label_totals: Annotated[list[LabelTotal], "One entry per table label, in the table's labels order"]
    kappa: Annotated[Kappa | None, "Fleiss' kappa over the complete gaps as an exact reduced fraction, or null when M squared equals T"]
    gaps: Annotated[list[GapResult], "Every gap of the table, sorted by gap_id"]


@dataclass
class PinOutput(Output):
    dataset: Dataset
    raters: Annotated[list[str], "The task's selected raters"]
    labels: Annotated[list[str], "The table's labels, in order"]
    table_raters: Annotated[list[str], "The table's raters, sorted ascending"]
    gaps: Annotated[list[Gap], "The table's gaps, sorted by gap_id"]
    expected: Annotated[AgreementOutput, "The output the rules give on this table for the selected raters"]


TOOLS = {
    Tool.PIN_AGREEMENT: (AgreementInput, PinOutput),
    Tool.GET_RATINGS: (DatasetInput, RatingsOutput),
}
TASKS = {
    Task.RATER_AGREEMENT: (AgreementInput, AgreementOutput),
}
