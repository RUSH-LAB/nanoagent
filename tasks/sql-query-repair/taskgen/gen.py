"""Writes tasks/sql-query-repair: python3 gen.py <repo>. Each case is one of the student's two reports with a broken
query (the student's own bug, or another real one) saved as the person's .sql file, and a copy of the shop's
database saved as shop.db: a few dozen customers in four regions, their orders and payments, with the South region
newly opened (open orders due later, nothing paid yet). The verifier runs the agent's query on the student's three
test databases and a boundary one for the case's seed (repair.py), and EXPECTED is the right query built from the
report's terms (repair.solution). Checks that each broken query is wrong on shop.db and the built query is right."""

import json
import random
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = REPO / "tasks/sql-query-repair"
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(REPO / "submissions/sql-query-repair/src")]
from plugin.datasets import CASES as STUDENT  # noqa: E402

CASES = json.loads((HERE / "cases.json").read_text())

VERIFIER = '''"""Verifier for sql-query-repair case {n}: the {report} report, checked on the student's three test databases and the boundary one for
seed {seed} (repair.py)."""

from repair import check_answer, solution

REPORT = "{report}"
SEED = {seed}
EXPECTED = solution(REPORT)  # one right query, built from the report's terms


def check(run):
    return check_answer(run, REPORT, SEED)
'''

shutil.copy(HERE / "repair.py", OUT / "verifiers/repair.py")
sys.path.insert(0, str(OUT / "verifiers"))
import repair  # noqa: E402


def shop(case):
    """("shop.db", customers, orders, payments) of a shop's database copy, drawn from the case's number."""
    draws = random.Random(f"sql-query-repair:{case}")
    customers = [(number, draws.choices(["East", "West", "Central"], [5, 4, 3])[0]) for number in range(1, 43)]
    customers += [(number, "South") for number in range(43, 49)]
    orders, payments = [], []
    start = date(2026, 6, 1)
    for customer, region in customers:
        for _ in range(draws.randint(1, 3) if region == "South" else draws.randint(0, 6)):
            if region == "South":
                status, due = "OPEN", start + timedelta(days=draws.randint(140, 190))
            else:
                due = start + timedelta(days=draws.randint(0, 190))
                status = "CLOSED" if due < date(2026, 9, 1) or draws.random() < 0.4 else "OPEN"
            orders.append([customer, status, due.isoformat()])
    draws.shuffle(orders)  # orders are numbered in the order they were placed, not by customer
    orders = [(number, *order) for number, order in enumerate(orders, 1)]
    for number, customer, status, _ in orders:
        if dict(customers)[customer] == "South":
            continue
        total = draws.randint(18, 260) * 100 + draws.choice([0, 0, 50, 99])
        if status == "CLOSED":
            parts = [total] if draws.random() < 0.8 else [total // 2, total - total // 2]
        else:
            parts = [total // 4] if draws.random() < 0.3 else []
        payments.extend((number, cents) for cents in parts)
    payments = [(number, order, cents) for number, (order, cents) in enumerate(payments, 1)]
    return "shop.db", customers, orders, payments


for n, spec in CASES.items():
    report, seed = spec["report"], spec["seed"]
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    copy = shop(n)
    repair.database(copy, str(folder / "shop.db")).close()
    broken = spec.get("broken", STUDENT[report]["broken_query"])
    (folder / spec["sql_file"]).write_text(broken + "\n", encoding="utf-8")
    solution = repair.solution(report)
    assert repair.problem("\n".join(solution), report, seed) is None, n
    right = repair.expected_rows(report, copy)
    assert repair.run_query("\n".join(solution), copy)[1] == right, n
    wrong_here = repair.run_query(broken, copy)
    assert isinstance(wrong_here, str) or wrong_here[1] != right, n
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
            "files": {"shop.db": f"use-cases/files/{n}/shop.db", spec["sql_file"]: f"use-cases/files/{n}/{spec['sql_file']}"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, report=report, seed=seed), encoding="utf-8")
    print(n, report, len(copy[1]), "customers", len(copy[2]), "orders", len(copy[3]), "payments | broken gives",
          wrong_here if isinstance(wrong_here, str) else sorted(wrong_here[1].elements()), "| right", sorted(right.elements()))
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
