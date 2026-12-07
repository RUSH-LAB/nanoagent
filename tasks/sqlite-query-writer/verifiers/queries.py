"""The shared solver and check of sqlite-query-writer: the query the message describes, written by the submission's
write_sql_query (its parameters written in as literals), and a check that runs the agent's query on the case's
database, read-only, and accepts it when it returns the same rows."""

import json
import re
import sqlite3
from pathlib import Path

from write_sql_query import write_sql_query

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def literal(value) -> str:
    return "'" + value.replace("'", "''") + "'" if isinstance(value, str) else repr(value)


def expected(spec: dict) -> list[str]:
    written = write_sql_query(**spec)
    parts = written["sql"].split("?")
    sql = parts[0] + "".join(literal(value) + part for value, part in zip(written["parameters"], parts[1:]))
    return [sql]


def rows(case: str, sql: str):
    con = sqlite3.connect(f"file:{FILES / case / 'bookstore.db'}?mode=ro", uri=True)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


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
    try:
        got = rows(case, sql)
    except sqlite3.Error as error:
        return {"correct": False, "reason": f"{sql!r} fails on the database: {error}"}
    right = rows(case, expected[0])
    if not spec["order_by"]:
        got, right = sorted(got, key=repr), sorted(right, key=repr)
    if got != right:
        return {"correct": False, "reason": f"{sql!r} returns {len(got)} rows that differ from the {len(right)} asked for"}
    return {"correct": True, "reason": "the query returns exactly the rows asked for, in the order asked"}
