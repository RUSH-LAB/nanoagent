"""The find-emerged-gaps task's output check, against the exact_emerged_gaps reference and the saved files.

The first failing check decides: malformed output, the gap count, precision, provenance, then recall. Only a
recall failure keeps a partial score, the F1 of the emerged sets; every other failure scores 0.
"""

from .checks import count_file, counts_of, gap_file, gap_set_problem, result, same_inputs
from .rule import gap_set_id, parse_decimal


def verify_task(arguments, output, reference, workspace):
    """``arguments``: a contract EmergedInput; ``output``: an EmergedOutput; ``reference``: an ExactOutput."""
    if (reference.dataset, reference.cutoff_year, reference.min_papers, reference.min_growth) != (
        arguments.dataset, arguments.cutoff_year, arguments.min_papers, arguments.min_growth
    ) or (parse_decimal(reference.threshold), parse_decimal(reference.max_jaccard)) != (
        parse_decimal(arguments.threshold), parse_decimal(arguments.max_jaccard)
    ):
        return result(False, "the reference is for other task inputs than the task")
    threshold, max_jaccard = parse_decimal(arguments.threshold), parse_decimal(arguments.max_jaccard)
    if threshold is None or max_jaccard is None:
        return result(False, "threshold and max_jaccard must be decimal strings in (0, 1] with at most 3 places")
    first, cutoff, last = reference.first_year, arguments.cutoff_year, reference.last_year

    # 1. Malformed: two distinct known concepts per pair, each pair once in either order, a count of at least 0.
    concepts = set(reference.concepts)
    submitted = []
    for pair in output.emerged:
        if pair.a == pair.b:
            return result(False, f"pair ({pair.a!r}, {pair.b!r}) pairs a concept with itself")
        for concept in (pair.a, pair.b):
            if concept not in concepts:
                return result(False, f"{concept!r} is not a concept of {arguments.dataset.value}")
        submitted.append((min(pair.a, pair.b), max(pair.a, pair.b)))
    if len(set(submitted)) != len(submitted):
        return result(False, "a pair is submitted twice, counting (a, b) and (b, a) as one pair")
    if output.gaps_at_cutoff < 0:
        return result(False, f"gaps_at_cutoff must be at least 0, got {output.gaps_at_cutoff}")

    # 2. Gap count: as many gaps from the corpus's first year to cutoff_year as the reference finds.
    gaps = [(gap.a, gap.b, gap.intersection, gap.union) for gap in reference.gaps]
    if output.gaps_at_cutoff != len(gaps):
        return result(
            False, f"gaps_at_cutoff is {output.gaps_at_cutoff}, but {len(gaps)} gaps existed from {first} to {cutoff}"
        )

    # 3. Precision: every submitted pair is an emerged gap by the reference.
    emerged = {(pair.a, pair.b) for pair in reference.emerged}
    false = [pair for pair in submitted if pair not in emerged]
    if false:
        return result(False, f"{len(false)} submitted pairs are not emerged gaps, e.g. {false[0]}", false_pairs=len(false))

    # 4. Provenance: the stage-1 gap set has every task input, from the first year to cutoff_year, and holds exactly
    # the reference's gaps; the stage-2 counts are that gap set's, from cutoff_year + 1 to the last year.
    stage1 = gap_set_id(arguments.dataset.value, first, cutoff, arguments.min_papers, threshold, max_jaccard)
    saved = gap_file(workspace, stage1)
    if saved is None or not same_inputs(saved, arguments.dataset.value, first, cutoff, arguments.min_papers,
                                        arguments.threshold, arguments.max_jaccard):
        return result(
            False, f"no find_gaps result covers {first} to {cutoff} with the task's dataset, min_papers, threshold"
            " and max_jaccard",
        )
    problem = gap_set_problem(saved)
    if problem:
        return result(False, problem)
    if [(g["a"], g["b"], g["intersection"], g["union"]) for g in saved["gaps"]] != gaps:
        return result(False, f"gap set {stage1} does not hold exactly the gaps from {first} to {cutoff}, at their sizes")
    if saved["gap_count"] != output.gaps_at_cutoff:
        return result(False, f"gaps_at_cutoff is not gap set {stage1}'s gap_count {saved['gap_count']}")
    if submitted:
        counted = count_file(workspace, stage1, cutoff + 1, last)
        if counted is None or (counted["gap_set_id"], counted["dataset"]) != (stage1, arguments.dataset.value):
            return result(False, f"no count_cooccurrence result covers {cutoff + 1} to {last} for gap set {stage1}")
        expected = counts_of(saved, cutoff + 1, last)
        later = [(c.a, c.b, c.count) for c in reference.later]
        if [(c["a"], c["b"], c["count"]) for c in counted["counts"]] != expected or expected != later:
            return result(False, f"the counts from {cutoff + 1} to {last} for gap set {stage1} are not the exact ones")
        counts = {(a, b): count for a, b, count in expected}
        for pair in submitted:
            if counts[pair] < arguments.min_growth:
                return result(False, f"pair {pair} was counted {counts[pair]} times after {cutoff}, below min_growth")

    # 5. Recall: valid only when every emerged gap is submitted; otherwise the score is the F1 of the two sets.
    details = {"submitted": len(submitted), "reference": len(emerged), "gaps_at_cutoff": len(gaps)}
    message = f"found {len(submitted)} of {len(emerged)} emerged gaps among {len(gaps)} gaps by {cutoff}"
    if len(submitted) < len(emerged):
        score = 2 * len(submitted) / (len(submitted) + len(emerged))
        return result(False, f"{message}: some emerged gaps are missing", score=score, **details)
    return result(True, message, **details)
