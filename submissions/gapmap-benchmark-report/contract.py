"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_BENCHMARK = "pin_benchmark"
    GET_RUNS = "get_runs"


class Task(Enum):
    BENCHMARK_REPORT = "benchmark-report"


class Dataset(Enum):
    SMALL = "small"
    STANDARD = "standard"
    EDGE_CASES = "edge-cases"


DATASET = "Which bundled benchmark log: small (simple cases), standard (realistic numbers) or edge-cases (every boundary case)"
MIN_RUNS = "The fewest ok runs a method needs at a corpus size for its medians to be reported, an int from 1 to 10"
MEDIAN = "The lower median of the group's ok runs (each metric sorted on its own), or null when the group has fewer than min_runs ok runs"


@dataclass
class DatasetInput(Output):
    dataset: Annotated[Dataset, DATASET]


@dataclass
class BenchmarkInput(Output):
    dataset: Annotated[Dataset, DATASET]
    min_runs: Annotated[int, MIN_RUNS]


@dataclass
class Run(Output):
    run_id: Annotated[str, "The run's id, unique within the log"]
    method: Annotated[str, "naive (all-pairs baseline) or lsh (the LSH-optimized pipeline)"]
    corpus_size: Annotated[int, "The number of papers the run processed, a positive int"]
    status: Annotated[str, "ok, or failed (a failed run's measurements never count)"]
    wall_ms: Annotated[int, "Processing time in milliseconds, a positive int"]
    peak_mb: Annotated[int, "Peak memory in megabytes, a positive int"]
    tokens: Annotated[int, "Token count, a positive int"]


@dataclass
class RunsOutput(Output):
    runs: Annotated[list[Run], "Every run of the log, exactly as stored, sorted by run_id; corpus sizes are interleaved"]


@dataclass
class MethodSummary(Output):
    runs: Annotated[int, "The number of ok runs of this method at this corpus size, possibly 0"]
    wall_ms: Annotated[int | None, MEDIAN]
    peak_mb: Annotated[int | None, MEDIAN]
    tokens: Annotated[int | None, MEDIAN]


@dataclass
class SizeRow(Output):
    corpus_size: Annotated[int, "A corpus size that appears in the log"]
    naive: Annotated[MethodSummary, "The naive baseline's summary at this size"]
    lsh: Annotated[MethodSummary, "The LSH pipeline's summary at this size"]
    speedup_pct: Annotated[int | None, "(200 * naive wall_ms + lsh wall_ms) // (2 * lsh wall_ms), or null unless both methods have medians"]
    lsh_wins: Annotated[bool, "True only if both methods have medians and lsh's is strictly lower on all three metrics"]


@dataclass
class BenchmarkOutput(Output):
    dataset: Annotated[Dataset, "The task's dataset, copied unchanged"]
    min_runs: Annotated[int, "The task's min_runs, copied unchanged"]
    rows: Annotated[list[SizeRow], "One row per corpus size in the log, sorted by corpus_size ascending"]


@dataclass
class PinOutput(Output):
    dataset: Dataset
    min_runs: int
    runs: Annotated[list[Run], "The log's runs, sorted by run_id"]
    expected: Annotated[BenchmarkOutput, "The output the rules give on these runs for min_runs"]


TOOLS = {
    Tool.PIN_BENCHMARK: (BenchmarkInput, PinOutput),
    Tool.GET_RUNS: (DatasetInput, RunsOutput),
}
TASKS = {
    Task.BENCHMARK_REPORT: (BenchmarkInput, BenchmarkOutput),
}
