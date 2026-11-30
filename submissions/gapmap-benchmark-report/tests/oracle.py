"""An independent implementation of the rules, written from the task's instructions alone (the plugin sorts and
indexes, and computes the speedup with an integer formula; this uses statistics.median_low, and an exact
Fraction rounded half up), and importing nothing of the plugin, so the tests compare two readings of the
same rules."""

import math
from collections import defaultdict
from fractions import Fraction
from statistics import median_low

METRICS = ("wall_ms", "peak_mb", "tokens")


def half_up(value):
    return math.floor(value + Fraction(1, 2))


def oracle(runs, min_runs):
    """The rows, [{corpus_size, naive, lsh, speedup_pct, lsh_wins}], for raw runs and min_runs."""
    groups = defaultdict(list)
    for run in runs:
        if run["status"] == "ok":
            groups[run["corpus_size"], run["method"]].append(run)
    rows = []
    for size in sorted({run["corpus_size"] for run in runs}):
        found = {}
        for method in ("naive", "lsh"):
            group = groups[size, method]
            enough = len(group) >= min_runs
            found[method] = {"runs": len(group)} | {metric: median_low(run[metric] for run in group) if enough else None for metric in METRICS}
        naive, lsh = found["naive"], found["lsh"]
        both = None not in (naive["wall_ms"], lsh["wall_ms"])
        rows.append({
            "corpus_size": size,
            "naive": naive,
            "lsh": lsh,
            "speedup_pct": half_up(Fraction(100 * naive["wall_ms"], lsh["wall_ms"])) if both else None,
            "lsh_wins": both and min(naive[metric] - lsh[metric] for metric in METRICS) > 0,
        })
    return rows
