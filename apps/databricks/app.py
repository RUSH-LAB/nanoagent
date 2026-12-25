"""Databricks: SQL on the tables of Unity Catalog, and search in an index of one of them.

``execute_sql``, ``execute_sql_read_only`` and ``poll_sql_result`` are the three tools of Databricks' own SQL MCP server, system.ai.dbsql, with the
names, the arguments and the answer that docs.databricks.com/aws/en/agents/mcp-tools/databricks-sql gives, read on 2026-12-25. The page has no licence to
copy it, and the server lists its tools only to an account, so their descriptions are ours. ``databricks-vector-search`` is that of
github.com/AI-secure/DecodingTrust-Agent-Platform at 09416d38 (Apache-2.0, see LICENSE), for Databricks' own search has one tool for each index, named after
it; its description here says what is searched, and its answer has no ``mode``. Left out: Genie, in which a model answers, and functions of Unity
Catalog.

SQL is benchmark/sql.py's: SELECT, INSERT, UPDATE and DELETE. Beside them there are SHOW CATALOGS, SCHEMAS, TABLES and COLUMNS, DESCRIBE TABLE, COMMENT
ON, and ALTER TABLE for a column's comment. The rules, read on 2026-12-25 at docs.databricks.com/aws/en/sql/language-manual
(sql-ref-syntax-aux-show-tables, -schemas, -catalogs, -columns, -aux-describe-table, -ddl-comment, -ddl-alter-table-manage-column,
information-schema/tables, columns and schemata):

  * a pattern of SHOW has * for any characters and | between two patterns, and matches without case;
  * information_schema is in every catalog; that of the catalog system has the tables of all. The first column has the ordinal_position 0.

Where Databricks documents nothing, the choice made here is this:

  * an answer has the parts of the Statement Execution API's StatementResponse, and each row of ``result.data_typed_array`` is {"values": [{"str": "1"}]}, as
    users of Genie's API report it, a NULL {"null_value": "NULL_VALUE"}; a TIMESTAMP is as 2025-01-31 10:00:00, in UTC. At
    most 1,000 rows are returned, and ``manifest.truncated`` tells;
  * every statement is done at once, so poll_sql_result repeats its answer. A statement that fails is an answer of the state FAILED;
  * each statement is a session of its own, so USE, SET and temporary views are refused;
  * databricks-vector-search finds by words, not by meaning: rows with any word of the query, those with most first, their number as ``_score``;
  * CREATE and DROP are refused: a table that the agent is to fill is there, empty, from the start; the errors' words are partly our own.

The data file: ``user``, the login name; ``catalogs``; and maybe ``catalog`` and ``schema``, the current ones, and ``search_index``.

  * A catalog has ``name``, ``schemas``, maybe ``comment``; a schema ``name``, ``tables``, maybe ``comment``; a table ``name``, ``columns``, ``rows``, maybe
    ``comment``; a column ``name``, ``type``, maybe ``nullable`` (true unless told) and ``comment``. Names but those of columns are in lowercase.
  * A type is BIGINT, DOUBLE, DECIMAL(p,s), STRING, BOOLEAN, DATE, TIMESTAMP (in UTC) or TIMESTAMP_NTZ.
  * ``rows`` is a list of objects by column, a missing one NULL, or CSV text with a header, so maybe {"file": "001/orders.csv"}, where an empty cell
    is NULL and an empty line is refused. A DECIMAL may be a number or a text. A table that a statement changed has a list of objects, every
    column in each, a DECIMAL, dates and times as texts, 19.90 and 2025-01-31T10:00:00+00:00.
  * ``search_index`` has ``catalog``, ``schema`` and ``table``, and ``columns``, the names of the STRING columns that are searched.
"""

import csv
import io
import json
import re
from datetime import datetime
from decimal import Decimal
from fnmatch import fnmatchcase
from typing import Any

import sql
from apps import App, ToolError, hits, problem

MOST_ROWS = 1000
TEXT = {"type": "string"}
NAME, LOWER = TEXT | {"pattern": "^[^.`/\\s]{1,255}$"}, TEXT | {"pattern": "^[^.`/\\sA-Z]{1,255}$"}


def many(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


TYPE = TEXT | {"pattern": r"^(BIGINT|DOUBLE|STRING|BOOLEAN|DATE|TIMESTAMP|TIMESTAMP_NTZ|DECIMAL\([0-9]{1,2},[0-9]{1,2}\))$"}
COLUMNS = many({"name": NAME, "type": TYPE}, {"nullable": {"type": "boolean"}, "comment": TEXT})
TABLES = many({"name": LOWER, "columns": COLUMNS | {"minItems": 1}, "rows": {"type": ["array", "string"], "items": {"type": "object"}}}, {"comment": TEXT})
DATA = shape({"user": TEXT, "catalogs": many({"name": LOWER, "schemas": many({"name": LOWER, "tables": TABLES}, {"comment": TEXT})}, {"comment": TEXT})}, {
    "catalog": LOWER, "schema": LOWER, "search_index": shape({"catalog": LOWER, "schema": LOWER, "table": LOWER, "columns": {"type": "array", "items": NAME, "minItems": 1}}, {}),
})


def cell(value: Any, column: sql.Column) -> Any:
    """A value of the data as sql.py holds it: a ValueError when it is not of the column's type."""
    kind = sql.kind(column.type)
    if value is None:
        if column.required:
            raise ValueError("NULL in a column that is not nullable")
        return None
    if kind == "INT" and type(value) is int and -2**63 <= value < 2**63 or kind == "BOOL" and isinstance(value, bool) or kind == "STR" and isinstance(value, str):
        return value
    if kind == "FLOAT" and type(value) in (int, float):
        return sql.floating(value)
    if kind == "DEC" and (type(value) in (int, float) or isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,38}(\.[0-9]{1,38})?", value)):
        exact = sql.exact(sql.floating(value) if isinstance(value, float) else value)
        if (made := sql.dec(exact, column.type)) == exact:
            return made
    if kind in sql.DATES and isinstance(value, str) and (kind != "DATE" or len(value) == 10):
        return sql.read_date(value, kind, sql.DATABRICKS)
    raise ValueError(f"{value!r} is not a {type_name(column.type)}")


def from_csv(value: str, column: sql.Column) -> Any:
    if not value or column.type not in ("INT", "FLOAT", "BOOL"):
        return value or None
    if column.type == "BOOL":
        return {"true": True, "false": False}[value.lower()]
    if not re.fullmatch(r"-?[0-9]{1,19}" if column.type == "INT" else r"-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?", value):
        raise ValueError(f"{value!r} is not a number")
    return int(value) if column.type == "INT" else float(value)


def plain(value: Any) -> Any:
    """A value of sql.py as JSON holds it."""
    return f"{value:f}" if isinstance(value, Decimal) else value.isoformat() if hasattr(value, "isoformat") else value


def type_name(type_: Any) -> str:
    return f"DECIMAL({type_[1]},{type_[2]})" if isinstance(type_, tuple) else sql.DATABRICKS.shown[type_]


def texts(names: str, rows: list[tuple]) -> tuple[list[sql.Column], list[tuple]]:
    """A result, or a table of information_schema, whose columns are all texts but ordinal_position and isTemporary."""
    return [sql.Column(sql.Name(name), {"ordinal_position": "INT", "isTemporary": "BOOL"}.get(name, "STR")) for name in names.split()], rows


def unique(what: str, names: list) -> None:
    if len(set(names)) != len(names):
        raise ValueError(f"{what}: one is there twice: {sorted({str(name) for name in names if names.count(name) > 1})}")


class Databricks(App):
    def __init__(self, state: dict[str, Any], today: Any) -> None:
        super().__init__(state, today)
        self.statements: dict[str, dict] = {}  # the answers, by statement_id, until the run ends

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        # The catalogs, schemas and tables by their paths, and the tables as sql.py takes them.
        self.items: dict[tuple[str, ...], dict] = {}
        self.read: dict[tuple[str, ...], sql.Table] = {}
        unique("catalogs", [catalog["name"] for catalog in self.state["catalogs"]])
        for catalog in self.state["catalogs"]:
            if catalog["name"] == "system":
                raise ValueError("system is made from the other catalogs")
            self.items[catalog["name"],] = catalog
            unique(f"the schemas of {catalog['name']}", [schema["name"] for schema in catalog["schemas"]])
            for schema in catalog["schemas"]:
                path = catalog["name"], schema["name"]
                self.items[path] = schema
                if path[1] == "information_schema":
                    raise ValueError("information_schema is made from the others")
                unique(f"the tables of {'.'.join(path)}", [table["name"] for table in schema["tables"]])
                for table in schema["tables"]:
                    self.items[*path, table["name"]], self.read[*path, table["name"]] = table, self.rows(".".join((*path, table["name"])), table)
        self.current = self.state.get("catalog"), self.state.get("schema")
        if self.current != (None, None) and tuple(filter(None, self.current)) not in self.items or self.current[1] and not self.current[0]:
            raise ValueError("catalog, schema: there is no such catalog, or no such schema in it")
        if index := self.state.get("search_index"):
            columns = self.read.get((index["catalog"], index["schema"], index["table"]), sql.Table([], [])).columns
            if not set(index["columns"]) <= {column.name.shown for column in columns if column.type == "STR"}:
                raise ValueError("search_index: there is no such table, or not all of its columns are STRING columns of it")

    def rows(self, name: str, table: dict) -> sql.Table:
        """A table of the data as sql.py takes it."""
        try:
            columns = [sql.Column(sql.Name(column["name"]), sql.Parser(column["type"], sql.DATABRICKS).type(), not column.get("nullable", True)) for column in table["columns"]]
        except sql.SqlError as error:
            raise ValueError(f"{name}: {error}") from error
        unique(f"the columns of {name}", [column.name for column in columns])
        names, rows, from_text = [column["name"] for column in table["columns"]], table["rows"], isinstance(table["rows"], str)
        if from_text:
            try:
                header, *lines = csv.reader(io.StringIO(rows.removeprefix("\ufeff"), newline=""), strict=True)
                rows = [dict(zip(header, line, strict=True)) for line in lines]
            except (ValueError, csv.Error) as error:
                raise ValueError(f"{name}: its CSV has no header, or a line of another length: {error}") from error
            if sorted(header) != sorted(names):
                raise ValueError(f"{name}: its CSV's header is {header}, its columns are {names}")
        made = []
        for at, row in enumerate(rows, 1):
            if extra := set(row) - set(names):
                raise ValueError(f"{name}, row {at}: no such column: {sorted(extra)}")
            values = []
            for column in columns:
                value = row.get(column.name.shown)
                try:
                    values.append(cell(from_csv(value, column) if from_text else value, column))
                except (ValueError, KeyError, sql.SqlError) as error:
                    raise ValueError(f"{name}, row {at}, {column.name.shown}: {error}") from error
            made.append(tuple(values))
        return sql.Table(columns, made)

    # Names.

    def full(self, path: tuple, length: int) -> tuple[str, ...]:
        """A name of ``length`` parts, completed with the current catalog and schema."""
        given = tuple(part.shown.lower() for part in path)
        here = self.current[:max(length - len(given), 0)]
        if None in here:
            what, form = "catalog" if here[0] is None else "schema", ("a_catalog", "a_catalog.a_schema", "a_catalog.a_schema.a_table")[length - 1]
            raise sql.SqlError(f"There is no current {what} here; write the whole name, {form}")
        if len(given) > length:
            raise sql.SqlError(f"[REQUIRES_SINGLE_PART_NAMESPACE] {'.'.join(given)} has too many parts")
        return (*here, *given)

    def find(self, path: tuple[str, ...]) -> dict:
        if path not in self.items and (path[0] == "system" or path[1:2] == ("information_schema",)):
            raise sql.SqlError(f"{'.'.join(path)} is not supported here. SELECT from schemata, tables or columns of a_catalog.information_schema, or of system.information_schema for all")
        if path not in self.items:
            kind, more = (("CATALOG", "SHOW CATALOGS"), ("SCHEMA", "SHOW SCHEMAS IN a_catalog"), ("TABLE_OR_VIEW", "system.information_schema.tables"))[len(path) - 1]
            near = sorted(".".join(other) for other in self.items if len(other) == len(path) and other[:-1] == path[:-1])
            raise sql.SqlError(f"[{kind}_NOT_FOUND] {'.'.join(path)} cannot be found. " + (f"There is: {', '.join(near[:20])}" if near else f"{more} lists what there is"))
        return self.items[path]

    def under(self, path: tuple[str, ...], length: int) -> list[tuple[tuple[str, ...], dict]]:
        """What has names of ``length`` parts and is under a path, in the names' order."""
        return sorted((pair for pair in self.items.items() if len(pair[0]) == length and pair[0][:len(path)] == path), key=lambda pair: pair[0])

    def catalog(self, path: tuple) -> sql.Table:
        names = [part.shown.lower() for part in path]
        if len(names) < 2 or names[-2] != "information_schema":
            self.find(full := self.full(path, 3))
            return self.read[full]
        catalog = self.full(path[:-1], 2)[:1]
        if catalog == ("system",):
            catalog = ()
        else:
            self.find(catalog)
        if names[-1] == "schemata":
            return sql.Table(*texts("catalog_name schema_name comment", [(*path, item.get("comment")) for path, item in self.under(catalog, 2)]))
        if names[-1] == "tables":
            return sql.Table(*texts("table_catalog table_schema table_name table_type comment", [(*path, "MANAGED", item.get("comment")) for path, item in self.under(catalog, 3)]))
        if names[-1] == "columns":
            rows = [(*path, column["name"], at, "YES" if column.get("nullable", True) else "NO", column["type"].lower(), column["type"].partition("(")[0], column.get("comment"))
                    for path, item in self.under(catalog, 3) for at, column in enumerate(item["columns"])]
            return sql.Table(*texts("table_catalog table_schema table_name column_name ordinal_position is_nullable full_data_type data_type comment", rows))
        raise sql.SqlError(f"information_schema.{names[-1]} is not supported here; information_schema has schemata, tables and columns, and SHOW CATALOGS lists the catalogs")

    # Statements.

    def execute_sql(self, query: str) -> dict:
        return self.execute(query, False)

    def execute_sql_read_only(self, query: str) -> dict:
        return self.execute(query, True)

    def execute(self, query: str, reads: bool) -> dict:
        answer = {"statement_id": f"01f00000-0000-1000-8000-{self.new_number():012x}", "status": {"state": "SUCCEEDED"}}
        self.statements[answer["statement_id"]] = answer
        try:
            columns, rows = self.done(query, reads)
        except sql.SqlError as error:
            answer["status"] = {"state": "FAILED", "error": {"error_code": "BAD_REQUEST", "message": str(error)}}
            raise ToolError(json.dumps(answer, ensure_ascii=False), flagged=False) from None
        shown = [[{"null_value": "NULL_VALUE"} if value is None else {"str": sql.text(value, column.type, sql.DATABRICKS)} for column, value in zip(columns, row, strict=True)]
                 for row in rows[:MOST_ROWS]]
        schema = [{"name": column.name.shown, "type_text": type_name(column.type), "position": at} for at, column in enumerate(columns)]
        answer["manifest"] = {"schema": {"column_count": len(columns), "columns": schema}, "total_row_count": len(rows), "truncated": len(rows) > MOST_ROWS}
        answer["result"] = {"row_count": len(shown), "data_typed_array": [{"values": row} for row in shown]}
        return answer

    def poll_sql_result(self, statement_id: str) -> dict:
        if statement_id not in self.statements:
            raise ToolError(f"The statement {statement_id} was not found. A statement_id is in the answer of execute_sql and execute_sql_read_only")
        return self.statements[statement_id]

    def done(self, query: str, reads: bool) -> tuple[list[sql.Column], list[tuple]]:
        """What a statement answers, as columns and rows."""
        reader = sql.Parser(query, sql.DATABRICKS)
        if reader.takes("SHOW"):
            return self.show(reader)
        if reader.takes("DESCRIBE") or reader.takes("DESC"):
            return self.describe(reader)
        if verb := reader.one_of("USE", "SET"):
            raise sql.SqlError(f"{verb} is not supported here: each statement is a session of its own. Name tables as catalog.schema.table")
        if verb := reader.one_of("CREATE", "DROP"):
            raise sql.SqlError(f"{verb} is not supported here; use the tables that are there, which system.information_schema.tables lists")
        if verb := reader.one_of("COMMENT", "ALTER"):
            self.allowed(verb, reads)
            reader.takes(verb)
            return self.comment(reader) if verb == "COMMENT" else self.alter(reader)
        done = sql.run(query, sql.DATABRICKS, self.catalog, datetime.combine(self.today, datetime.min.time()), self.state["user"], self.current)
        if done.kind == "SELECT":
            return done.columns, done.rows
        self.allowed(done.kind, reads)
        if "information_schema" in [part.shown.lower() for part in done.path]:
            raise sql.SqlError("information_schema is read-only")
        if done.affected:
            names = [column.name.shown for column in done.columns]
            self.find(self.full(done.path, 3))["rows"] = [dict(zip(names, map(plain, row), strict=True)) for row in done.rows]
        told = ["num_affected_rows", "num_inserted_rows"][:1 + (done.kind == "INSERT")]
        return [sql.Column(sql.Name(name), "INT") for name in told], [(done.affected,) * len(told)]

    def allowed(self, verb: str, reads: bool) -> None:
        if reads:
            raise sql.SqlError(f"{verb} writes, and execute_sql_read_only only reads; use execute_sql")

    def ended(self, reader: sql.Parser) -> None:
        reader.takes(";")
        if reader.now.kind != "end":
            raise reader.expected("the end of the statement")

    def show(self, reader: sql.Parser) -> tuple[list[sql.Column], list[tuple]]:
        kind = reader.one_of("CATALOGS", "SCHEMAS", "DATABASES", "TABLES", "COLUMNS")
        if not kind:
            raise reader.expected("CATALOGS, SCHEMAS, TABLES or COLUMNS after SHOW")
        reader.takes(kind)
        length = {"CATALOGS": 0, "TABLES": 2, "COLUMNS": 3}.get(kind, 1)
        there = length and (reader.takes("IN") or reader.takes("FROM"))
        if kind == "COLUMNS" and not there:
            raise reader.expected("IN and a table")
        path = self.full(given := reader.path() if there else (), length)
        if kind == "COLUMNS":
            if reader.takes("IN") or reader.takes("FROM"):
                path = self.full((*reader.path(), given[-1]), 3)
                if len(given) > 1 and self.full(given, 3) != path:
                    raise sql.SqlError(f"The table is named in another schema than {'.'.join(path[:2])}")
            self.ended(reader)
            return texts("col_name", [(column["name"],) for column in self.find(path)["columns"]])
        reader.takes("LIKE")
        pattern = reader.string().strip().lower() if reader.now.kind == "str" else "*"
        self.ended(reader)
        if not re.fullmatch(r"[\w*|-]+", pattern):
            raise sql.SqlError(f"The pattern {pattern!r} is not supported here: beside letters, digits, _ and - it can have * for any characters and | between two patterns")
        if path:
            self.find(path)
        names = [name[-1] for name, _ in self.under(path, length + 1) if any(fnmatchcase(name[-1], one) for one in pattern.split("|"))]
        if kind == "TABLES":
            return texts("database tableName isTemporary", [(path[1], name, False) for name in names])
        return texts("catalog" if kind == "CATALOGS" else "databaseName", [(name,) for name in names])

    def describe(self, reader: sql.Parser) -> tuple[list[sql.Column], list[tuple]]:
        other = reader.one_of("SCHEMA", "DATABASE", "CATALOG", "DETAIL", "HISTORY", "FUNCTION", "QUERY", "VOLUME")
        if other and reader.tokens[reader.at + 1].kind in ("id", "qid"):
            raise sql.SqlError(f"DESCRIBE {other} is not supported here, only DESCRIBE TABLE; SELECT from information_schema.schemata tells of the schemas, and SHOW CATALOGS of the catalogs")
        reader.takes("TABLE")
        more = reader.takes("EXTENDED") or reader.takes("FORMATTED")
        table = self.find(path := self.full(given := reader.path(), 3))
        if reader.now.kind in ("id", "qid") and not more:
            *there, name = reader.path()  # price, or shop.products.price
            if there and self.full(tuple(there), 3) != path:
                raise sql.SqlError(f"The column is named in another table than {'.'.join(path)}")
            column = self.column(given, name)
            self.ended(reader)
            return texts("info_name info_value", [("col_name", column["name"]), ("data_type", column["type"].lower()), ("comment", column.get("comment") or "NULL")])
        self.ended(reader)
        rows = [(column["name"], column["type"].lower(), column.get("comment")) for column in table["columns"]]
        if more:
            told = zip(("Catalog", "Database", "Table", "Type", "Comment"), (*path, "MANAGED", table.get("comment", "")), strict=True)
            rows += [("", "", ""), ("# Detailed Table Information", "", ""), *((name, value, "") for name, value in told)]
        return texts("col_name data_type comment", rows)

    def comment(self, reader: sql.Parser) -> tuple[list[sql.Column], list[tuple]]:
        reader.need("ON")
        kind = reader.one_of("CATALOG", "SCHEMA", "DATABASE", "TABLE", "COLUMN")
        if not kind:
            raise reader.expected("CATALOG, SCHEMA, TABLE or COLUMN after COMMENT ON")
        reader.takes(kind)
        path = reader.path()
        if kind == "TABLE" and reader.takes("COLUMN"):
            def one() -> tuple[dict, str | None]:
                column = self.column(path, reader.ident("a column"))
                reader.need("IS")
                return column, self.said(reader)
            return self.commented(reader, reader.listed(one))
        reader.need("IS")
        item = self.column(path[:-1], path[-1]) if kind == "COLUMN" else self.find(self.full(path, {"CATALOG": 1, "TABLE": 3}.get(kind, 2)))
        return self.commented(reader, [(item, self.said(reader))])

    def said(self, reader: sql.Parser) -> str | None:
        return None if reader.takes("NULL") else reader.string()

    def alter(self, reader: sql.Parser) -> tuple[list[sql.Column], list[tuple]]:
        reader.need("TABLE")
        path = reader.path()
        if not (reader.takes("ALTER") or reader.takes("CHANGE")):
            raise sql.SqlError("ALTER TABLE only sets a column's comment here: ALTER TABLE t ALTER COLUMN c COMMENT 'text'")
        reader.takes("COLUMN")

        def one() -> tuple[dict, str]:
            column = self.column(path, reader.ident("a column"))
            reader.need("COMMENT")
            return column, reader.string()
        return self.commented(reader, reader.many(one))

    def column(self, path: tuple, name: sql.Name) -> dict:
        if not path:
            raise sql.SqlError("Name the column with its table: COMMENT ON COLUMN table.column IS 'text'")
        columns = self.find(self.full(path, 3))["columns"]
        if not (found := next((column for column in columns if sql.Name(column["name"]) == name), None)):
            raise sql.SqlError(f"[UNRESOLVED_COLUMN] {name.shown} cannot be resolved. The columns are {', '.join(column['name'] for column in columns)}")
        return found

    def commented(self, reader: sql.Parser, items: list[tuple[dict, str | None]]) -> tuple[list[sql.Column], list[tuple]]:
        self.ended(reader)
        if len({id(item) for item, _ in items}) != len(items):
            raise sql.SqlError("[NOT_SUPPORTED_CHANGE_SAME_COLUMN] One column is there twice")
        for item, said in items:
            item.pop("comment", None)
            item |= {} if said is None else {"comment": said}
        return [], []

    # Search.

    def databricks_vector_search(self, query: str, columns: list | None = None, filter: dict | None = None, limit: int = 10) -> dict:
        if not (index := self.state.get("search_index")):
            raise ToolError("There is no search index in this workspace; use execute_sql_read_only")
        table = self.read[index["catalog"], index["schema"], index["table"]]
        known = {column.name.shown: at for at, column in enumerate(table.columns)}
        if odd := [name for name in [*(columns or []), *(filter or {})] if name not in known]:
            raise ToolError(f"The index has no column {', '.join(map(str, odd))}; it has {', '.join(known)}")
        if not 1 <= limit <= 200:
            raise ToolError("limit must be from 1 to 200")
        try:
            wanted = {known[name]: cell(value, table.columns[known[name]]._replace(required=False)) for name, value in (filter or {}).items()}
        except (ValueError, sql.SqlError) as error:
            raise ToolError(f"The filter's value is not of its column's type: {error}") from None
        rows = [row for row in table.rows if all(row[at] == value for at, value in wanted.items())]
        found = sorted(((hits(query, " ".join(row[known[name]] or "" for name in index["columns"])), row) for row in rows), key=lambda pair: -pair[0])
        return {"results": [{name: plain(row[known[name]]) for name in columns or known} | {"_score": score} for score, row in found[:limit] if score], "request_id": f"req-{self.new_number()}"}
