"""Initialize a new SQLite database with the order importer's version 2 schema."""

import sqlite3
from contextlib import closing
from pathlib import Path

SCHEMA = Path(__file__).with_name("vendor-schema.sql")


def initialize(path):
    path = Path(path)
    path.touch(exist_ok=False)
    with closing(sqlite3.connect(path)) as database:
        database.executescript(SCHEMA.read_text(encoding="utf-8"))


if __name__ == "__main__":
    initialize(Path("orders.sqlite"))
