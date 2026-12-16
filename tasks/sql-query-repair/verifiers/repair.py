"""What every sql-query-repair verifier checks: the final reply's last <answer> block holds one read-only SELECT
query (a WITH clause may come first), with no code fence, that returns exactly the columns and the rows the report
should, as SKILL.md states, run in SQLite on each database its case is checked on. For cases 001 to 005, whose two
reports are here, those are the database the case gives, the student's three test databases for the case's seed and a
fourth with boundary data; the test databases and the rule for the expected rows are the student's
(submissions/sql-query-repair/src/plugin/datasets.py, fixtures; verifier/rules.py, _fixture_expected). The reports of
cases 006 to 010 are in reports.py."""

import json
import re
import sqlite3
import tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"

# What the agent's SQL may do: select, read columns, call functions and recurse in a CTE; nothing else.
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
# Progress-handler calls, each 1000 SQLite VM steps. A right but slow query (a subquery per customer) takes 226,000
# on a case's database, and the skill asks for no speed. A simple query that never ends is stopped in about 15 seconds,
# one that works on long text in minutes.
STEP_BUDGET = 1_000_000
MAX_ROWS = 10_000
MAX_LENGTH = 1_000  # bytes in one value or stored row: the longer the text, the longer one step can take
MAX_MEMORY = 100_000_000  # bytes SQLite may hold, its temporary tables among them: it writes no temporary files

SCHEMA = """CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, region TEXT NOT NULL);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, status TEXT NOT NULL, due_date TEXT NOT NULL);
CREATE TABLE payments (payment_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, amount_cents INTEGER NOT NULL);"""
COLUMNS = {
    "region-revenue": ["region", "total_cents"],
    "overdue-count": ["region", "overdue_orders"],
    "ballot": ["position_id", "position_name", "selected_candidate_id"],
    "job-costs": ["job_id", "tool_cost_cents", "labor_cost_cents", "total_cost_cents"],
    "delivery-fees": ["delivery_id", "delivery_fee_cents"],
    "visit-counts": ["location_id", "location_name", "visit_count"],
    "booking-conflicts": ["room_id", "booking_id_1", "booking_id_2"],
}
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
    # before, so that "before October 1" read as "on or before" is caught, and three regions more. North's open order
    # was due the year before, so it is overdue, and its one payment is of 0 cents, so North has a payment. South's
    # open orders are due the day after and the year after, and Southeast's order is cancelled: neither is overdue.
    label, customers, orders, payments = found[0]
    edge = [(o, c, s, "2026-10-01" if i == 1 else "2026-09-30" if i == 5 else d) for i, (o, c, s, d) in enumerate(orders)]
    customers = [*customers, (6, "North"), (7, "South"), (8, "Southeast")]
    edge += [(901, 6, "OPEN", "2025-12-31"), (902, 7, "OPEN", "2026-10-02"), (903, 7, "OPEN", "2027-01-15"), (904, 8, "CANCELLED", "2026-09-15")]
    found.append(("fixture-4", customers, edge, [*payments, (7, 901, 0)]))
    return found


def database(fixture):
    """The fixture as an SQLite database file's bytes."""
    _, customers, orders, payments = fixture
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.executescript(SCHEMA)
        connection.executemany("INSERT INTO customers VALUES (?, ?)", customers)
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)
        connection.executemany("INSERT INTO payments VALUES (?, ?, ?)", payments)
        connection.commit()
        return connection.serialize()


def expected_rows(report, data):
    """The student's _fixture_expected: each region and its value, for the report, added up here from the tables of
    the database file whose bytes are ``data``."""
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.deserialize(data)
        region = dict(connection.execute("SELECT customer_id, region FROM customers"))
        orders = connection.execute("SELECT order_id, customer_id, status, due_date FROM orders").fetchall()
        payments = connection.execute("SELECT order_id, amount_cents FROM payments").fetchall()
    owner = {order_id: customer for order_id, customer, _, _ in orders}
    totals = Counter()
    if report == "region-revenue":
        for order_id, cents in payments:
            totals[region[owner[order_id]]] += cents
    else:
        for _, customer, status, due in orders:
            if status == OPEN and due < DUE_BEFORE:
                totals[region[customer]] += 1
    return Counter(totals.items())


def databases(report, case, seed):
    """What the case's answer is checked on, each as (label, database file's bytes, right rows): the database the case
    gives, from its original file and never from the run's workspace, then the four test databases for ``seed``."""
    found = [("the case's own database", (FILES / case / "shop.db").read_bytes())]
    found += [(fixture[0], database(fixture)) for fixture in fixtures(seed)]
    return [(label, data, expected_rows(report, data)) for label, data in found]


def allow_reads(action, *_):
    """The authorizer: only reading statements; ATTACH, PRAGMA, every write and everything else is denied."""
    return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY


def run_query(sql, data, columns):
    """The rows (a Counter) the query returns on the database under exactly these columns, or why it gives none. The
    agent's SQL, one statement, runs on a fresh temporary copy opened read-only, under an authorizer that allows only
    reads, a budget of VM steps and limits on a value's length and on memory; extensions are never enabled."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "test.db"
        path.write_bytes(data)
        connection = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
        connection.execute(f"PRAGMA hard_heap_limit = {MAX_MEMORY}")
        connection.execute("PRAGMA temp_store = MEMORY")
        connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, MAX_LENGTH)
        connection.set_authorizer(allow_reads)
        steps = [0]

        def budget():
            steps[0] += 1
            return steps[0] > STEP_BUDGET

        connection.set_progress_handler(budget, 1000)
        try:
            cursor = connection.execute(sql.strip().removesuffix(";"))
            if cursor.description is None:
                return "there is no SQL statement in it"
            found = [d[0] for d in cursor.description]
            if found != columns:
                return f"the columns are {found}, not {columns}"
            rows = cursor.fetchmany(MAX_ROWS + 1)
            if len(rows) > MAX_ROWS:
                return f"the query returns more than {MAX_ROWS} rows"
            return Counter(tuple(row) for row in rows)
        except MemoryError:
            return f"the query needed more than {MAX_MEMORY} bytes of memory and was stopped"
        except (sqlite3.Error, UnicodeEncodeError) as error:
            if steps[0] > STEP_BUDGET:
                return f"the query ran past {STEP_BUDGET * 1000} SQLite steps and was stopped"
            return f"SQLite says: {error}"
        finally:
            connection.close()


def problem(sql, report, tests):
    """What is wrong with the query on the databases it is checked on (databases), or None."""
    for label, data, want in tests:
        rows = run_query(sql, data, COLUMNS[report])
        if isinstance(rows, str):
            return f"{rows} (on {label})"
        if rows != want:
            return f"on {label} the rows are {sorted(rows.elements(), key=repr)}, not {sorted(want.elements())}"
    return None


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, report, tests):
    """Whether the answer's query returns the right columns and rows on each of ``tests`` (databases)."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if any(line.startswith("```") for line in lines):
        return {"correct": False, "reason": "the answer holds a code fence (```), which the query must not have"}
    sql = "\n".join(lines)
    found = problem(sql, report, tests)
    if found:
        return {"correct": False, "reason": f"the query {sql!r}: {found}"}
    return {"correct": True, "reason": f"the query returns the right columns and rows on {', '.join(label for label, _, _ in tests)}"}
