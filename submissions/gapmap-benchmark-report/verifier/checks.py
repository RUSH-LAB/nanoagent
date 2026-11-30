"""Shared verdict helpers: a result, the ordered constraint list the task verdict carries, the input checks
the tools share, and plain forms of the contract instances the rules work on."""

from contract import Dataset

from .rules import DATASETS, METRICS, min_runs_problem

MOST = 10  # list entries a constraint's expected or actual shows


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def compact(value):
    """A value small enough for a verdict: lists cut to MOST entries, mappings to MOST keys."""
    if isinstance(value, list) and len(value) > MOST:
        return value[:MOST] + [f"… {len(value) - MOST} more"]
    if isinstance(value, dict) and len(value) > MOST:
        return {**dict(list(value.items())[:MOST]), "…": f"{len(value) - MOST} more"}
    return value


def constraint(identifier, text, ok, expected=None, actual=None, message=""):
    """One constraint's entry, always with the same keys: ok is True (holds), False (fails) or None (not
    checked: a check it needs did not hold); expected and actual where they say something, else None;
    and message, why it fails or why it was not checked ("" when it holds)."""
    return {
        "id": identifier,
        "constraint": text,
        "ok": ok,
        "expected": compact(expected),
        "actual": compact(actual),
        "message": "" if ok is True else (message or text),
    }


def summary(constraints):
    """A failed verdict's message: the first failing constraint (or, when none fails, the first not
    checked), its id and why, then how many more fail: "disjoint: paper 'E7' is in 2 regions: ab_only, abc (+1 more)"."""
    failed = [entry for entry in constraints if entry["ok"] is False]
    first = failed[0] if failed else next(entry for entry in constraints if entry["ok"] is not True)
    reason = first["message"].removesuffix(".")
    return f"{first['id']}: {reason}" + (f" (+{len(failed) - 1} more)" if len(failed) > 1 else "")


def dataset_problem(dataset):
    """What is wrong with a contract Dataset value, or None."""
    value = dataset.value if isinstance(dataset, Dataset) else dataset
    return None if value in DATASETS else f"dataset must be one of {', '.join(DATASETS)}, not {value!r}"


def shape_problem(value):
    """What is wrong with a BenchmarkInput's shape, or None: a known dataset and an int min_runs (not a bool)
    from 1 to 10."""
    return dataset_problem(value.dataset) or min_runs_problem(value.min_runs)


def plain_runs(runs):
    """Contract Runs as plain dicts, in their order."""
    return [
        {
            "run_id": run.run_id,
            "method": run.method,
            "corpus_size": run.corpus_size,
            "status": run.status,
            "wall_ms": run.wall_ms,
            "peak_mb": run.peak_mb,
            "tokens": run.tokens,
        }
        for run in runs
    ]


def plain_summary(summary):
    """A contract MethodSummary as a plain dict. Every field is read by name: the verifier's sandbox allows
    no getattr."""
    found = {"wall_ms": summary.wall_ms, "peak_mb": summary.peak_mb, "tokens": summary.tokens}
    return {"runs": summary.runs, **{metric: found[metric] for metric in METRICS}}


def plain_rows(rows):
    """Contract SizeRows as plain dicts, in their order, shaped as rules.report gives them."""
    return [
        {
            "corpus_size": row.corpus_size,
            "naive": plain_summary(row.naive),
            "lsh": plain_summary(row.lsh),
            "speedup_pct": row.speedup_pct,
            "lsh_wins": row.lsh_wins,
        }
        for row in rows
    ]
