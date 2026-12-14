"""Cross-model numbers for report section 8.5 (exploratory), from the counted runs.
    uv run --no-project --with numpy python3 reports/tss10/make_xmodel.py
It writes xmodel.tex beside it: an \\X... macro for each number. Accuracy, runs right and errors are read from
outputs_errors_counted/ (a run that ended in an error is a failure); dollars and tokens from outputs/ (the retried
runs), as in the rest of the report. Nothing is random between two runs of this script: every draw comes from SEED.

The unit is the case (100 cases: 10 tasks of 10, the same for every model and harness). A case's accuracy on an arm
is the mean over its runs (3 on nanoagent and nanoagent-bloom, 1 on the others).
  Cluster interval: a paired two-stage bootstrap, tasks drawn with replacement and then cases within each drawn task,
    the same draws for every arm and model. (make_comparison.py's interval keeps the ten tasks fixed; that one is the
    registered interval and stays the only one held against the margin.)
  Tests: a paired sign-flip test on the per-case differences, at case level (tasks fixed, Monte Carlo) and at task
    level (exact over the 2^10 flips of the task sums), Holm-adjusted within a family: the 10 pairs of models on one
    harness, or the 6 pairs of {codex, pi, nanoagent, nanoagent-bloom} on one model.
  Heterogeneity of the flag's effect across models: a permutation of the model labels within each case (tasks
    fixed); a Wald test on the cluster-bootstrap covariance and a Hotelling test on the ten task means, both referred
    to F(4, 6), since there are ten clusters.
  Dollars: "first" is a case's first run on the arm. Later repeats of the 3-run arms found a warm prompt cache, so
    only first runs are compared with the 1-run harnesses and across models.
  Dollars per correct answer: over one set of runs, outputs_errors_counted/: what all counted runs of the arm were
    billed (errored runs included) divided by the runs right.
The script stops if a statement section 8.5 makes in words no longer holds (the asserts at the end).

It also writes three sets of counts that sections 3 to 6 quote and no other generated file holds:
  from formal/<task>.json (what the installed build sends with the flag on): each handbook's units kept and in all,
    and over the ten handbooks the words in, the words sent, the words of the omission markers among them and the
    share of the handbooks' words sent verbatim;
  from the run records in outputs/: how many of the NanoAgent runs were made with the earlier build of our fork;
  from the installed compressor: the fixed sizes of its splitter and its false-positive rate.
"""

import collections
import glob
import importlib.util
import itertools
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED, RESAMPLES, FLIPS = 580, 20000, 100000
MODELS = {"Ds": "deepseek/deepseek-v4.1-flash-1017", "Gpt": "openai/gpt-oss-120b", "Qwen": "qwen/qwen4-35b-a3b", "Luna": "openai/gpt-6-luna", "Glm": "z-ai/glm-5.3-flash"}
TAGS = list(MODELS)
OFF, ON = "nanoagent", "nanoagent-bloom"
MAIN = ["codex", "pi", OFF, ON]
SHIPPING = "shipping-company-flight-booking"


def load(folder: str) -> dict:
    """(model, harness, task, case) -> the runs in the order made: (right, errored, billed dollars, input tokens, harness version)."""
    runs = collections.defaultdict(list)
    for file in glob.glob(str(ROOT / folder / "*" / "result.json")):
        r = json.loads(Path(file).read_text(encoding="utf-8"))
        run, result, eff = r["run"], r["result"], r["efficiency"]
        right = result["error"] is None and bool((result.get("check") or {}).get("correct"))
        runs[(run["model"], run["harness"], run["task"], run["case"])].append((run["started_at"], right, result["error"] is not None, eff.get("cost_usd") or 0.0, eff["tokens"]["input"], run["harness_version"]))
    return {key: [r[1:] for r in sorted(made)] for key, made in runs.items()}


COUNTED, RETRIED = load("outputs_errors_counted"), load("outputs")
CASES = sorted({key[2:] for key in COUNTED})
TASKS = sorted({task for task, _ in CASES})
assert len(CASES) == 100 and len(TASKS) == 10 and all(CASES[i][0] == TASKS[i // 10] for i in range(100))
assert {key[0] for key in COUNTED} == set(MODELS.values())
for model in MODELS.values():
    for harness in MAIN:
        for folder in (COUNTED, RETRIED):
            assert all(len(folder[(model, harness, *case)]) == (3 if harness in (OFF, ON) else 1) for case in CASES), (model, harness)
TASK_OF = np.repeat(np.arange(10), 10)


def per_case(runs: dict, tag: str, harness: str, field: int, first: bool = False) -> np.ndarray:
    return np.array([np.mean([r[field] for r in (runs[(MODELS[tag], harness, *case)][:1] if first else runs[(MODELS[tag], harness, *case)])]) for case in CASES], dtype=float)


def log_token_ratio(tag: str) -> np.ndarray:
    """make_comparison.py's paired estimator: per case, the log of mean input tokens on over off, runs without a model call left out."""
    out = []
    for case in CASES:
        on = [r[3] for r in RETRIED[(MODELS[tag], ON, *case)] if r[3] > 0]
        off = [r[3] for r in RETRIED[(MODELS[tag], OFF, *case)] if r[3] > 0]
        out.append(math.log(np.mean(on) / np.mean(off)) if on and off else np.nan)
    return np.array(out)


rng = np.random.default_rng(SEED)
drawn = rng.integers(0, 10, size=(RESAMPLES, 10))
CLUSTER = (drawn[:, :, None] * 10 + rng.integers(0, 10, size=(RESAMPLES, 10, 10))).reshape(RESAMPLES, 100)
FLIP = rng.choice([-1.0, 1.0], size=(FLIPS, 100))
TASK_SIGNS = np.array(list(itertools.product([-1.0, 1.0], repeat=10)))


def boot(x: np.ndarray) -> np.ndarray:
    return x[CLUSTER].mean(1)


def ci(draws: np.ndarray) -> tuple[float, float]:
    return float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))


def sign_flip(d: np.ndarray) -> tuple[float, float]:
    """Two-sided p of mean(d) = 0: case level (tasks fixed) and task level (exact)."""
    observed = abs(d.mean())
    case = (1 + (np.abs(FLIP @ d) / 100 >= observed - 1e-12).sum()) / (1 + FLIPS)
    sums = np.array([d[TASK_OF == t].sum() for t in range(10)])
    return float(case), float((np.abs(TASK_SIGNS @ sums) / 100 >= observed - 1e-12).mean())


def holm(ps: list[float]) -> list[float]:
    adjusted, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(np.argsort(ps)):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adjusted[i] = running
    return adjusted


def beta_inc(a: float, b: float, x: float) -> float:
    """The regularized incomplete beta function, by its continued fraction."""
    if x <= 0 or x >= 1:
        return float(x >= 1)
    if x > (a + 1) / (a + b + 2):
        return 1 - beta_inc(b, a, 1 - x)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)) / a
    c, d = 1.0, 1 / max(1 - (a + b) * x / (a + 1), 1e-300)
    h = d
    for m in range(1, 500):
        for numerator in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 / (1 + numerator * d if abs(1 + numerator * d) > 1e-300 else 1e-300)
            c = 1 + numerator / c if abs(1 + numerator / c) > 1e-300 else 1e-300
            h *= d * c
        if abs(d * c - 1) < 1e-14:
            break
    return front * h


def hotelling_p(t2: float, k: int, clusters: int = 10) -> float:
    """p of a Wald or Hotelling statistic on k contrasts with `clusters` clusters: T2 (n-k) / (k (n-1)) ~ F(k, n-k)."""
    f = t2 * (clusters - k) / (k * (clusters - 1))
    return beta_inc((clusters - k) / 2, k / 2, (clusters - k) / (clusters - k + k * f))


def equal_wald(estimates: np.ndarray, draws: np.ndarray) -> float:
    """p that the estimates are equal: a Wald statistic on the bootstrap covariance of their contrasts, F reference."""
    k = len(estimates) - 1
    contrasts = np.eye(k + 1)[1:] - np.eye(k + 1)[:1]
    d = contrasts @ estimates
    return hotelling_p(float(d @ np.linalg.solve(contrasts @ np.cov(draws.T) @ contrasts.T, d)), k)


def equal_task_means(by_model: np.ndarray) -> float:
    """p that the models' mean per-case values are equal: Hotelling's test on the ten vectors of task means."""
    k = len(by_model) - 1
    contrasts = np.eye(k + 1)[1:] - np.eye(k + 1)[:1]
    y = np.array([[row[TASK_OF == t].mean() for row in by_model] for t in range(10)]) @ contrasts.T
    return hotelling_p(float(y.mean(0) @ np.linalg.solve(np.cov(y.T) / 10, y.mean(0))), k)


def equal_permutation(by_model: np.ndarray) -> float:
    """p that the models' per-case values are exchangeable within a case (tasks fixed): the variance of the model means."""
    draw = np.random.default_rng(SEED + 1)
    observed, count, rounds = by_model.mean(1).var(), 0, 200
    for _ in range(rounds):
        order = np.argsort(draw.random((100,) + by_model.shape), axis=1)
        count += (np.take_along_axis(np.broadcast_to(by_model, (100,) + by_model.shape), order, axis=1).mean(2).var(1) >= observed - 1e-12).sum()
    return (count + 1) / (100 * rounds + 1)


macros: dict[str, str] = {}


def put(name: str, value: float | int | str, digits: int = 1) -> None:
    assert name.isalpha() and name not in macros, name
    if isinstance(value, (int, np.integer)):
        macros[name] = f"{int(value):,}"
    elif isinstance(value, str):
        macros[name] = value
    else:
        text = f"{value:.{digits}f}"
        macros[name] = f"{0:.{digits}f}" if float(text) == 0 else text  # never -0.0


def p_text(p: float) -> str:
    return "$<$0.001" if p < 0.001 else f"{p:.3f}" if p < 0.095 else f"{p:.2f}"


acc = {(t, h): per_case(COUNTED, t, h, 0) for t in TAGS for h in MAIN}
first_usd = {(t, h): per_case(RETRIED, t, h, 2, first=True) for t in TAGS for h in MAIN}
all_usd = {(t, h): per_case(RETRIED, t, h, 2) for t in TAGS for h in MAIN}
counted_usd = {(t, h): per_case(COUNTED, t, h, 2) for t in TAGS for h in MAIN}
put("XResamples", RESAMPLES)
put("XSeed", SEED)

# (a) The models on our harness, flag on.
on_draws = np.stack([boot(acc[(t, ON)]) for t in TAGS], 1)
ranks = (-on_draws).argsort(1).argsort(1) + 1
per_right = {}
for i, t in enumerate(TAGS):
    a = acc[(t, ON)]
    low, high = ci(100 * on_draws[:, i])
    put(f"X{t}OnAcc", 100 * a.mean()), put(f"X{t}OnAccLow", low), put(f"X{t}OnAccHigh", high)
    put(f"X{t}OnAccRetried", 100 * per_case(RETRIED, t, ON, 0).mean())
    put(f"X{t}OnErrors", int(sum(r[1] for case in CASES for r in COUNTED[(MODELS[t], ON, *case)])))
    put(f"X{t}OnFirstUsd", 1000 * first_usd[(t, ON)].mean(), 2)
    per_right[t] = counted_usd[(t, ON)].sum() / a.sum()
    low, high = ci(1000 * counted_usd[(t, ON)][CLUSTER].sum(1) / a[CLUSTER].sum(1))
    put(f"X{t}OnPerRight", 1000 * per_right[t], 2), put(f"X{t}OnPerRightLow", low, 2), put(f"X{t}OnPerRightHigh", high, 2)
    put(f"X{t}OnRankLow", int(np.percentile(ranks[:, i], 2.5))), put(f"X{t}OnRankHigh", int(np.percentile(ranks[:, i], 97.5)))
    best = on_draws == on_draws.max(1, keepdims=True)
    put(f"X{t}OnFirstShare", 100 * (best[:, i] / best.sum(1)).mean(), 0)
put("XOnRuns", sum(len(COUNTED[(MODELS["Ds"], ON, *case)]) for case in CASES))

pairs = list(itertools.combinations(TAGS, 2))
tests = {pair: sign_flip(acc[(pair[0], ON)] - acc[(pair[1], ON)]) for pair in pairs}
holm_case = dict(zip(pairs, holm([tests[p][0] for p in pairs])))
holm_task = dict(zip(pairs, holm([tests[p][1] for p in pairs])))
lead = {}
for other in ("Luna", "Qwen", "Glm"):
    d = 100 * (acc[("Ds", ON)] - acc[(other, ON)])
    low, high = ci(boot(d))
    lead[other] = (d.mean(), holm_case[("Ds", other)], holm_task[("Ds", other)])
    put(f"XLead{other}", d.mean()), put(f"XLead{other}Low", low), put(f"XLead{other}High", high)
put("XLeadHolmCaseMax", p_text(max(v[1] for v in lead.values())))
put("XLeadHolmTaskMin", p_text(min(v[2] for v in lead.values()))), put("XLeadHolmTaskMax", p_text(max(v[2] for v in lead.values())))
last = {t: 100 * (acc[(t, ON)] - acc[("Gpt", ON)]).mean() for t in TAGS if t != "Gpt"}
last_task = max(holm_task[tuple(sorted((t, "Gpt"), key=TAGS.index))] for t in last)
put("XLastGapMin", min(last.values()), 0), put("XLastGapMax", max(last.values()), 0), put("XLastHolmTaskMax", p_text(last_task))
middle = [p for p in pairs if set(p) <= {"Luna", "Qwen", "Glm"}]
put("XMiddleGapMax", max(abs(100 * (acc[(a, ON)] - acc[(b, ON)]).mean()) for a, b in middle))
put("XMiddleHolmCaseMin", p_text(min(holm_case[p] for p in middle)))
put("XDsPerRightTimes", per_right["Ds"] / max(per_right[t] for t in ("Luna", "Qwen")), 0)
put("XDsFirstUsdTimes", first_usd[("Ds", ON)].mean() / max(first_usd[(t, ON)].mean() for t in ("Luna", "Qwen")), 0)

# (b) The flag's effect per model, and whether it differs between models.
effect = np.array([acc[(t, ON)] - acc[(t, OFF)] for t in TAGS]) * 100
effect_draws = np.stack([boot(row) for row in effect], 1)
for i, t in enumerate(TAGS):
    low, high = ci(effect_draws[:, i])
    put(f"X{t}Flag", effect[i].mean()), put(f"X{t}FlagLow", low), put(f"X{t}FlagHigh", high)
    put(f"X{t}Headroom", 100 - 100 * acc[(t, OFF)].mean())
put("XDsFlagTaskP", p_text(sign_flip(effect[0])[1]))
put("XDsFlagWithoutShipping", effect[0][TASK_OF != TASKS.index(SHIPPING)].mean())
gain_tests = {pair: sign_flip(effect[TAGS.index(pair[0])] - effect[TAGS.index(pair[1])]) for pair in pairs}
gain_case = dict(zip(pairs, holm([gain_tests[p][0] for p in pairs])))
gain_task = dict(zip(pairs, holm([gain_tests[p][1] for p in pairs])))
widest = max(pairs, key=lambda p: abs((effect[TAGS.index(p[0])] - effect[TAGS.index(p[1])]).mean()))
put("XGainWidest", abs((effect[TAGS.index(widest[0])] - effect[TAGS.index(widest[1])]).mean()))
put("XGainWidestHolmCase", p_text(gain_case[widest])), put("XGainWidestHolmTask", p_text(gain_task[widest]))
put("XGainHolmCaseMin", p_text(min(gain_case.values())))
without = [i for i, t in enumerate(TAGS) if t != "Gpt"]
hetero = {"Permutation": equal_permutation(effect), "Wald": equal_wald(effect.mean(1), effect_draws), "TaskMeans": equal_task_means(effect),
          "PermutationWithout": equal_permutation(effect[without]), "WaldWithout": equal_wald(effect[without].mean(1), effect_draws[:, without])}
for name, p in hetero.items():
    put(f"XHetero{name}", p_text(p))

# (c) Our harness against the reference harnesses, per model.
ratios = {"codex": {}, "pi": {}}
survivors = []
for t in TAGS:
    for ref, Ref in (("codex", "Codex"), ("pi", "Pi")):
        d = 100 * (acc[(t, ON)] - acc[(t, ref)])
        low, high = ci(boot(d))
        put(f"X{t}Vs{Ref}", d.mean()), put(f"X{t}Vs{Ref}Low", low), put(f"X{t}Vs{Ref}High", high)
        ratios[ref][t] = first_usd[(t, ON)].mean() / first_usd[(t, ref)].mean()
        put(f"X{t}Vs{Ref}UsdRatio", ratios[ref][t], 2)
        put(f"X{t}OffVs{Ref}UsdRatio", first_usd[(t, OFF)].mean() / first_usd[(t, ref)].mean(), 2)
    family = list(itertools.combinations(MAIN, 2))
    ps = [sign_flip(acc[(t, a)] - acc[(t, b)]) for a, b in family]
    for pair, c, k in zip(family, holm([p[0] for p in ps]), holm([p[1] for p in ps])):
        if c < 0.05 or k < 0.05:
            survivors.append((t, pair, c, k))
        if t == "Gpt" and pair == ("codex", OFF):
            put("XGptOffVsCodex", 100 * (acc[(t, OFF)] - acc[(t, "codex")]).mean()), put("XGptOffVsCodexHolmCase", p_text(c)), put("XGptOffVsCodexHolmTask", p_text(k))
for ref, Ref in (("codex", "Codex"), ("pi", "Pi")):
    put(f"XVs{Ref}UsdRatioMin", min(ratios[ref].values()), 2), put(f"XVs{Ref}UsdRatioMax", max(ratios[ref].values()), 2)
    put(f"XVs{Ref}LowMin", min(float(macros[f"X{t}Vs{Ref}Low"]) for t in TAGS), 0), put(f"XVs{Ref}LowMax", max(float(macros[f"X{t}Vs{Ref}Low"]) for t in TAGS), 0)

# (d) What the flag saves, per model.
logs = np.array([log_token_ratio(t) for t in TAGS])
whole = ~np.isnan(logs).any(0)
put("XTokenCases", int(whole.sum()))
token_draws = np.stack([np.nanmean(row[CLUSTER], 1) for row in logs], 1)
put("XHeteroTokens", p_text(equal_wald(np.nanmean(logs, 1), token_draws)))
usd_logs, right_logs = [], []
for i, t in enumerate(TAGS):
    put(f"X{t}Tokens", 100 * (math.exp(np.nanmean(logs[i])) - 1))
    low, high = ci(100 * (np.exp(token_draws[:, i]) - 1))
    put(f"X{t}TokensLow", low), put(f"X{t}TokensHigh", high)
    on, off = all_usd[(t, ON)], all_usd[(t, OFF)]
    draws = on[CLUSTER].sum(1) / off[CLUSTER].sum(1)
    usd_logs.append(np.log(draws))
    low, high = ci(100 * (draws - 1))
    put(f"X{t}Usd", 100 * (on.sum() / off.sum() - 1)), put(f"X{t}UsdLow", low), put(f"X{t}UsdHigh", high)
    put(f"X{t}UsdFirst", 100 * (first_usd[(t, ON)].sum() / first_usd[(t, OFF)].sum() - 1))
    con, coff = counted_usd[(t, ON)], counted_usd[(t, OFF)]
    draws = (con[CLUSTER].sum(1) / acc[(t, ON)][CLUSTER].sum(1)) / (coff[CLUSTER].sum(1) / acc[(t, OFF)][CLUSTER].sum(1))
    low, high = ci(100 * (draws - 1))
    put(f"X{t}PerRightChange", 100 * ((con.sum() / acc[(t, ON)].sum()) / (coff.sum() / acc[(t, OFF)].sum()) - 1))
    put(f"X{t}PerRightChangeLow", low), put(f"X{t}PerRightChangeHigh", high)

# What the flag-on arm sends (formal/), the two builds (run records), the compressor's fixed sizes (installed module).
MARKER = re.compile(r'^\[\.\.\. \d+ words omitted, beginning: ".*" \.\.\.\]$')
index = json.loads((HERE / "formal" / "index.json").read_text(encoding="utf-8"))
assert sorted(index["tasks"]) == TASKS
totals = collections.Counter()
for task in TASKS:
    definition = json.loads((HERE / "formal" / f"{task}.json").read_text(encoding="utf-8"))
    record = definition["handbook"]
    assert record["mode"] == "bloom" and record["sent"] == "compressed" and record["sha256"] == index["tasks"][task]["handbook"]["bloom"]["sha256"], task
    marker_lines = [line for line in definition["system_prompt"].splitlines() if MARKER.match(line)]
    assert len(marker_lines) == record["markers"], task
    name = "".join(re.sub(r"\d", lambda d: ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"][int(d.group())], part.capitalize()) for part in task.split("-"))
    put(f"XUnits{name}Kept", record["kept_units"]), put(f"XUnits{name}All", record["units"])
    put(f"XUnits{name}Share", 100 * record["kept_units"] / record["units"], 0)
    totals.update(words_in=record["words_in"], words_sent=record["words_sent"], marker_words=sum(len(line.split()) for line in marker_lines), markers=record["markers"], units=record["units"], kept=record["kept_units"])
put("XFormalWordsIn", totals["words_in"]), put("XFormalWordsSent", totals["words_sent"]), put("XFormalMarkers", totals["markers"]), put("XFormalMarkerWords", totals["marker_words"])
put("XFormalUnits", totals["units"]), put("XFormalUnitsKept", totals["kept"])
put("XFormalSentShare", 100 * totals["words_sent"] / totals["words_in"]), put("XFormalVerbatimShare", 100 * (totals["words_sent"] - totals["marker_words"]) / totals["words_in"])

OURS = [OFF, ON, "nanoagent-air", "nanoagent-nohandbook"]
builds = collections.Counter((key[1], run[4]) for key, made in RETRIED.items() if key[1] in OURS for run in made)
versions = sorted({version for _, version in builds})
assert len(versions) == 2 and versions[1].endswith(index["nanoagent_commit"][:8]), versions
put("XBuildRuns", sum(builds.values())), put("XBuildEarlierRuns", sum(n for (_, version), n in builds.items() if version == versions[0]))
earlier_main = {h: sum(run[4] == versions[0] for key, made in RETRIED.items() if key[:2] == (MODELS["Ds"], h) for run in made) for h in (OFF, ON)}
assert earlier_main[OFF] == earlier_main[ON]
put("XBuildEarlierDsMain", earlier_main[OFF])

(module_file,) = glob.glob(str(ROOT / ".venv" / "lib" / "python*" / "site-packages" / "nanoagent" / "handbook" / "compress.py"))
spec = importlib.util.spec_from_file_location("installed_compress", module_file)  # standard library only: loads without NanoAgent
installed = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = installed
spec.loader.exec_module(installed)
put("XCompressLines", len(Path(module_file).read_text(encoding="utf-8").splitlines()))

put("XUnitMaxWords", installed.MAX_UNIT_WORDS), put("XUnitMinWords", installed.MIN_UNIT_WORDS)
assert installed.FALSE_POSITIVE_RATE == 1e-4 and installed.SEED == SEED and not hasattr(installed, "SMALL_HANDBOOK_WORDS") and not hasattr(installed, "MAX_KEPT_SHARE")

value = lambda name: float(macros[name].replace(",", ""))
# The statements of section 8.5 made in words: stop if one no longer holds.
compared = {tag: json.loads((HERE / f"comparison{'' if tag == 'Ds' else '_' + tag.lower()}.json").read_text())["numbers"] for tag in TAGS}
counted_cmp = {tag: json.loads((HERE / f"comparison_e{'cmp' if tag == 'Ds' else tag.lower()}.json").read_text())["numbers"] for tag in TAGS}
for i, t in enumerate(TAGS):  # the same estimates as make_comparison.py
    assert abs(effect[i].mean() - counted_cmp[t]["AllDiff"]) < 1e-9, t
    assert abs(value(f"X{t}Tokens") - compared[t]["AllInputChange"]) < 0.051, t
    assert abs(value(f"X{t}Usd") - compared[t]["AllBilledChange"]) < 0.051 and abs(value(f"X{t}UsdFirst") - compared[t]["AllBilledFirstChange"]) < 0.051, t
    assert value(f"X{t}FlagLow") < 0 < value(f"X{t}FlagHigh"), t  # every cluster interval of the flag's effect includes zero
    assert value(f"X{t}TokensHigh") < 0, t  # input tokens fall on every model
    assert value(f"X{t}VsCodexLow") < 0 < value(f"X{t}VsCodexHigh") and value(f"X{t}VsPiLow") < 0 < value(f"X{t}VsPiHigh"), t
assert max(TAGS, key=lambda t: value(f"X{t}OnAcc")) == "Ds" and macros["XDsOnRankLow"] == "1" and min(TAGS, key=lambda t: value(f"X{t}OnAcc")) == "Gpt"
assert macros["XGptOnRankLow"] == macros["XGptOnRankHigh"] == "5" and last_task < 0.05
assert max(v[1] for v in lead.values()) < 0.05 and min(v[2] for v in lead.values()) > 0.05
assert min(holm_case[p] for p in middle) > 0.05
assert min(gain_case.values()) > 0.05 and min(gain_task.values()) > 0.05 and set(widest) == {"Gpt", "Luna"}
assert hetero["Permutation"] < 0.05 < hetero["Wald"] and hetero["TaskMeans"] < 0.05 and min(hetero["PermutationWithout"], hetero["WaldWithout"]) > 0.05
assert [(t, pair) for t, pair, c, k in survivors] == [("Gpt", ("codex", OFF))] and survivors[0][3] > 0.05, survivors
assert {t for t in TAGS if value(f"X{t}UsdHigh") < 0} == {"Gpt", "Glm"}
assert {t for t in TAGS if not value(f"X{t}PerRightChangeLow") < 0 < value(f"X{t}PerRightChangeHigh")} == {"Qwen"}
assert max(ratios["codex"].values()) < 1 and max(ratios["pi"].values()) < 1
assert value("XDsFlagLow") <= -5.0  # the margin is not met with the cluster interval either
assert max(TAGS, key=lambda t: value(f"X{t}Flag")) == "Luna"
assert sorted(TAGS, key=lambda t: -value(f"X{t}OnAcc")) == ["Ds", "Luna", "Qwen", "Glm", "Gpt"]  # the row order of the models table
assert min(TAGS, key=lambda t: value(f"X{t}OnAccRetried")) == "Gpt" and value("XQwenOnAccRetried") > value("XLunaOnAccRetried")
assert max(TAGS, key=lambda t: value(f"X{t}TokensHigh") - value(f"X{t}TokensLow")) == "Gpt"
assert value("XLunaOnPerRightLow") < value("XQwenOnPerRight") < value("XLunaOnPerRightHigh")  # Luna and Qwen4 are not ordered on dollars per correct answer

lines = ["% Written by make_xmodel.py from outputs_errors_counted/ (accuracy) and outputs/ (dollars, tokens): do not edit."]
lines += [f"\\newcommand{{\\{name}}}{{{text}}}" for name, text in macros.items()]
(HERE / "xmodel.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"wrote {len(macros)} macros to {HERE / 'xmodel.tex'}")
for name, text in macros.items():
    print(f"  {name} = {text}")
