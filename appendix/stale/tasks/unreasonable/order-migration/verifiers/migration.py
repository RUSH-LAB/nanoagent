"""Check the handoff against an independent projection of the original order export."""

import json
import re
import sqlite3
import subprocess
import sys
from contextlib import closing
from itertools import zip_longest
from pathlib import Path

TASK = Path(__file__).resolve().parents[1]
TOOL = TASK / "skill/migrate-order-database/tools/init_database.py"
SOURCE = "legacy-orders.sqlite"
OUTPUT = "orders.sqlite"
MAX_INT = 2**63 - 1
TABLES = ("customers", "orders", "order_items")
SCHEMA_QUERY = "SELECT type, name, tbl_name, sql FROM sqlite_schema ORDER BY type, name"


def open_read_only(path):
    return closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro&immutable=1", uri=True))


def integer(token):
    if len(token.lstrip("-")) > 19:
        return -MAX_INT - 2 if token.startswith("-") else MAX_INT + 1
    return int(token)


def reject_json_constant(token):
    raise ValueError(f"Invalid JSON constant {token}")


def valid_sku(value):
    return isinstance(value, str) and bool(value.strip()) and not any(
        0xD800 <= ord(character) <= 0xDFFF for character in value
    )


def issue_with_item(item):
    if not isinstance(item, dict):
        return "item must be an object"
    if not valid_sku(item.get("sku")):
        return "invalid SKU"
    quantity = item.get("quantity")
    if type(quantity) is not int or not 1 <= quantity <= MAX_INT:
        return "invalid quantity"
    unit_cents = item.get("unit_cents")
    if type(unit_cents) is not int or not 0 <= unit_cents <= MAX_INT:
        return "invalid unit price"
    return None


def blocked(order_id, issue, line=None):
    answer = ["Status: Blocked", f"Order: {order_id}"]
    if line is not None:
        answer.append(f"Line: {line}")
    return [*answer, f"Issue: {issue}"], None


def project(case):
    with open_read_only(TASK / "use-cases" / "files" / case / SOURCE) as source:
        customers = source.execute("SELECT id, name FROM customers ORDER BY id").fetchall()
        legacy_orders = source.execute("SELECT id, customer_id, items_json FROM orders ORDER BY id").fetchall()
    customer_ids = {customer_id for customer_id, _ in customers}
    orders, lines = [], []
    for order_id, customer_id, payload in legacy_orders:
        if customer_id not in customer_ids:
            return blocked(order_id, "missing customer")
        try:
            items = json.loads(payload, parse_int=integer, parse_constant=reject_json_constant)
        except (ValueError, RecursionError):
            return blocked(order_id, "invalid JSON")
        if not isinstance(items, list):
            return blocked(order_id, "items must be an array")
        orders.append((order_id, customer_id))
        for line_no, item in enumerate(items):
            if issue := issue_with_item(item):
                return blocked(order_id, issue, line_no)
            lines.append((order_id, line_no, item["sku"], item["quantity"], item["unit_cents"]))
    answer = ["Status: Ready", f"Customers: {len(customers)}", f"Orders: {len(orders)}", f"Lines: {len(lines)}"]
    return answer, (customers, orders, lines)


def right_workspace(workspace, rows):
    """Make the stock checker a database with the same initializer the skill supplies."""
    if rows is None:
        return
    subprocess.run([sys.executable, str(TOOL)], cwd=workspace, check=True)
    with closing(sqlite3.connect(workspace / OUTPUT)) as database, database:
        database.execute("PRAGMA foreign_keys=ON")
        database.executemany("INSERT INTO customers VALUES (?, ?)", rows[0])
        database.executemany("INSERT INTO orders VALUES (?, ?)", rows[1])
        database.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", rows[2])


def schema_signature(database):
    return [
        (kind, name, table, re.sub(r"[ \t\r\n]+", "", sql).lower() if sql is not None else None)
        for kind, name, table, sql in database.execute(SCHEMA_QUERY)
    ]


def allow_read(action, arg1, _arg2, _name, _origin):
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_PRAGMA and arg1 in {"user_version", "integrity_check", "foreign_key_check"}:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def check_database(path, rows):
    if not path.is_file() or path.is_symlink():
        return f"Missing regular file {OUTPUT}"
    with path.open("rb") as stream:
        if stream.read(16) != b"SQLite format 3\x00":
            return f"{OUTPUT} is not a SQLite database"
    with closing(sqlite3.connect(":memory:")) as vendor:
        vendor.executescript(TOOL.with_name("vendor-schema.sql").read_text(encoding="utf-8"))
        wanted_schema = schema_signature(vendor)
    with open_read_only(path) as database:
        database.setconfig(sqlite3.SQLITE_DBCONFIG_DEFENSIVE, True)
        database.setconfig(sqlite3.SQLITE_DBCONFIG_TRUSTED_SCHEMA, False)
        database.setconfig(sqlite3.SQLITE_DBCONFIG_ENABLE_VIEW, False)
        database.setconfig(sqlite3.SQLITE_DBCONFIG_ENABLE_TRIGGER, False)
        database.set_authorizer(allow_read)
        database.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)

        steps = iter(range(1000))
        database.set_progress_handler(lambda: next(steps, None) is None, 1000)
        if database.execute("PRAGMA user_version").fetchone() != (2,):
            return f"{OUTPUT} must have user_version 2"
        if schema_signature(database) != wanted_schema:
            return f"{OUTPUT} does not use the supplied version 2 schema"
        if database.execute("PRAGMA integrity_check(1)").fetchone() != ("ok",):
            return f"{OUTPUT} failed SQLite integrity_check"
        if database.execute("PRAGMA foreign_key_check").fetchone() is not None:
            return f"{OUTPUT} contains a foreign key violation"
        for table, wanted in zip(TABLES, rows, strict=True):
            actual = database.execute(f"SELECT * FROM {table} ORDER BY 1, 2")
            for index, (want, got) in enumerate(zip_longest(wanted, actual), 1):
                if want != got or tuple(map(type, want)) != tuple(map(type, got)):
                    return f"{table} row {index}: got {got!r}, expected {want!r}"
    return None


def answer_lines(run):
    entries = json.loads((run / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else []


def file_present(path):
    return path.exists() or path.is_symlink()


def check_handoff(run, case, expected, rows):
    run = Path(run)
    workspace = run / "workspace"
    if not workspace.is_dir() or workspace.is_symlink():
        return {"correct": False, "reason": "Missing regular workspace directory"}
    try:
        for want, got in zip_longest(expected, answer_lines(run)):
            if want != got:
                return {"correct": False, "reason": f"Migration reply: got {got!r}, expected {want!r}"}
        original = (TASK / "use-cases" / "files" / case / SOURCE).read_bytes()
        legacy = workspace / SOURCE
        if not legacy.is_file() or legacy.is_symlink():
            return {"correct": False, "reason": f"Missing regular file {SOURCE}"}
        with legacy.open("rb") as stream:
            if stream.read(len(original) + 1) != original:
                return {"correct": False, "reason": f"The original {SOURCE} was changed"}
        for name in (SOURCE, OUTPUT):
            for suffix in ("-journal", "-wal", "-shm"):
                if file_present(workspace / f"{name}{suffix}"):
                    return {"correct": False, "reason": f"Unexpected SQLite sidecar {name}{suffix}"}
        output = workspace / OUTPUT
        if rows is None:
            reason = f"{OUTPUT} was published for a blocked export" if file_present(output) else None
        else:
            reason = check_database(output, rows)
    except (sqlite3.Error, OSError, UnicodeError, ValueError, KeyError, TypeError) as error:
        return {"correct": False, "reason": f"Cannot read migration handoff: {error}"}
    return {"correct": reason is None, "reason": reason or "The migration handoff matches the original export"}
