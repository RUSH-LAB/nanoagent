"""The benchmark rules, B1 to B6, and the checks on a log and on min_runs they need, in standard-library code
on plain values (ints, strings, lists and dicts) with integer arithmetic only and no file I/O.
verifier/rules.py is a byte-for-byte copy: the server builds the answer key with it and the verifier
recomputes the answer with it."""

DATASETS = ("small", "standard", "edge-cases")
METHODS = ("naive", "lsh")
STATUSES = ("ok", "failed")
METRICS = ("wall_ms", "peak_mb", "tokens")
MEASURES = ("corpus_size", *METRICS)  # a run's positive ints
FEWEST_RUNS, MOST_RUNS = 1, 10  # the range of min_runs
MOST_NAMED = 5  # the wrong fields a verdict's message names


def count_problem(value):
    """What keeps ``value`` from being a positive int, in words, or None: a bool is not an int here."""
    if type(value) is not int:
        return f"is not an int: {value!r}"
    return None if value >= 1 else f"is not positive: {value!r}"


def min_runs_problem(min_runs):
    """What is wrong with min_runs, or None: an int (not a bool) from FEWEST_RUNS to MOST_RUNS."""
    if type(min_runs) is not int or not FEWEST_RUNS <= min_runs <= MOST_RUNS:
        return f"min_runs must be an int from {FEWEST_RUNS} to {MOST_RUNS}, not {min_runs!r}"
    return None


def runs_problem(runs):
    """What is wrong with a log, in words, or None. ``runs`` is a list of {run_id, method, corpus_size,
    status, wall_ms, peak_mb, tokens}: non-empty string ids, unique and sorted; a known method and status;
    and positive ints."""
    for run in runs:
        run_id = run["run_id"]
        if not isinstance(run_id, str) or run_id == "":
            return f"run id {run_id!r} is not a non-empty string"
        if run["method"] not in METHODS:
            return f"run {run_id}'s method {run['method']!r} is not one of {', '.join(METHODS)}"
        if run["status"] not in STATUSES:
            return f"run {run_id}'s status {run['status']!r} is not one of {', '.join(STATUSES)}"
        for measure in MEASURES:
            problem = count_problem(run[measure])
            if problem:
                return f"run {run_id}'s {measure} {problem}"
    ids = [run["run_id"] for run in runs]
    repeated = sorted({run_id for run_id in ids if ids.count(run_id) > 1})
    if repeated:
        return f"run id {repeated[0]!r} is listed more than once"
    if ids != sorted(ids):
        first = next(index for index in range(len(ids) - 1) if ids[index] > ids[index + 1])
        return f"run ids are not sorted ascending: {ids[first]!r} comes before {ids[first + 1]!r}"
    return None


def lower_median(values):
    """B3: the value at index (n - 1) // 2 of the values sorted ascending."""
    return sorted(values)[(len(values) - 1) // 2]


def method_summary(group, min_runs):
    """B2-B3: a group's ok-run count and, when it is sufficient, each metric's lower median, else nulls."""
    sufficient = len(group) >= min_runs
    return {"runs": len(group), **{metric: lower_median([run[metric] for run in group]) if sufficient else None for metric in METRICS}}


def speedup_pct(naive_ms, lsh_ms):
    """B4: 100 * naive_ms / lsh_ms, rounded half up, in integers."""
    return (200 * naive_ms + lsh_ms) // (2 * lsh_ms)


def report(runs, min_runs):
    """B1-B6: one row per corpus size in the log, ascending, from its ok runs only."""
    ok = [run for run in runs if run["status"] == "ok"]
    rows = []
    for size in sorted({run["corpus_size"] for run in runs}):
        naive, lsh = (method_summary([run for run in ok if run["corpus_size"] == size and run["method"] == method], min_runs) for method in METHODS)
        both = naive["wall_ms"] is not None and lsh["wall_ms"] is not None
        rows.append({
            "corpus_size": size,
            "naive": naive,
            "lsh": lsh,
            "speedup_pct": speedup_pct(naive["wall_ms"], lsh["wall_ms"]) if both else None,
            "lsh_wins": both and all(lsh[metric] < naive[metric] for metric in METRICS),
        })
    return rows
