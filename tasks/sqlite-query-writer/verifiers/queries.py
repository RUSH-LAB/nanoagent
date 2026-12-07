"""The shared solver and check of sqlite-query-writer: the query the message describes, written by the submission's
write_sql_query (its parameters written in as literals), and a check that runs the agent's query on the case's
database and accepts it when it returns the same rows. Queries run locked down as in sql-query-repair's run_query:
a fresh temporary copy opened read-only, an authorizer that allows only reads, a budget of VM steps, a row cap, and
extensions never enabled."""

import json
import re
import shutil
import sqlite3
import tempfile
from pathlib import Path

from write_sql_query import write_sql_query

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
# What the agent's SQL may do: select, read columns, call functions and recurse in a CTE; nothing else.
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
STEP_BUDGET = 10_000  # progress-handler calls, each 1000 SQLite VM steps
MAX_ROWS = 10_000


def literal(value) -> str:
    return "'" + value.replace("'", "''") + "'" if isinstance(value, str) else repr(value)


def expected(spec: dict) -> list[str]:
    written = write_sql_query(**spec)
    parts = written["sql"].split("?")
    sql = parts[0] + "".join(literal(value) + part for value, part in zip(written["parameters"], parts[1:]))
    return [sql]


def allow_reads(action, *_):
    """The authorizer: only reading statements; ATTACH, PRAGMA, every write and everything else is denied."""
    return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY


def run_query(case: str, sql: str):
    """The rows the query returns on the case's database, or why it gives none (a string)."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "bookstore.db"
        shutil.copyfile(FILES / case / "bookstore.db", path)
        connection = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
        connection.set_authorizer(allow_reads)
        steps = [0]

        def budget():
            steps[0] += 1
            return steps[0] > STEP_BUDGET

        connection.set_progress_handler(budget, 1000)
        try:
            rows = connection.execute(sql.strip().removesuffix(";")).fetchmany(MAX_ROWS + 1)
            if len(rows) > MAX_ROWS:
                return f"the query returns more than {MAX_ROWS} rows"
            return rows
        except sqlite3.Error as error:
            if steps[0] > STEP_BUDGET:
                return f"the query ran past {STEP_BUDGET * 1000} SQLite steps and was stopped"
            return f"SQLite says: {error}"
        finally:
            connection.close()


def rows(case: str, sql: str):
    """The rows of a query known to run (the expected one, or a mutant's)."""
    found = run_query(case, sql)
    if isinstance(found, str):
        raise ValueError(f"{sql!r}: {found}")
    return found


def answer_text(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return found[-1].strip() if found else None


def check_query(run, case: str, spec: dict, expected: list[str]) -> dict:
    sql = answer_text(run)
    if sql is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if not re.match(r"(?is)\s*(select|with)\b", sql):
        return {"correct": False, "reason": f"{sql!r} is not a SELECT query"}
    got = run_query(case, sql)
    if isinstance(got, str):
        return {"correct": False, "reason": f"{sql!r} fails on the database: {got}"}
    right = rows(case, expected[0])
    if not spec["order_by"]:
        got, right = sorted(got, key=repr), sorted(right, key=repr)
    if got != right:
        return {"correct": False, "reason": f"{sql!r} returns {len(got)} rows that differ from the {len(right)} asked for"}
    return {"correct": True, "reason": "the query returns exactly the rows asked for, in the order asked"}
