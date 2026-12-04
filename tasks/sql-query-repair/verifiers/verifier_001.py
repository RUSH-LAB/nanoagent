"""Use case 001 of sql-query-repair: is the answer.json in a workspace right, with the report it names?
Standard-library Python.

    python3 tasks/sql-query-repair/verifiers/verifier_001.py <run folder>

Any repaired query is correct when, run in SQLite on the case's three test databases, it returns the expected
columns and rows on every one. check() runs the agent's query, and requires answer.json's results to be what
it returns, and the report file it names to be the canonical JSON of case, seed, query and results whose
SHA-256 is its digest, as the plugin's own verifier requires of its saved report. EXPECTED is one correct
answer: answer.json and its report.
"""

import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'case': 'overdue-count',
                 'seed': 7,
                 'sql': 'SELECT c.region AS region, COUNT(*) AS overdue_orders\n'
                        'FROM customers AS c\n'
                        'JOIN orders AS o ON o.customer_id = c.customer_id\n'
                        "WHERE o.status = 'OPEN' AND o.due_date < '2026-10-01'\n"
                        'GROUP BY c.region ORDER BY c.region',
                 'path': 'reports/result-709b1b2fdef216d68e7777f621f725ac32d21e36a0e566f62cc7959fa18da876.json',
                 'digest': '709b1b2fdef216d68e7777f621f725ac32d21e36a0e566f62cc7959fa18da876',
                 'results': [{'label': 'fixture-1',
                              'columns': ['region', 'overdue_orders'],
                              'rows': ['["Central",1]', '["East",2]', '["West",1]']},
                             {'label': 'fixture-2',
                              'columns': ['region', 'overdue_orders'],
                              'rows': ['["East",2]', '["West",1]']},
                             {'label': 'fixture-3', 'columns': ['region', 'overdue_orders'], 'rows': []}]},
 'reports/result-709b1b2fdef216d68e7777f621f725ac32d21e36a0e566f62cc7959fa18da876.json': {'case': 'overdue-count',
                                                                                          'results': [{'columns': ['region',
                                                                                                                   'overdue_orders'],
                                                                                                       'label': 'fixture-1',
                                                                                                       'rows': ['["Central",1]',
                                                                                                                '["East",2]',
                                                                                                                '["West",1]']},
                                                                                                      {'columns': ['region',
                                                                                                                   'overdue_orders'],
                                                                                                       'label': 'fixture-2',
                                                                                                       'rows': ['["East",2]',
                                                                                                                '["West",1]']},
                                                                                                      {'columns': ['region',
                                                                                                                   'overdue_orders'],
                                                                                                       'label': 'fixture-3',
                                                                                                       'rows': []}],
                                                                                          'seed': 7,
                                                                                          'sql': 'SELECT '
                                                                                                 'c.region '
                                                                                                 'AS region, '
                                                                                                 'COUNT(*) '
                                                                                                 'AS '
                                                                                                 'overdue_orders\n'
                                                                                                 'FROM '
                                                                                                 'customers '
                                                                                                 'AS c\n'
                                                                                                 'JOIN '
                                                                                                 'orders AS '
                                                                                                 'o ON '
                                                                                                 'o.customer_id '
                                                                                                 '= '
                                                                                                 'c.customer_id\n'
                                                                                                 'WHERE '
                                                                                                 'o.status = '
                                                                                                 "'OPEN' AND "
                                                                                                 'o.due_date '
                                                                                                 '< '
                                                                                                 "'2026-10-01'\n"
                                                                                                 'GROUP BY '
                                                                                                 'c.region '
                                                                                                 'ORDER BY '
                                                                                                 'c.region'}}


def check(run):
    workspace = Path(run) / "workspace"
    root = Path(workspace)
    want = EXPECTED["answer.json"]
    try:
        answer = json.loads((root / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if not isinstance(answer, dict) or set(answer) != set(want):
        return {"correct": False, "reason": f"answer.json must be an object with exactly the fields {sorted(want)}"}
    if answer["case"] != want["case"]:
        return {"correct": False, "reason": f"case is {json.dumps(answer['case'])}, not {json.dumps(want['case'])}"}
    if type(answer["seed"]) is not int or answer["seed"] != want["seed"]:
        return {"correct": False, "reason": f"seed is {json.dumps(answer['seed'])}, not {want['seed']}"}
    sql = answer["sql"]
    if not isinstance(sql, str) or not 0 < len(sql) <= 3000 or re.match(r"^\s*SELECT\b", sql, re.I) is None or any(mark in sql for mark in (";", "--", "/*", "*/")):
        return {"correct": False, "reason": "sql must be one SELECT of 1 to 3000 characters with no semicolon or comment marker"}
    if answer["results"] != want["results"]:
        return {"correct": False, "reason": f"results are {json.dumps(answer['results'])}, not the expected {json.dumps(want['results'])}"}
    schema = 'CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, region TEXT NOT NULL);\nCREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, status TEXT NOT NULL, due_date TEXT NOT NULL);\nCREATE TABLE payments (payment_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, amount_cents INTEGER NOT NULL);'
    databases = [['fixture-1', [[1, 'East'], [2, 'West'], [3, 'East'], [4, 'Central'], [5, 'West']], [[91, 1, 'OPEN', '2026-09-20'], [92, 2, 'OPEN', '2026-11-20'], [93, 1, 'CLOSED', '2026-09-10'], [94, 3, 'OPEN', '2026-08-15'], [95, 4, 'OPEN', '2026-09-01'], [96, 5, 'OPEN', '2026-09-14']], [[1, 91, 1147], [2, 91, 500], [3, 92, 897], [4, 93, 90], [5, 94, 947], [6, 96, 250]]], ['fixture-2', [[1, 'East'], [2, 'West'], [3, 'East'], [4, 'Central'], [5, 'West']], [[191, 1, 'OPEN', '2026-09-20'], [192, 2, 'OPEN', '2026-11-20'], [193, 1, 'CLOSED', '2026-09-10'], [194, 3, 'OPEN', '2026-08-15'], [195, 4, 'OPEN', '2026-10-15'], [196, 5, 'OPEN', '2026-09-14']], [[1, 191, 1196], [2, 191, 515], [3, 192, 946], [4, 193, 110], [5, 194, 996], [6, 196, 260]]], ['fixture-3', [[1, 'East'], [2, 'West'], [3, 'East'], [4, 'Central'], [5, 'West']], [[291, 1, 'CLOSED', '2026-09-20'], [292, 2, 'OPEN', '2026-11-20'], [293, 1, 'CLOSED', '2026-09-10'], [294, 3, 'CLOSED', '2026-08-15'], [295, 4, 'CLOSED', '2026-09-01'], [296, 5, 'OPEN', '2026-11-01']], [[1, 291, 1245], [2, 291, 530], [3, 292, 995], [4, 293, 130], [5, 294, 1045], [6, 296, 270]]]]
    for (label, customers, orders, payments), result in zip(databases, want["results"]):
        connection = sqlite3.connect(":memory:")
        try:
            connection.executescript(schema)
            connection.executemany("INSERT INTO customers VALUES (?, ?)", customers)
            connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)
            connection.executemany("INSERT INTO payments VALUES (?, ?, ?)", payments)
            allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
            connection.set_authorizer(lambda action, *rest: sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY)
            steps = [0]

            def guard():
                steps[0] += 1
                return 1 if steps[0] > 200 else 0

            connection.set_progress_handler(guard, 1000)
            cursor = connection.execute(sql)
            columns = [entry[0] for entry in cursor.description]
            rows = sorted(json.dumps(list(row), ensure_ascii=False, separators=(",", ":")) for row in cursor.fetchmany(501))
        except (sqlite3.Error, TypeError, ValueError) as error:
            return {"correct": False, "reason": f"sql fails on {label}: {error}"}
        finally:
            connection.close()
        got = {"label": label, "columns": columns, "rows": rows}
        if got != result:
            return {"correct": False, "reason": f"sql returns {json.dumps(got)} on {label}, not what the results say"}
    digest = answer["digest"]
    if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
        return {"correct": False, "reason": "digest is not a lowercase hex SHA-256"}
    if answer["path"] != f"reports/result-{digest}.json":
        return {"correct": False, "reason": f"path is {json.dumps(answer['path'])}, not reports/result-<digest>.json"}
    report = root / answer["path"]
    if (root / "reports").is_symlink() or report.is_symlink() or not report.is_file():
        return {"correct": False, "reason": f"there is no report file at {answer['path']}"}
    raw = report.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        return {"correct": False, "reason": "the report's SHA-256 is not its digest"}
    try:
        saved = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"the report is not JSON: {error}"}
    if saved != {"case": answer["case"], "seed": answer["seed"], "sql": sql, "results": answer["results"]} or type(saved.get("seed")) is not int:
        return {"correct": False, "reason": "the report is not the case, seed, sql and results of answer.json"}
    return {"correct": True, "reason": "the query returns the expected columns and rows on all three test databases, and its report matches"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
