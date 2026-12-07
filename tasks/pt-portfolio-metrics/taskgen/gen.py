"""Builds tasks/pt-portfolio-metrics. Run from the worktree: python3 gen.py

Copies the student's src/plugin/rules.py unchanged and metrics.py beside it. The cases: the student's 60-day main
series as a brokerage's daily account-value export, the flat case as a money market fund's
$1.00 closes told in the message, the
two-row case told in the message, the bad-NAV case as an export with a 0.00 day, and a fund's 24 month-end values
(made here from a seeded draw, rounded to cents), for which a year has 12 periods. Then checks every plausible mistake
changes some case's answer."""

import csv
import importlib
import importlib.util
import json
import math
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/pt-portfolio-metrics"
OUT = Path.cwd() / "tasks/pt-portfolio-metrics"
spec = importlib.util.spec_from_file_location("student_data", SUB / "src/plugin/data.py")
student = importlib.util.module_from_spec(spec)
spec.loader.exec_module(student)
DATA = student.CASES

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "src/plugin/rules.py", OUT / "verifiers/rules.py")
shutil.copy(HERE / "metrics.py", OUT / "verifiers/metrics.py")
sys.path.insert(0, str(OUT / "verifiers"))

rng = random.Random(7)
monthly, value = [], 50000.0
for k in range(24):
    year, month = 2023 + (k + 1) // 12, (k + 1) % 12 + 1
    day = [31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    if k:
        value *= 1 + rng.gauss(0.006, 0.04)
    monthly.append((f"{year}-{month:02d}-{day:02d}", round(value, 2)))

CASES = {
    "001": {"file": ("account_history.csv", "Account Value", [(r["date"], f"${r['nav']:,.2f}") for r in DATA["main"]["series"]]),
            "rf": 0.02, "periods": 252,
            "series": 'read_csv("001", "account_history.csv", "Account Value")',
            "prompt": "I downloaded my account history from my broker, it's attached. Can you work out how my portfolio "
                      "has done over this stretch? Cumulative return, annualized volatility, Sharpe ratio and max "
                      "drawdown. Use 2% for the risk-free rate."},
    "002": {"rf": 0.0, "periods": 252,
            "series": repr([{"date": r["date"], "nav": r["nav"] / 100} for r in DATA["flat"]["series"]]),
            "prompt": "The money market fund I park cash in closed at $1.00 a share on January 2nd, 3rd, 6th and 7th, "
                      "the first four trading days of the year. For a spreadsheet I'm filling in for every holding, "
                      "what are its cumulative return, annualized volatility, Sharpe ratio and max drawdown? Take the "
                      "risk-free rate as zero."},
    "003": {"rf": 0.02, "periods": 252,
            "series": '[{"date": "2025-01-02", "nav": 10000.0}, {"date": "2025-01-03", "nav": 10500.0}]',
            "prompt": "I only opened my trading account this week. It was worth $10,000 at the close on January 2nd "
                    "and $10,500 at the close on the 3rd. What are my cumulative return, annualized volatility, "
                    "Sharpe ratio and max drawdown so far, with a 2% risk-free rate?"},
    "004": {"file": ("account_history.csv", "Account Value", [(r["date"], f"${r['nav'] * 100:,.2f}") for r in DATA["bad-nav"]["series"]]),
            "rf": 0.02, "periods": 252,
            "series": 'read_csv("004", "account_history.csv", "Account Value")',
            "prompt": "Quick one: attached is my account value export for the first days of January. What are the "
                      "cumulative return, annualized volatility, Sharpe ratio and max drawdown? 2% risk-free."},
    "005": {"file": ("fund_values.csv", "Value", [(d, f"{v:.2f}") for d, v in monthly]),
            "rf": 0.04, "periods": 12,
            "series": 'read_csv("005", "fund_values.csv", "Value")',
            "prompt": "I keep the month-end values from my advisor's monthly statements in a spreadsheet, two years "
                      "of them so far, attached. How has it performed? I'd like the cumulative "
                      "return, annualized volatility, Sharpe ratio and max drawdown, with the risk-free rate at 4%."},
}
VERIFIER = '''"""Use case {n} of pt-portfolio-metrics."""

from metrics import check as check_answer
from metrics import read_csv, solve  # noqa: F401

# The risk-free rate the message gives, and the series' periods in a year ({freq}).
EXPECTED, VALUES = solve({series}, {rf}, {periods})


def check(run):
    return check_answer(run, EXPECTED, VALUES)
'''

for n, case in CASES.items():
    files = {}
    if "file" in case:
        name, column, rows = case["file"]
        folder = OUT / "use-cases/files" / n
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / name, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["Date", column])
            writer.writerows(rows)
        files[name] = f"use-cases/files/{n}/{name}"
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, series=case["series"], rf=case["rf"], periods=case["periods"],
        freq="monthly" if case["periods"] == 12 else "trading days"), encoding="utf-8")
    (OUT / "use-cases").mkdir(exist_ok=True)
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": case["prompt"], "verifier": f"verifiers/verifier_{n}.py", **({"files": files} if files else {})},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)

# The student's own answer key on its cases agrees.
import metrics  # noqa: E402
import rules  # noqa: E402

for n, name in (("001", "main"), ("002", "flat"), ("004", "bad-nav")):
    got = importlib.import_module(f"verifier_{n}").VALUES
    want = rules.expected(DATA[name])
    assert all(abs(got[f] - want[f]) < 1e-9 if want[f] is not None else got[f] is None for f in got), n


# The plausible mistakes; each must change some case's answer.
def wrong_metrics(series, rf, periods, population=False, no_rf=False, periods_as=None, geometric=False,
                  zero_for_undefined=False, ignore_invalid=False):
    navs = [row["nav"] for row in series]
    if not ignore_invalid and not rules.is_valid({"series": series, "risk_free_annual": rf, "periods_per_year": periods}):
        return None
    navs = [v for v in navs if v > 0]
    periods = periods_as or periods
    rets = [navs[i] / navs[i - 1] - 1 for i in range(1, len(navs))]
    peak, worst = navs[0], 0.0
    for v in navs:
        peak = max(peak, v)
        worst = min(worst, v / peak - 1)
    vol = sharpe = None
    if len(rets) >= 2 or (zero_for_undefined and rets):
        mean = sum(rets) / len(rets)
        div = len(rets) if population or len(rets) < 2 else len(rets) - 1
        std = math.sqrt(sum((r - mean) ** 2 for r in rets) / div)
        vol = std * math.sqrt(periods)
        yearly = (1 + mean) ** periods - 1 if geometric else mean * periods
        sharpe = (yearly - (0 if no_rf else rf)) / vol if vol > 1e-12 else (0.0 if zero_for_undefined else None)
    return {"cumulative_return": navs[-1] / navs[0] - 1, "annualized_volatility": vol, "sharpe_ratio": sharpe,
            "max_drawdown": worst}


def caught_by(**mistake):
    caught = []
    for n, case in CASES.items():
        verifier = importlib.import_module(f"verifier_{n}")
        series = eval(case["series"], {"read_csv": metrics.read_csv})
        got = wrong_metrics(series, case["rf"], case["periods"], **mistake)
        if got is None:
            same = not verifier.VALUES
        else:
            lines = [f"{metrics.LABELS[f]}: {'n/a' if v is None else f'{v:.4f}'}" for f, v in got.items()]
            same = bool(verifier.VALUES) and all(metrics.right(line, metrics.LABELS[f], verifier.VALUES[f])
                                                 for line, f in zip(lines, metrics.LABELS))
        if not same:
            caught.append(n)
    return caught


MISTAKES = {"population standard deviation": {"population": True}, "the risk-free rate left out": {"no_rf": True},
            "252 periods a year for monthly values": {"periods_as": 252},
            "the mean return compounded over a year": {"geometric": True},
            "0 for an undefined volatility or Sharpe ratio": {"zero_for_undefined": True},
            "a value of 0 skipped instead of the series being invalid": {"ignore_invalid": True}}
for mistake, change in MISTAKES.items():
    caught = caught_by(**change)
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
