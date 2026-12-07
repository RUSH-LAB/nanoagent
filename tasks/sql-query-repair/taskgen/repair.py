"""What every sql-query-repair verifier checks: the final reply's last <answer> block holds one SELECT query that,
run in SQLite on the student's three test databases for the case's seed and a fourth with boundary dates, returns exactly the columns and the
rows the report should, as SKILL.md states. The databases and the expected rows are the student's
(submissions/sql-query-repair/src/plugin/datasets.py, fixtures; verifier/rules.py, _fixture_expected)."""

import json
import re
import sqlite3
import tempfile
from collections import Counter
from pathlib import Path

# What the agent's SQL may do: select, read columns, call functions and recurse in a CTE; nothing else.
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
STEP_BUDGET = 10_000  # progress-handler calls, each 1000 SQLite VM steps
MAX_ROWS = 10_000

SCHEMA = """CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, region TEXT NOT NULL);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, status TEXT NOT NULL, due_date TEXT NOT NULL);
CREATE TABLE payments (payment_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, amount_cents INTEGER NOT NULL);"""
COLUMNS = {"region-revenue": ["region", "total_cents"], "overdue-count": ["region", "overdue_orders"]}
# The overdue report's terms, as its prompts state them: open orders due before October 1, 2026.
OPEN = "OPEN"
DUE_BEFORE = "2026-10-01"


def solution(report):
    """The right query's lines, built from the report the prompt describes: its measure per customer region, over
    inner joins so that only regions that have some appear, each payment joined to its own order once."""
    region, value = COLUMNS[report]
    joins = ["JOIN orders AS o ON o.customer_id = c.customer_id"]
    if report == "region-revenue":
        measure, where = "SUM(p.amount_cents)", []
        joins.append("JOIN payments AS p ON p.order_id = o.order_id")
    else:
        measure, where = "COUNT(*)", [f"WHERE o.status = '{OPEN}' AND o.due_date < '{DUE_BEFORE}'"]
    return [f"SELECT c.{region} AS {region}, {measure} AS {value}", "FROM customers AS c", *joins, *where,
            f"GROUP BY c.{region} ORDER BY c.{region}"]


def fixtures(seed):
    """The student's three test databases for ``seed`` and the boundary one: (label, customers, orders, payments) as row tuples."""
    found = []
    for index in range(3):
        off = index * 100 + ((seed * 37) % 25) * 10
        customers = [(1, "East"), (2, "West"), (3, "East"), (4, "Central"), (5, "West")]
        orders = [
            (off + 1, 1, "CLOSED" if index == 2 else "OPEN", "2026-09-20"),
            (off + 2, 2, "OPEN", "2026-11-20"),
            (off + 3, 1, "CLOSED", "2026-09-10"),
            (off + 4, 3, "CLOSED" if index == 2 else "OPEN", "2026-08-15"),
            (off + 5, 4, "CLOSED" if index == 2 else "OPEN", "2026-10-15" if index == 1 else "2026-09-01"),
            (off + 6, 5, "OPEN", "2026-11-01" if index == 2 else "2026-09-14"),
        ]
        n = ((seed * (index + 3)) % 71) * 7
        payments = [(1, off + 1, 1000 + n), (2, off + 1, 500 + index * 15), (3, off + 2, 750 + n),
                    (4, off + 3, 90 + index * 20), (5, off + 4, 800 + n), (6, off + 6, 250 + index * 10)]
        found.append((f"fixture-{index + 1}", customers, orders, payments))
    # A fourth database, added here: the first with one open order due exactly on 2026-10-01 and one the day
    # before, so that "before October 1" read as "on or before" is caught.
    label, customers, orders, payments = found[0]
    edge = [(o, c, s, "2026-10-01" if i == 1 else "2026-09-30" if i == 5 else d) for i, (o, c, s, d) in enumerate(orders)]
    found.append(("fixture-4", customers, edge, payments))
    return found


def database(fixture, path=":memory:"):
    _, customers, orders, payments = fixture
    connection = sqlite3.connect(path)
    connection.executescript(SCHEMA)
    connection.executemany("INSERT INTO customers VALUES (?, ?)", customers)
    connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)
    connection.executemany("INSERT INTO payments VALUES (?, ?, ?)", payments)
    connection.commit()
    return connection


def expected_rows(report, fixture):
    """The student's _fixture_expected: each region and its value, for the report."""
    _, customers, orders, payments = fixture
    region = dict(customers)
    owner = {order_id: customer for order_id, customer, _, _ in orders}
    totals = Counter()
    if report == "region-revenue":
        for _, order_id, cents in payments:
            totals[region[owner[order_id]]] += cents
    else:
        for _, customer, status, due in orders:
            if status == OPEN and due < DUE_BEFORE:
                totals[region[customer]] += 1
    return Counter(totals.items())


def allow_reads(action, *_):
    """The authorizer: only reading statements; ATTACH, PRAGMA, every write and everything else is denied."""
    return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY


def run_query(sql, fixture):
    """(columns, Counter of rows) the query returns on the fixture, or why it gives none. The agent's SQL runs on a
    fresh temporary copy opened read-only, under an authorizer that allows only reads and a budget of VM steps;
    extensions are never enabled."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "test.db"
        database(fixture, str(path)).close()
        connection = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
        connection.set_authorizer(allow_reads)
        steps = [0]

        def budget():
            steps[0] += 1
            return steps[0] > STEP_BUDGET

        connection.set_progress_handler(budget, 1000)
        try:
            cursor = connection.execute(sql.strip().removesuffix(";"))
            rows = cursor.fetchmany(MAX_ROWS + 1)
            if len(rows) > MAX_ROWS:
                return f"the query returns more than {MAX_ROWS} rows"
            return [d[0] for d in cursor.description], Counter(tuple(row) for row in rows)
        except sqlite3.Error as error:
            if steps[0] > STEP_BUDGET:
                return f"the query ran past {STEP_BUDGET * 1000} SQLite steps and was stopped"
            return f"SQLite says: {error}"
        finally:
            connection.close()


def problem(sql, report, seed):
    """What is wrong with the query on the test databases, or None."""
    if not re.match(r"\s*SELECT\b", sql, re.I):
        return "the query is not a SELECT statement"
    for fixture in fixtures(seed):
        got = run_query(sql, fixture)
        if isinstance(got, str):
            return f"{got} (on {fixture[0]})"
        columns, rows = got
        if columns != COLUMNS[report]:
            return f"on {fixture[0]} the columns are {columns}, not {COLUMNS[report]}"
        want = expected_rows(report, fixture)
        if rows != want:
            return f"on {fixture[0]} the rows are {sorted(rows.elements())}, not {sorted(want.elements())}"
    return None


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, report, seed):
    """Whether the answer's query returns the right columns and rows on all four test databases."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    sql = "\n".join(line for line in lines if not line.startswith("```"))
    found = problem(sql, report, seed)
    if found:
        return {"correct": False, "reason": f"the query {sql!r}: {found}"}
    return {"correct": True, "reason": "the query returns the right columns and rows on all four test databases"}
