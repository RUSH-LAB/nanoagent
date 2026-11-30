"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    DESCRIBE_CORPUS = "describe_corpus"
    FIND_GAPS = "find_gaps"
    COUNT_COOCCURRENCE = "count_cooccurrence"
    EXACT_EMERGED_GAPS = "exact_emerged_gaps"


class Task(Enum):
    FIND_EMERGED_GAPS = "find-emerged-gaps"


class Dataset(Enum):
    ACL_FULL = "acl-full"
    EDGE_CASES = "edge-cases"


DATASET = "The bundled corpus: its papers with their years, and its concepts, each with an embedding and its papers"
MIN_PAPERS = "The least number of papers of the range that must mention a concept for it to be frequent there"
THRESHOLD = "The least cosine of two similar concepts, as a decimal string, e.g. 0.70"
MAX_JACCARD = "The most Jaccard similarity of a gap's paper sets in the range, as a decimal string, e.g. 0.01"
FIRST_YEAR = "The first year of the range, inclusive"
LAST_YEAR = "The last year of the range, inclusive"
GAP_SET_ID = "The gap set's id, as find_gaps returned it"
CONCEPT_A = "The pair's first concept, the one that sorts first"
CONCEPT_B = "The pair's second concept, the one that sorts second"
INTERSECTION = "How many papers of the range mention both concepts, |A ∩ B|, counted exactly"
UNION = "How many papers of the range mention either concept, |A ∪ B|, counted exactly"


@dataclass
class Pair(Output):
    a: Annotated[str, CONCEPT_A]
    b: Annotated[str, CONCEPT_B]


@dataclass
class MeasuredPair(Output):
    a: Annotated[str, CONCEPT_A]
    b: Annotated[str, CONCEPT_B]
    intersection: Annotated[int, INTERSECTION]
    union: Annotated[int, UNION]


@dataclass
class PairCount(Output):
    a: Annotated[str, CONCEPT_A]
    b: Annotated[str, CONCEPT_B]
    count: Annotated[int, "How many papers of the range mention both concepts"]


@dataclass
class YearPapers(Output):
    year: Annotated[int, "A publication year"]
    papers: Annotated[int, "How many papers of the corpus were published that year"]


@dataclass
class DescribeInput(Output):
    dataset: Annotated[Dataset, DATASET]


@dataclass
class DescribeOutput(Output):
    dataset: Annotated[Dataset, DATASET]
    first_year: Annotated[int, "The year of the corpus's earliest papers"]
    last_year: Annotated[int, "The year of the corpus's latest papers"]
    papers: Annotated[int, "How many papers the corpus holds"]
    papers_per_year: Annotated[list[YearPapers], "How many papers each year from first_year to last_year holds"]
    concepts: Annotated[int, "How many concepts the corpus holds"]


@dataclass
class FindGapsInput(Output):
    dataset: Annotated[Dataset, DATASET]
    first_year: Annotated[int, FIRST_YEAR]
    last_year: Annotated[int, LAST_YEAR]
    min_papers: Annotated[int, MIN_PAPERS]
    threshold: Annotated[str, THRESHOLD]
    max_jaccard: Annotated[str, MAX_JACCARD]


@dataclass
class FindGapsOutput(Output):
    gap_set_id: Annotated[str, "The id of this gap set, saved in the workspace: pass it to count_cooccurrence"]
    first_year: Annotated[int, FIRST_YEAR]
    last_year: Annotated[int, LAST_YEAR]
    related_pairs: Annotated[int, "How many pairs of concepts frequent in the range are similar and not nested"]
    gap_count: Annotated[int, "How many related pairs are gaps in the range"]
    gaps: Annotated[list[MeasuredPair], "Every gap in the range with its exact sizes there, sorted by a then b"]


@dataclass
class CountInput(Output):
    dataset: Annotated[Dataset, DATASET]
    gap_set_id: Annotated[str, GAP_SET_ID]
    first_year: Annotated[
        int, "The first year of the range, inclusive; the last year + 1, with last_year the last year, is the empty range"
    ]
    last_year: Annotated[int, LAST_YEAR]


@dataclass
class CountOutput(Output):
    gap_set_id: Annotated[str, GAP_SET_ID]
    first_year: Annotated[int, FIRST_YEAR]
    last_year: Annotated[int, LAST_YEAR]
    counts: Annotated[list[PairCount], "Every pair of the gap set with its co-occurrence count in the range, in its order"]


@dataclass
class EmergedInput(Output):
    dataset: Annotated[Dataset, DATASET]
    cutoff_year: Annotated[int, "The last year of the before stage; the after stage starts the year after"]
    min_papers: Annotated[int, "The least number of papers by the cutoff that must mention a concept for it to be frequent"]
    threshold: Annotated[str, THRESHOLD]
    max_jaccard: Annotated[str, "The most Jaccard similarity of a gap's paper sets by the cutoff, as a decimal string"]
    min_growth: Annotated[int, "The least number of papers after the cutoff that mention both concepts of an emerged gap"]


@dataclass
class ExactOutput(Output):
    dataset: Annotated[Dataset, DATASET]
    cutoff_year: Annotated[int, "The task input's cutoff_year"]
    first_year: Annotated[int, "The year of the corpus's earliest papers, where the before stage starts"]
    last_year: Annotated[int, "The year of the corpus's latest papers, where the after stage ends"]
    min_papers: Annotated[int, "The task input's min_papers"]
    threshold: Annotated[str, "The task input's threshold"]
    max_jaccard: Annotated[str, "The task input's max_jaccard"]
    min_growth: Annotated[int, "The task input's min_growth"]
    concepts: Annotated[list[str], "Every concept of the dataset, in its order"]
    gaps: Annotated[list[MeasuredPair], "Every gap from first_year to cutoff_year, with its sizes there, sorted"]
    later: Annotated[
        list[PairCount], "Each gap's co-occurrence count from cutoff_year + 1 to last_year, in the order of gaps"
    ]
    emerged: Annotated[list[Pair], "Every gap whose later count is at least min_growth, sorted by a then b"]


@dataclass
class EmergedOutput(Output):
    gaps_at_cutoff: Annotated[int, "How many gaps there were from the corpus's first year to cutoff_year"]
    emerged: Annotated[list[Pair], "Every gap at the cutoff studied together at least min_growth times after it"]


TOOLS = {
    Tool.DESCRIBE_CORPUS: (DescribeInput, DescribeOutput),
    Tool.FIND_GAPS: (FindGapsInput, FindGapsOutput),
    Tool.COUNT_COOCCURRENCE: (CountInput, CountOutput),
    Tool.EXACT_EMERGED_GAPS: (EmergedInput, ExactOutput),
}
TASKS = {Task.FIND_EMERGED_GAPS: (EmergedInput, EmergedOutput)}
