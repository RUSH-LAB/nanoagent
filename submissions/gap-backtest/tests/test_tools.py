from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
import verifier.rule
from contract import TOOLS, CountInput, Dataset, DescribeInput, EmergedInput, FindGapsInput, Tool
from plugin import count_cooccurrence, describe_corpus, exact_emerged_gaps, find_gaps, rule
from plugin.bundle import load

ROOT = Path(__file__).resolve().parents[1]
EDGE = {"dataset": Dataset.EDGE_CASES, "min_papers": 4, "threshold": "0.80", "max_jaccard": "0.25"}
EDGE_ID = "edge-cases-2018-2019-m4-t0.800-j0.250"


def checked(tool: Tool, given, made, workspace: Path) -> dict:
    """verify_output on a tool call, with values built the way the sandbox builds them."""
    given_class, made_class = TOOLS[tool]
    return verifier.verify_output(
        tool.value,
        build_output(plain_output(given), given_class),
        build_output(plain_output(made), made_class),
        str(workspace),
    )


def gaps(workspace: Path, first: int, last: int, **changes):
    given = FindGapsInput(first_year=first, last_year=last, **(EDGE | changes))
    return given, find_gaps(given, workspace)


def count(workspace: Path, gap_set: str, first: int, last: int, dataset: Dataset = Dataset.EDGE_CASES):
    given = CountInput(dataset=dataset, gap_set_id=gap_set, first_year=first, last_year=last)
    return given, count_cooccurrence(given, workspace)


def slow_emerged(dataset: Dataset, cutoff: int, min_papers: int, threshold: str, max_jaccard: str, min_growth: int):
    """A second exact computation, straight from the raw JSON, by paper years and names: the gaps by the cutoff as
    {(a, b): (intersection, union, later count)}. It uses the bundled nested_pairs list rather than rule.nested."""
    raw = json.loads((ROOT / "src/plugin/data" / f"{dataset.value}.json").read_text())
    years = raw["paper_years"]
    nested = {frozenset(pair) for pair in raw["nested_pairs"]}
    t, ceiling = Fraction(threshold), Fraction(max_jaccard)
    before = [{p for p in c["papers"] if years[p] <= cutoff} for c in raw["concepts"]]
    after = [{p for p in c["papers"] if years[p] > cutoff} for c in raw["concepts"]]
    found = {}
    for i, first in enumerate(raw["concepts"]):
        for j, second in enumerate(raw["concepts"]):
            if j <= i or len(before[i]) < min_papers or len(before[j]) < min_papers or frozenset((i, j)) in nested:
                continue
            dot = sum(u * v for u, v in zip(first["embedding"], second["embedding"]))
            norms = sum(u * u for u in first["embedding"]) * sum(v * v for v in second["embedding"])
            if dot < 0 or Fraction(dot * dot, norms) < t * t:
                continue
            inter, union = len(before[i] & before[j]), len(before[i] | before[j])
            if Fraction(inter, union) <= ceiling:
                found[tuple(sorted((first["name"], second["name"])))] = (inter, union, len(after[i] & after[j]))
    return found


def test_the_nested_rule_matches_the_bundled_list() -> None:
    for dataset in Dataset:
        raw = json.loads((ROOT / "src/plugin/data" / f"{dataset.value}.json").read_text())
        names = [concept["name"] for concept in raw["concepts"]]
        pairs = [[i, j] for i in range(len(names)) for j in range(i + 1, len(names)) if rule.nested(names[i], names[j])]
        assert pairs == raw["nested_pairs"]


@pytest.mark.parametrize(
    ("dataset", "years", "papers", "concepts", "per_year"),
    [
        (Dataset.ACL_FULL, (2016, 2024), 21934, 493, [422, 760, 1232, 1692, 2516, 2562, 3399, 3748, 5603]),
        (Dataset.EDGE_CASES, (2018, 2021), 88, 16, [35, 32, 15, 6]),
    ],
)
def test_describe_corpus_counts_the_bundle(tmp_path: Path, dataset, years, papers, concepts, per_year) -> None:
    given = DescribeInput(dataset=dataset)
    made = describe_corpus(given, tmp_path)
    assert (made.first_year, made.last_year, made.papers, made.concepts) == (*years, papers, concepts)
    assert [row.papers for row in made.papers_per_year] == per_year
    assert [row.year for row in made.papers_per_year] == list(range(years[0], years[1] + 1))
    assert checked(Tool.DESCRIBE_CORPUS, given, made, tmp_path)["valid"] is True
    assert not list(tmp_path.iterdir())


def test_find_gaps_saves_the_gaps_of_its_range(tmp_path: Path) -> None:
    given, made = gaps(tmp_path, 2018, 2019)
    assert made.gap_set_id == EDGE_ID and (made.first_year, made.last_year) == (2018, 2019)
    assert (made.related_pairs, made.gap_count) == (5, 4)
    assert [(g.a, g.b, g.intersection, g.union) for g in made.gaps] == [
        ("ceiling-a", "ceiling-b", 2, 8),
        ("grow-a", "grow-b", 0, 8),
        ("overlap-a", "overlap-b", 1, 9),
        ("stall-a", "stall-b", 0, 8),
    ]
    saved = json.loads((tmp_path / "gaps" / f"{EDGE_ID}.json").read_text())
    assert saved["gaps"][1]["together_by_year"] == [0, 0, 1, 1]  # grow: 2 together after 2019
    assert saved["gaps"][2]["together_by_year"] == [0, 1, 1, 0]  # overlap: once in 2019, once in 2020
    assert checked(Tool.FIND_GAPS, given, made, tmp_path)["valid"] is True


def test_the_gap_set_id_is_fixed_by_the_inputs_and_decimals_by_value(tmp_path: Path) -> None:
    _, first = gaps(tmp_path, 2018, 2019)
    _, again = gaps(tmp_path, 2018, 2019, threshold="0.8", max_jaccard="0.250")
    assert first == again
    _, other = gaps(tmp_path, 2018, 2020)
    assert other.gap_set_id == "edge-cases-2018-2020-m4-t0.800-j0.250"
    assert rule.gap_set_id("acl-full", 2016, 2020, 15, Fraction("0.7"), Fraction("0.01")) == (
        "acl-full-2016-2020-m15-t0.700-j0.010"
    )
    assert rule.decimal_text(Fraction(1)) == "1.000"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"first_year": 2017}, "2018 <= first_year <= last_year <= 2021, got 2017 and 2019"),
        ({"last_year": 2022}, "2018 <= first_year <= last_year <= 2021, got 2018 and 2022"),
        ({"first_year": 2020}, "got 2020 and 2019"),
        ({"min_papers": 0}, "min_papers must be at least 1, got 0"),
        ({"threshold": "0.8000"}, "threshold must be a decimal string"),
        ({"max_jaccard": "0"}, "max_jaccard must be a decimal string"),
    ],
)
def test_find_gaps_says_what_is_wrong(tmp_path: Path, changes: dict, message: str) -> None:
    fields = {"first_year": 2018, "last_year": 2019} | changes
    with pytest.raises(ValueError, match=message):
        find_gaps(FindGapsInput(**(EDGE | fields)), tmp_path)


@pytest.fixture
def built(tmp_path: Path) -> Path:
    gaps(tmp_path, 2018, 2019)
    return tmp_path


def test_count_cooccurrence_counts_every_pair_of_the_gap_set(built: Path) -> None:
    given, made = count(built, EDGE_ID, 2020, 2021)
    assert [(c.a, c.b, c.count) for c in made.counts] == [
        ("ceiling-a", "ceiling-b", 2), ("grow-a", "grow-b", 2), ("overlap-a", "overlap-b", 1), ("stall-a", "stall-b", 1)
    ]
    assert (built / "counts" / f"{EDGE_ID}.2020-2021.json").is_file()
    assert checked(Tool.COUNT_COOCCURRENCE, given, made, built)["valid"] is True
    _, overlapping = count(built, EDGE_ID, 2019, 2021)  # any valid range is allowed, the tool does not judge it
    assert [c.count for c in overlapping.counts] == [4, 2, 2, 1]


def test_the_empty_range_after_the_last_year_counts_zero(tmp_path: Path) -> None:
    _, made = gaps(tmp_path, 2018, 2021)
    given, counted = count(tmp_path, made.gap_set_id, 2022, 2021)
    assert [c.count for c in counted.counts] == [0, 0, 0, 0]
    assert checked(Tool.COUNT_COOCCURRENCE, given, counted, tmp_path)["valid"] is True


@pytest.mark.parametrize(
    ("first", "last", "message"),
    [
        (2021, 2020, "or be first_year 2022 and last_year 2021 for the empty range"),
        (2023, 2021, "got 2023 and 2021"),
        (2022, 2022, "got 2022 and 2022"),
        (2017, 2019, "2018 <= first_year <= last_year <= 2021"),
    ],
)
def test_count_cooccurrence_refuses_other_reversed_or_outside_ranges(built: Path, first, last, message) -> None:
    with pytest.raises(ValueError, match=message):
        count(built, EDGE_ID, first, last)


def test_count_cooccurrence_needs_a_saved_gap_set_of_its_dataset(built: Path) -> None:
    with pytest.raises(ValueError, match="there is no gap set 'edge-cases-2018-2020"):
        count(built, "edge-cases-2018-2020-m4-t0.800-j0.250", 2021, 2021)
    with pytest.raises(ValueError, match="is of edge-cases: pass dataset edge-cases"):
        count(built, EDGE_ID, 2020, 2021, dataset=Dataset.ACL_FULL)


def test_verify_output_refuses_tampered_calls(built: Path) -> None:
    given, made = gaps(built, 2018, 2019)
    made.gaps[0].union += 1
    assert checked(Tool.FIND_GAPS, given, made, built)["valid"] is False
    made.gaps[0].union -= 1
    made.gap_count = 3
    assert checked(Tool.FIND_GAPS, given, made, built)["valid"] is False

    given, counted = count(built, EDGE_ID, 2020, 2021)
    counted.counts[3].count = 2  # stall raised to min_growth
    assert checked(Tool.COUNT_COOCCURRENCE, given, counted, built)["valid"] is False
    counted.counts[3].count = 1
    path = built / "gaps" / f"{EDGE_ID}.json"
    saved = json.loads(path.read_text())
    saved["gaps"][3]["together_by_year"][3] = 2
    path.write_text(json.dumps(saved))
    verdict = checked(Tool.COUNT_COOCCURRENCE, given, counted, built)
    assert verdict["valid"] is False and "not the gap set's pairs" in verdict["message"]
    saved["gaps"][3]["together_by_year"][1] = 1  # stall: an intersection the per-year counts no longer give
    path.write_text(json.dumps(saved))
    assert "not its per-year counts' total" in checked(Tool.COUNT_COOCCURRENCE, given, counted, built)["message"]


@pytest.mark.parametrize(
    ("dataset", "cutoff", "min_papers", "threshold", "max_jaccard", "min_growth", "sizes"),
    [
        (Dataset.ACL_FULL, 2020, 15, "0.70", "0.01", 3, (59, 29, 10)),
        (Dataset.ACL_FULL, 2021, 20, "0.70", "0.01", 3, (69, 33, 7)),
        (Dataset.ACL_FULL, 2024, 20, "0.70", "0.01", 3, (140, 83, 0)),
        (Dataset.EDGE_CASES, 2019, 4, "0.80", "0.25", 2, (5, 4, 2)),
        (Dataset.EDGE_CASES, 2021, 4, "0.80", "0.25", 2, (6, 4, 0)),
    ],
)
def test_the_reference_matches_a_slow_computation(
    tmp_path: Path, dataset, cutoff, min_papers, threshold, max_jaccard, min_growth, sizes
) -> None:
    given = EmergedInput(dataset, cutoff, min_papers, threshold, max_jaccard, min_growth)
    found = exact_emerged_gaps(given, tmp_path)
    slow = slow_emerged(dataset, cutoff, min_papers, threshold, max_jaccard, min_growth)
    assert {(g.a, g.b): (g.intersection, g.union) for g in found.gaps} == {k: v[:2] for k, v in slow.items()}
    assert {(c.a, c.b): c.count for c in found.later} == {k: v[2] for k, v in slow.items()}
    assert [(p.a, p.b) for p in found.emerged] == sorted(k for k, v in slow.items() if v[2] >= min_growth)
    stage1 = FindGapsInput(dataset, found.first_year, cutoff, min_papers, threshold, max_jaccard)
    related = find_gaps(stage1, tmp_path).related_pairs
    assert (related, len(found.gaps), len(found.emerged)) == sizes
    assert checked(Tool.EXACT_EMERGED_GAPS, given, found, tmp_path)["valid"] is True


def test_exact_emerged_gaps_needs_a_cutoff_within_the_corpus(tmp_path: Path) -> None:
    for cutoff in (2017, 2022):
        with pytest.raises(ValueError, match="cutoff_year must be from 2018 to 2021"):
            exact_emerged_gaps(EmergedInput(Dataset.EDGE_CASES, cutoff, 4, "0.80", "0.25", 2), tmp_path)
    with pytest.raises(ValueError, match="min_growth must be at least 1"):
        exact_emerged_gaps(EmergedInput(Dataset.EDGE_CASES, 2019, 4, "0.80", "0.25", 0), tmp_path)


def test_edge_cases_hold_the_boundaries() -> None:
    slow = slow_emerged(Dataset.EDGE_CASES, 2019, 4, "0.80", "0.25", 2)
    assert slow[("grow-a", "grow-b")] == (0, 8, 2)  # later count exactly min_growth: emerged
    assert slow[("stall-a", "stall-b")] == (0, 8, 1)  # min_growth - 1: not emerged
    assert slow[("ceiling-a", "ceiling-b")] == (2, 8, 2)  # Jaccard exactly max_jaccard, cosine exactly 0.80
    assert slow[("overlap-a", "overlap-b")] == (1, 9, 1)  # together in 2019 too, which belongs before
    assert ("above-a", "above-b") not in slow  # Jaccard 3/11 by 2019
    assert ("above-a", "above-b") in slow_emerged(Dataset.EDGE_CASES, 2018, 4, "0.80", "0.25", 2)  # Jaccard 0 by 2018
    assert ("late-a", "late-b") not in slow  # late-a is below min_papers by 2019
    assert ("late-a", "late-b") in slow_emerged(Dataset.EDGE_CASES, 2020, 4, "0.80", "0.25", 2)
    assert ("machine translation", "translation") not in slow and ("unlike-a", "unlike-b") not in slow
    corpus = load(Dataset.EDGE_CASES)
    late = corpus.papers[corpus.names.index("late-a")]
    assert len(late) == 10 and sum(1 for p in late if corpus.years[p] <= 2019) == 3  # frequent overall only
    assert slow_emerged(Dataset.EDGE_CASES, 2021, 4, "0.80", "0.25", 2).keys() == {
        ("grow-a", "grow-b"), ("late-a", "late-b"), ("overlap-a", "overlap-b"), ("stall-a", "stall-b")
    }


def test_the_two_rule_files_are_identical() -> None:
    assert (ROOT / "src/plugin/rule.py").read_text() == (ROOT / "verifier/rule.py").read_text()


def test_the_gap_and_frequency_rules() -> None:
    assert rule.is_gap(1, 4, Fraction(1, 4)) and not rule.is_gap(3, 11, Fraction(1, 4)) and rule.is_gap(0, 9, Fraction(1, 1000))
    assert rule.frequent(4, 4) and not rule.frequent(3, 4)
    assert rule.similar(4, 5, 5, Fraction(4, 5)) and not rule.similar(-4, 5, 5, Fraction(4, 5))
    assert verifier.rule.gap_set_id("edge-cases", 2018, 2019, 4, Fraction(4, 5), Fraction(1, 4)) == EDGE_ID


@pytest.mark.parametrize("text", ["0", "0.0", "1.001", "1.5", "0.8000", ".8", "0.8e0", " 0.8", "-0.5", "0,8", "nan", ""])
def test_decimals_outside_the_rule_are_refused(text: str) -> None:
    assert rule.parse_decimal(text) is None and verifier.rule.parse_decimal(text) is None


def test_the_verifier_uses_only_allowed_names() -> None:
    for path in (ROOT / "verifier").iterdir():
        assert path.suffix == ".py" or path.name == "__pycache__"
        if path.suffix != ".py":
            continue
        source = path.read_text()
        for name in ("open(", "eval(", "exec(", "getattr(", "import os", "import random", "import time", "subprocess",
                     "datetime", "write_text", "environ", "__dict__"):
            assert name not in source, f"{path.name} uses {name}"
