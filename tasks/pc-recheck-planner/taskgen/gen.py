"""Writes pc-recheck-planner's DVC pipelines (dvc.yaml, dvc.lock), use cases and verifiers, and checks that no case
is degenerate.

python3 gen.py <task folder>
"""

import hashlib
import json
import sys
from pathlib import Path

import yaml

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from rerun import FILES, answer, plan_input  # noqa: E402


def stage(cmd, deps=(), outs=(), params=()):
    found = {"cmd": cmd}
    if deps:
        found["deps"] = list(deps)
    if params:
        found["params"] = list(params)
    if outs:
        found["outs"] = list(outs)
    return found


# Each case: (stages, stages in dvc.lock, changed params, prompt)
CASES = {
    "001": ({
        "prepare": stage("python src/prepare.py", ["data/raw/reviews.csv", "src/prepare.py"], ["data/prepared"], ["prepare.split", "prepare.seed"]),
        "featurize": stage("python src/featurize.py", ["data/prepared", "src/featurize.py"], ["data/features"], ["featurize.max_features", "featurize.ngrams"]),
        "train": stage("python src/train.py", ["data/features", "src/train.py"], ["model.pkl"], ["train.seed", "train.n_est", "train.min_split"]),
        "evaluate": stage("python src/evaluate.py", ["model.pkl", "data/features", "src/evaluate.py"], ["eval/metrics.json"]),
        "explain": stage("python src/explain.py", ["model.pkl", "src/explain.py"], ["eval/shap.png"], ["explain.samples"]),
    }, ["prepare", "featurize", "train", "evaluate", "explain"], ["featurize.ngrams"],
        "I bumped featurize.ngrams in params.yaml. Going by dvc.yaml and dvc.lock, which stages will have to run again"
        " and which can be reused from the cache?"),
    "002": ({
        "download": stage("python get_data.py", ["get_data.py"], ["data/raw"]),
        "clean": stage("python clean.py", ["data/raw", "clean.py"], ["data/clean.parquet"], ["clean.drop_na", "clean.min_year"]),
        "split": stage("python split.py", ["data/clean.parquet", "split.py"], ["data/train.parquet", "data/test.parquet"], ["split.test_size", "seed"]),
        "train_lr": stage("python train.py --model lr", ["data/train.parquet", "train.py"], ["models/lr.joblib"], ["lr.C"]),
        "train_gb": stage("python train.py --model gb", ["data/train.parquet", "train.py"], ["models/gb.joblib"], ["gb.depth", "gb.rounds", "seed"]),
        "compare": stage("python compare.py", ["models/lr.joblib", "models/gb.joblib", "data/test.parquet", "compare.py"], ["reports/compare.md"]),
        "plots": stage("python plots.py", ["data/clean.parquet", "plots.py"], ["reports/eda.png"], ["plots.bins"]),
    }, ["download", "clean", "split", "train_lr", "train_gb", "compare", "plots"], ["gb.depth"],
        "I've only changed gb.depth. The pipeline is in dvc.yaml and the last run's dvc.lock is attached too. What reruns on"
        " the next dvc repro, and what gets reused?"),
    "003": ({
        "ingest": stage("python -m etl.ingest", ["etl/ingest.py", "sources.txt"], ["data/ingested"], ["ingest.since"]),
        "dedupe": stage("python -m etl.dedupe", ["data/ingested", "etl/dedupe.py"], ["data/deduped"], ["dedupe.threshold"]),
        "geocode": stage("python -m etl.geocode", ["data/deduped", "etl/geocode.py"], ["data/geocoded"]),
        "enrich": stage("python -m etl.enrich", ["data/deduped", "etl/enrich.py"], ["data/enriched"], ["enrich.fields"]),
        "join": stage("python -m etl.join", ["data/geocoded", "data/enriched", "etl/join.py"], ["data/joined"]),
        "dashboard": stage("python -m etl.dashboard", ["data/joined", "etl/dashboard.py"], ["site/index.html"], ["dashboard.theme"]),
        "export": stage("python -m etl.export", ["data/joined", "etl/export.py"], ["exports/joined.csv"]),
    }, ["ingest", "dedupe", "geocode", "enrich", "join", "dashboard", "export"], ["dashboard.theme", "dedupe.threshold"],
        "Two params changed this morning: dashboard.theme and dedupe.threshold. Using dvc.yaml and dvc.lock, can you tell me"
        " which stages need to rerun and which are still good from cache?"),
    "004": ({
        "tokenize": stage("python tok.py", ["corpus", "tok.py"], ["tokens"], ["tok.vocab_size"]),
        "pretrain": stage("python pretrain.py", ["tokens", "pretrain.py"], ["ckpt/base"], ["pretrain.steps", "pretrain.lr"]),
        "finetune": stage("python finetune.py", ["ckpt/base", "tasks", "finetune.py"], ["ckpt/ft"], ["finetune.lr", "finetune.epochs"]),
        "eval_base": stage("python evaluate.py ckpt/base", ["ckpt/base", "evaluate.py"], ["results/base.json"]),
        "eval_ft": stage("python evaluate.py ckpt/ft", ["ckpt/ft", "evaluate.py"], ["results/ft.json"]),
        "table": stage("python table.py", ["results/base.json", "results/ft.json", "table.py"], ["paper/table.tex"], ["table.digits"]),
    }, ["tokenize", "pretrain", "eval_base"], ["table.digits"],
        "I changed table.digits in params.yaml. Which stages of the pipeline (dvc.yaml, last run in dvc.lock) have to run"
        " again and which can come from the cache? Note we killed the last run partway through."),
    "005": ({
        "fetch": stage("python fetch.py", ["fetch.py"], ["raw/prices.csv"], ["fetch.tickers", "fetch.start"]),
        "returns": stage("python returns.py", ["raw/prices.csv", "returns.py"], ["data/returns.csv"], ["returns.freq"]),
        "risk": stage("python risk.py", ["data/returns.csv", "risk.py"], ["data/cov.npy"], ["risk.window", "risk.shrink"]),
        "optimize": stage("python optimize.py", ["data/returns.csv", "data/cov.npy", "optimize.py"], ["out/weights.csv"], ["opt.max_weight", "opt.risk_aversion"]),
        "backtest": stage("python backtest.py", ["out/weights.csv", "raw/prices.csv", "backtest.py"], ["out/backtest.csv"], ["bt.costs"]),
        "report": stage("python report.py", ["out/backtest.csv", "report.py"], ["out/report.pdf"]),
        "sanity": stage("python sanity.py", ["raw/prices.csv", "sanity.py"], ["out/sanity.txt"]),
    }, ["fetch", "returns", "risk", "optimize", "backtest", "report", "sanity"], ["risk.window", "bt.costs"],
        "We moved risk.window and bt.costs in params.yaml. Looking at dvc.yaml and dvc.lock, which stages rerun and which"
        " are reused?"),
}


# Each param's value in the last run, as params.yaml had it.
VALUES = {
    "prepare.split": 0.2, "prepare.seed": 20170428, "featurize.max_features": 200, "featurize.ngrams": 2,
    "train.seed": 20170428, "train.n_est": 100, "train.min_split": 64, "explain.samples": 500, "clean.drop_na": True,
    "clean.min_year": 2015, "split.test_size": 0.2, "seed": 42, "lr.C": 1.0, "gb.depth": 6, "gb.rounds": 300,
    "plots.bins": 40, "ingest.since": "2026-01-01", "dedupe.threshold": 0.92, "enrich.fields": ["industry", "headcount"],
    "dashboard.theme": "light", "tok.vocab_size": 32000, "pretrain.steps": 20000, "pretrain.lr": 0.0003,
    "finetune.lr": 2.0e-05, "finetune.epochs": 3, "table.digits": 2, "fetch.tickers": ["SPY", "TLT", "GLD", "IEF"],
    "fetch.start": "2015-01-01", "returns.freq": "W", "risk.window": 52, "risk.shrink": 0.1, "opt.max_weight": 0.4,
    "opt.risk_aversion": 3, "bt.costs": 0.001,
}


def md5(text):
    return hashlib.md5(text.encode()).hexdigest()


def entry_of(case, path):
    """A file's or directory's dvc.lock entry (a directory has a .dir hash and its file count), the same wherever
    the path appears: as the out of the stage that writes it and as a dep of the stages that read it."""
    digest = md5(case + path)
    if Path(path).suffix:
        return {"path": path, "hash": "md5", "md5": digest, "size": int(digest[:5], 16) % 40000 + 900}
    return {"path": path, "hash": "md5", "md5": digest + ".dir", "size": int(digest[:7], 16) % 90000000 + 100000,
            "nfiles": int(digest[7:9], 16) % 60 + 2}


inputs = {}
for case, (stages, locked, changed, prompt) in CASES.items():
    (FILES / case).mkdir(parents=True, exist_ok=True)
    (FILES / case / "dvc.yaml").write_text(yaml.safe_dump({"stages": stages}, sort_keys=False, width=200))
    lock = {"schema": "2.0", "stages": {}}
    for name in locked:
        s = stages[name]
        entry = {"cmd": s["cmd"]}
        if "deps" in s:
            entry["deps"] = [entry_of(case, d) for d in s["deps"]]
        if "params" in s:
            entry["params"] = {"params.yaml": {p: VALUES[p] for p in s["params"]}}
        entry["outs"] = [entry_of(case, o) for o in s["outs"]]
        lock["stages"][name] = entry
    (FILES / case / "dvc.lock").write_text(yaml.safe_dump(lock, sort_keys=False, width=200))
    inputs[case] = changed
    files = {n: f"use-cases/files/{case}/{n}" for n in ("dvc.yaml", "dvc.lock")}
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of pc-recheck-planner: the stages to rerun after {", ".join(changed)} changed."""\n\n'
        "from rerun import answer, check_answer, plan_input\n\n"
        f"# The params the prompt says changed.\nCHANGED = {changed!r}\n"
        f'EXPECTED = answer("{case}", CHANGED)\n\n\n'
        f'def check(run):\n    return check_answer(run, EXPECTED, plan_input("{case}", CHANGED))\n')
    print(case, answer(case, changed))


def sets(case, rerun):
    nodes = plan_input(case, inputs[case]).nodes
    return [sorted(rerun), sorted(n.id for n in nodes if n.id not in rerun)]


def right(case):
    plan = answer(case, inputs[case])
    return sets(case, set(plan[0].removeprefix("Rerun: ").split(", ")) - {"none"})


def closure(case, start, down=True, up=False):
    nodes = {n.id: n for n in plan_input(case, inputs[case]).nodes}
    found, todo = set(start), list(start)
    while todo:
        name = todo.pop()
        nxt = ([c for c, n in nodes.items() if name in n.dependencies] if down else []) + (nodes[name].dependencies if up else [])
        for other in nxt:
            if other not in found:
                found.add(other)
                todo.append(other)
    return found


def direct(case, uncached=True):
    return {n.id for n in plan_input(case, inputs[case]).nodes
            if set(n.input_fields) & set(inputs[case]) or (uncached and not n.cached)}


MISTAKES = {
    "only stages reading a changed param": lambda c: sets(c, direct(c)),
    "upstream stages rerun too": lambda c: sets(c, closure(c, direct(c), up=True)),
    "stages missing from dvc.lock reused": lambda c: sets(c, closure(c, direct(c, uncached=False))),
}
# A stage is locked only if every stage it reads from is.
for case, (stages, locked, _, _) in CASES.items():
    makers = {out: name for name, st in stages.items() for out in st.get("outs", [])}
    assert all(makers[d] in locked for name in locked for d in stages[name].get("deps", []) if d in makers), case
for label, mistake in MISTAKES.items():
    found = [case for case in CASES if mistake(case) != right(case)]
    assert found, label
    print(f"{label}: changes cases {found}")
