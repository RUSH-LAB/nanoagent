"""Snowflake, through the tools of Snowflake's own MCP server.

The tools (connector.json, 4 of 18) are those of github.com/Snowflake-Labs/mcp at 662cb486, version 1.4.2 (Apache-2.0, see LICENSE), in the form its
locked FastMCP 2.14.7 lists them. Changed here: the object tools take databases, schemas and tables, three of ten kinds, so their descriptions, made
from the list of kinds, name these; cortex_search's description does not list the services, which SHOW CORTEX SEARCH SERVICES does; and that of
run_snowflake_query no longer says that DDL is supported. Left out: Cortex Analyst and Cortex Agent, in which a model answers; semantic views; and
creating, altering and dropping objects: a table that the agent is to fill is there, empty, from the start.

SQL is benchmark/sql.py's: SELECT, INSERT, UPDATE and DELETE. Beside them run_snowflake_query takes SHOW DATABASES, SCHEMAS, TABLES and CORTEX
SEARCH SERVICES, DESCRIBE TABLE, USE, COMMENT ON and ALTER TABLE for a comment. The rules, read on 2026-12-25 at
docs.snowflake.com/en/sql-reference (sql/show-tables, desc-table, use-database, use-schema, comment, alter-table-column, insert, update, delete, identifiers-syntax)
and docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/query-cortex-search-service:

  * a name without double quotes is read in capitals; one in quotes as it is written;
  * SHOW and list_objects match LIKE without case, and STARTS WITH with it. SHOW looks in the current database when there is one, list_objects in
    the account unless it is told where;
  * without ``columns``, or with none, cortex_search returns the search column alone; a filter's time is UTC unless it has an offset;
  * a text longer than its VARCHAR(n) is refused, and so is a NULL in a column that is NOT NULL.

Where Snowflake documents nothing, the choice made here is this:

  * an answer is the server's list of rows, each an object by column name, a NUMBER with decimals and every date as a text. Two columns of one name,
    of which that would drop one, are refused;
  * SHOW, DESCRIBE and describe_object give the columns that the data has: no owner, no creation time;
  * cortex_search finds by words, not by meaning: rows with any word of the query in the service's search column, those with most first;
  * every change is there at once: no transaction, no Time Travel, no warehouse;
  * the errors' words are partly our own.

The data file: ``user``, the login name; ``databases``; and maybe ``database`` and ``schema``, the current ones when the run starts, and
``search_services``. Names are as Snowflake holds them, so mostly in capitals.

  * A database has ``name``, ``schemas``, maybe ``comment``; a schema ``name``, ``tables``, maybe ``comment``; a table ``name``, ``columns``, ``rows``, maybe
    ``comment``; a column ``name``, ``type``, maybe ``nullable`` (true unless told) and ``comment``.
  * A type is NUMBER(p,s), VARCHAR, VARCHAR(n), FLOAT, BOOLEAN, DATE or TIMESTAMP_NTZ, or another name that Snowflake reads as one of them.
  * ``rows`` is a list of objects by column, a missing one NULL, or CSV text with a header, so maybe {"file": "001/orders.csv"}, where an empty cell
    is NULL. A NUMBER may be a number or a text. A table that a statement changed has a list of objects, every column in each, a NUMBER with
    decimals, dates and times as texts, 19.90 and 2025-01-31T10:00:00.
  * A search service has ``service_name``, ``database_name``, ``schema_name``, ``table_name`` in that schema, ``search_column`` and ``attributes``, both
    columns of it, and maybe ``comment``.
"""

import csv
import io
import json
import re
from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from typing import Any

import sql
from apps import App, ToolError, hits, problem

TEXT, FLAG, NAME = {"type": "string"}, {"type": "boolean"}, {"type": "string", "minLength": 1, "maxLength": 255}
KINDS = {"database": "databases", "schema": "schemas", "table": "tables"}
DONE = [{"status": "Statement executed successfully."}]


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


COLUMNS = many({"name": NAME, "type": TEXT}, {"nullable": FLAG, "comment": TEXT}) | {"minItems": 1}
TABLES = many({"name": NAME, "columns": COLUMNS, "rows": {"type": ["array", "string"], "items": {"type": "object"}}}, {"comment": TEXT})
# What a target_object must hold, by its kind.
TARGETS = {"database": ("name",), "schema": ("database_name", "name"), "table": ("database_name", "schema_name", "name")}
DATA = shape({"user": NAME, "databases": many({"name": NAME, "schemas": many({"name": NAME, "tables": TABLES}, {"comment": TEXT})}, {"comment": TEXT})}, {
    "database": NAME, "schema": NAME,
    "search_services": many({**dict.fromkeys(("service_name", "database_name", "schema_name", "table_name", "search_column"), NAME),
                             "attributes": {"type": "array", "items": NAME}}, {"comment": TEXT}),
})


def typed(said: str) -> tuple[Any, int | None]:
    """A column's type as sql.py has it, and the length of a VARCHAR(n): a SqlError when it is none."""
    if sized := re.fullmatch(r"\s*(?:VARCHAR|STRING|TEXT|CHAR)\s*\(\s*([1-9][0-9]{0,8})\s*\)\s*", said, re.IGNORECASE | re.ASCII):
        return "STR", int(sized[1])
    reader = sql.Parser(said, sql.SNOWFLAKE)
    found = reader.type()
    if reader.now.kind != "end":
        raise reader.expected("the end of the type")
    return found, None


def type_name(said: str) -> str:
    """The type as DESCRIBE TABLE writes it."""
    type_, size = typed(said)
    return f"NUMBER({type_[1]},{type_[2]})" if isinstance(type_, tuple) else {"INT": "NUMBER(38,0)", "STR": f"VARCHAR({size or 16777216})", "DATETIME": "TIMESTAMP_NTZ(9)"}.get(type_, type_)


def cell(value: Any, column: sql.Column) -> Any:
    """A value of the data as sql.py holds it: a ValueError when it is not of the column's type."""
    kind = sql.kind(column.type)
    if value is None:
        if column.required:
            raise ValueError("NULL in a column that is not nullable")
        return None
    if kind == "INT" and type(value) is int and abs(value) < 10**38 or kind == "BOOL" and isinstance(value, bool) or kind == "STR" and isinstance(value, str):
        return value
    if kind == "FLOAT" and type(value) in (int, float):
        return sql.floating(value)
    if kind == "DEC" and (type(value) in (int, float) or isinstance(value, str) and re.fullmatch(rf"-?[0-9]{{1,38}}(\.[0-9]{{1,{column.type[2]}}})?", value)):
        made = sql.dec(sql.exact(sql.floating(value) if isinstance(value, float) else value), column.type)
        if made != sql.exact(value):
            raise ValueError(f"{value} has more than {column.type[2]} decimals")
        return made
    if kind in sql.DATES and isinstance(value, str) and (kind != "DATE" or len(value) == 10):
        return sql.read_date(value, kind, sql.SNOWFLAKE)
    raise ValueError(f"{value!r} is not a {kind}")


def from_csv(value: str, column: sql.Column) -> Any:
    if not value or column.type not in ("INT", "FLOAT", "BOOL"):
        return value or None
    if column.type == "BOOL":
        return {"true": True, "false": False}[value.lower()]
    if not re.fullmatch(r"-?[0-9]{1,38}" if column.type == "INT" else r"-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?", value):
        raise ValueError(f"{value!r} is not a number")
    return int(value) if column.type == "INT" else float(value)


def plain(value: Any) -> Any:
    """A value of sql.py as JSON holds it."""
    return f"{value:f}" if isinstance(value, Decimal) else value.isoformat() if hasattr(value, "isoformat") else value


def unique(what: str, names: list) -> None:
    if len(set(names)) != len(names):
        raise ValueError(f"{what}: one is there twice: {sorted({str(name) for name in names if names.count(name) > 1})}")


def virtual(rows: list[dict], names: str) -> sql.Table:
    """A table of INFORMATION_SCHEMA."""
    columns = [sql.Column(sql.Name(name, name), "INT" if name in ("ROW_COUNT", "ORDINAL_POSITION") else "STR") for name in names.split()]
    return sql.Table(columns, [tuple(row[name] for name in names.split()) for row in rows])


def answer(rows: list[dict]) -> str:
    return json.dumps(rows, ensure_ascii=False)


class Snowflake(App):
    def __init__(self, state: dict[str, Any], today: Any) -> None:
        super().__init__(state, today)
        # The current database and schema, until the run ends.
        self.current = [state.get("database"), state.get("schema")]

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.databases, self.schemas, self.tables, self.read = {}, {}, {}, {}
        unique("databases", [database["name"] for database in self.state["databases"]])
        for database in self.state["databases"]:
            self.databases[(database["name"],)] = database
            unique(f"the schemas of {database['name']}", [schema["name"] for schema in database["schemas"]])
            for schema in database["schemas"]:
                path = (database["name"], schema["name"])
                if schema["name"].upper() == "INFORMATION_SCHEMA":
                    raise ValueError("INFORMATION_SCHEMA is made from the others")
                self.schemas[path] = schema
                unique(f"the tables of {'.'.join(path)}", [table["name"] for table in schema["tables"]])
                for table in schema["tables"]:
                    self.tables[*path, table["name"]], self.read[*path, table["name"]] = table, self.rows(".".join((*path, table["name"])), table)
        here = tuple(self.state[key] for key in ("database", "schema") if key in self.state)
        if here and here not in {**self.databases, **self.schemas} or len(here) == 1 and "schema" in self.state:
            raise ValueError("database, schema: there is no such database, or no such schema in it")
        services = self.state.get("search_services", [])
        unique("search_services", [(service["database_name"], service["schema_name"], service["service_name"]) for service in services])
        for service in services:
            table = self.read.get((service["database_name"], service["schema_name"], service["table_name"]), sql.Table([], []))
            types = {column.name.shown: column.type for column in table.columns}
            if types.get(service["search_column"]) != "STR" or not set(service["attributes"]) <= set(types):
                raise ValueError(f"search_services: {service['service_name']}: there is no such table, not all of its columns, or the search column is no text")

    def rows(self, name: str, table: dict) -> sql.Table:
        """A table of the data as sql.py takes it."""
        names, rows, from_text = [column["name"] for column in table["columns"]], table["rows"], isinstance(table["rows"], str)
        unique(f"the columns of {name}", names)
        try:
            columns = [sql.Column(sql.Name(column["name"], column["name"]), typed(column["type"])[0], not column.get("nullable", True)) for column in table["columns"]]
        except sql.SqlError as error:
            raise ValueError(f"{name}: {error}") from error
        if from_text:
            try:
                header, *lines = csv.reader(io.StringIO(rows.removeprefix("\ufeff"), newline=""), strict=True)
                rows = [dict(zip(header, line, strict=True)) for line in lines]
            except (ValueError, csv.Error) as error:
                raise ValueError(f"{name}: its CSV has no header, or a line of another length: {error}") from error
            if sorted(header) != sorted(names):
                raise ValueError(f"{name}: its CSV's header is {header}, its columns are {names}")
        made, sizes = [], [typed(column["type"])[1] for column in table["columns"]]
        for at, row in enumerate(rows, 1):
            if extra := set(row) - set(names):
                raise ValueError(f"{name}, row {at}: no such column: {sorted(extra)}")
            values = []
            for column, size in zip(columns, sizes, strict=True):
                value = row.get(column.name.shown)
                try:
                    values.append(cell(from_csv(value, column) if from_text else value, column))
                    if size and len(values[-1] or "") > size:
                        raise ValueError(f"longer than {size} characters")
                except (ValueError, KeyError, sql.SqlError) as error:
                    raise ValueError(f"{name}, row {at}, {column.name.shown}: {error}") from error
            made.append(tuple(values))
        return sql.Table(columns, made)

    # Names.

    def full(self, path: tuple, length: int) -> tuple[str, ...]:
        """A name of ``length`` parts, completed with the current database and schema."""
        given = tuple(map(str, path))
        here = self.current[:length - len(given)] if len(given) < length else []
        if None in here:
            raise ToolError("This session does not have a current database and schema. Name the table as database.schema.table, or call USE SCHEMA database.schema first")
        if len(given) > length:
            raise ToolError(f"SQL compilation error: {'.'.join(given)} has too many parts")
        return (*here, *given)

    def find(self, kind: str, path: tuple[str, ...]) -> dict:
        known = {"database": self.databases, "schema": self.schemas, "table": self.tables}[kind]
        if path not in known:
            same = [other for other in known if [part.upper() for part in other] == [part.upper() for part in path]]
            near = same or [other for other in known if other[:-1] == path[:-1]]
            shown = ", ".join(".".join(part if re.fullmatch("[A-Z_][A-Z0-9_$]*", part) else f'"{part}"' for part in other) for other in sorted(near)[:20])
            hint = f"There is: {shown}" if near else f"SHOW {KINDS[kind].upper()} IN ACCOUNT lists all"
            hint += f". {path[-1]} is a database: name it with IN DATABASE" if kind == "schema" and path[-1:] in self.databases else ""
            raise ToolError(f"SQL compilation error:\n{kind.capitalize()} '{'.'.join(path)}' does not exist or not authorized. {hint}")
        return known[path]

    def resolved(self, said: str) -> str:
        """One name as a tool's argument, in capitals unless in double quotes."""
        return said[1:-1].replace('""', '"') if re.fullmatch(r'"(?:[^"]|"")+"', said) else said.upper()

    def listed(self, kind: str, scope: tuple[str, ...]) -> list[dict]:
        """What SHOW tells of the databases, or of the schemas or tables under a database or a schema."""
        if kind == "databases":
            return [{"name": name, "comment": item.get("comment", "")} for (name,), item in sorted(self.databases.items())]
        if kind == "schemas":
            return [{"name": path[1], "database_name": path[0], "comment": item.get("comment", "")} for path, item in sorted(self.schemas.items()) if path[:len(scope)] == scope]
        return [{"name": path[2], "database_name": path[0], "schema_name": path[1], "kind": "TABLE", "comment": table.get("comment", ""), "rows": len(self.read[path].rows)}
                for path, table in sorted(self.tables.items()) if path[:len(scope)] == scope]

    # run_snowflake_query.

    def catalog(self, path: tuple) -> sql.Table:
        names = [str(part) for part in path]
        if len(names) > 1 and names[-2] == "INFORMATION_SCHEMA":
            database = self.full(tuple(names[:-1]), 2)[0]
            self.find("database", (database,))
            if names[-1] == "TABLES":
                rows = [{"TABLE_CATALOG": row["database_name"], "TABLE_SCHEMA": row["schema_name"], "TABLE_NAME": row["name"],
                         "TABLE_TYPE": "BASE TABLE", "ROW_COUNT": row["rows"], "COMMENT": row["comment"] or None}
                        for row in self.listed("tables", (database,))]
                return virtual(rows, "TABLE_CATALOG TABLE_SCHEMA TABLE_NAME TABLE_TYPE ROW_COUNT COMMENT")
            if names[-1] == "COLUMNS":
                rows = [{"TABLE_CATALOG": path[0], "TABLE_SCHEMA": path[1], "TABLE_NAME": path[2], "COLUMN_NAME": column["name"],
                         "ORDINAL_POSITION": at, "IS_NULLABLE": "YES" if column.get("nullable", True) else "NO",
                         "DATA_TYPE": re.sub(r"\(.*", "", type_name(column["type"])).replace("VARCHAR", "TEXT"), "COMMENT": column.get("comment")}
                        for path, table in sorted(self.tables.items()) if path[0] == database for at, column in enumerate(table["columns"], 1)]
                return virtual(rows, "TABLE_CATALOG TABLE_SCHEMA TABLE_NAME COLUMN_NAME ORDINAL_POSITION IS_NULLABLE DATA_TYPE COMMENT")
            raise ToolError(f"INFORMATION_SCHEMA.{names[-1]} is not supported here; INFORMATION_SCHEMA has TABLES and COLUMNS, and SHOW lists DATABASES and SCHEMAS")
        full = self.full(path, 3)
        self.find("table", full)
        return self.read[full]

    def run_snowflake_query(self, statement: str) -> str:
        try:
            reader = sql.Parser(statement, sql.SNOWFLAKE)
            for verb, act in (("SHOW", self.show), ("DESCRIBE", self.describe), ("DESC", self.describe), ("USE", self.use), ("COMMENT", self.comment), ("ALTER", self.alter)):
                if reader.takes(verb):
                    return answer(act(reader))
            if verb := reader.one_of("CREATE", "DROP"):
                raise ToolError(f"{verb} is not supported here; use the tables that are there, which SHOW TABLES IN ACCOUNT lists")
            done = sql.run(statement, sql.SNOWFLAKE, self.catalog, datetime.combine(self.today, datetime.min.time()), self.state["user"], tuple(self.current))
        except sql.SqlError as error:
            raise ToolError(f"Error executing query: SQL compilation error: {error}") from None
        names = [column.name.shown for column in done.columns]
        if done.kind == "SELECT":
            if again := next((name for name in names if names.count(name) > 1), None):
                raise ToolError(f"Two columns of the result are named {again}, and the answer, an object by name, would drop one; give each its own name with AS")
            return answer([dict(zip(names, map(plain, row), strict=True)) for row in done.rows])
        path = self.full(done.path, 3)
        if path[1] == "INFORMATION_SCHEMA":
            raise ToolError("INFORMATION_SCHEMA is read-only")
        table = self.find("table", path)
        for at, column in enumerate(table["columns"]):
            size = typed(column["type"])[1]
            if long := next((row[at] for row in done.rows if size and len(row[at] or "") > size), None):
                raise ToolError(f"String '{long[:100]}' is too long and would be truncated: {column['name']} is {column['type']}")
        if done.affected:
            table["rows"] = [dict(zip(names, map(plain, row), strict=True)) for row in done.rows]
        what = {"INSERT": "inserted", "UPDATE": "updated", "DELETE": "deleted"}[done.kind]
        return answer([{f"number of rows {what}": done.affected, **({"number of multi-joined rows updated": 0} if done.kind == "UPDATE" else {})}])

    def ended(self, reader: sql.Parser) -> None:
        reader.takes(";")
        if reader.now.kind != "end":
            raise reader.expected("the end of the statement")

    def show(self, reader: sql.Parser) -> list[dict]:
        reader.takes("TERSE")
        kind = reader.one_of("DATABASES", "SCHEMAS", "TABLES", "CORTEX")
        if not kind:
            raise reader.expected("DATABASES, SCHEMAS, TABLES or CORTEX SEARCH SERVICES after SHOW, or DESCRIBE TABLE for its columns,")
        reader.need(*("CORTEX", "SEARCH", "SERVICES") if kind == "CORTEX" else (kind,))
        like = reader.string() if reader.takes("LIKE") else "%"
        scope = (self.current[0],) if self.current[0] and kind != "DATABASES" else ()
        if reader.takes("IN"):
            where = reader.one_of("ACCOUNT", "DATABASE", "SCHEMA") or ("DATABASE" if kind == "SCHEMAS" else "SCHEMA")
            reader.takes(where)
            length = {"ACCOUNT": 0, "DATABASE": 1, "SCHEMA": 2}[where]
            named = length and not (reader.now.kind == "end" or reader.sees(";") or reader.sees("STARTS") or reader.sees("LIMIT"))
            scope = self.full(reader.path() if named else (), length)
            self.find(where.lower(), scope) if scope else None
        start = reader.string() if reader.takes("STARTS", "WITH") else ""
        most = reader.whole() if reader.takes("LIMIT") else None
        self.ended(reader)
        return self.matching(self.services(scope) if kind == "CORTEX" else self.listed(kind.lower(), scope), like, start)[:most]

    def matching(self, rows: list[dict], like: str, start: str) -> list[dict]:
        return [row for row in rows if sql.like(row["name"].casefold(), like.casefold(), "\\") and row["name"].startswith(start)]

    def services(self, scope: tuple[str, ...]) -> list[dict]:
        return [{"name": service["service_name"], **{key: service[key] for key in ("database_name", "schema_name", "search_column")},
                 "attribute_columns": ",".join(service["attributes"]), "comment": service.get("comment", "")}
                for service in self.state.get("search_services", []) if (service["database_name"], service["schema_name"])[:len(scope)] == scope]

    def describe(self, reader: sql.Parser) -> list[dict]:
        reader.need("TABLE")
        path = self.full(reader.path(), 3)
        if reader.takes("TYPE"):
            reader.need("=")
            reader.need("COLUMNS")
        self.ended(reader)
        return [{"name": column["name"], "type": type_name(column["type"]), "kind": "COLUMN", "null?": "Y" if column.get("nullable", True) else "N", "comment": column.get("comment")}
                for column in self.find("table", path)["columns"]]

    def use(self, reader: sql.Parser) -> list[dict]:
        if reader.one_of("ROLE", "WAREHOUSE", "SECONDARY"):
            raise ToolError("Only USE DATABASE and USE SCHEMA are supported here: there is one role, and no warehouse is needed")
        kind = reader.one_of("DATABASE", "SCHEMA")
        reader.takes(kind) if kind else None
        path = reader.path()
        length = 1 if kind == "DATABASE" or not kind and len(path) == 1 else 2  # without a keyword, a name alone is a database's
        path = self.full(path, length)
        self.ended(reader)
        self.find("database" if length == 1 else "schema", path)
        self.current = [*path, "PUBLIC" if (*path, "PUBLIC") in self.schemas else None][:2]
        return DONE

    def comment(self, reader: sql.Parser) -> list[dict]:
        reader.need("ON")
        kind = reader.one_of("DATABASE", "SCHEMA", "TABLE", "COLUMN")
        if not kind:
            raise reader.expected("DATABASE, SCHEMA, TABLE or COLUMN after COMMENT ON")
        reader.need(kind)
        path = reader.path()
        reader.need("IS")
        return self.commented(reader, kind.lower(), path)

    def alter(self, reader: sql.Parser) -> list[dict]:
        reader.need("TABLE")
        path = reader.path()
        if reader.takes("SET", "COMMENT"):
            reader.need("=")
            return self.commented(reader, "table", path)
        if not (reader.takes("MODIFY") or reader.takes("ALTER")):
            raise ToolError("ALTER TABLE only sets a comment here: ALTER TABLE t MODIFY COLUMN c COMMENT 'text', or ALTER TABLE t SET COMMENT = 'text'")
        reader.takes("COLUMN")
        column = reader.ident("a column")
        reader.need("COMMENT")
        return self.commented(reader, "column", (*path, column))

    def commented(self, reader: sql.Parser, kind: str, path: tuple) -> list[dict]:
        said = reader.string()
        self.ended(reader)
        if kind == "column":
            if len(path) < 2:
                raise ToolError("Name the column with its table: COMMENT ON COLUMN table.column IS 'text'")
            table = self.find("table", self.full(path[:-1], 3))
            item = next((column for column in table["columns"] if column["name"] == path[-1]), None)
            if item is None:
                raise ToolError(f"SQL compilation error: invalid identifier '{path[-1].shown}'. The columns are {', '.join(column['name'] for column in table['columns'])}")
        else:
            item = self.find(kind, self.full(path, list(KINDS).index(kind) + 1))
        item["comment"] = said
        return DONE

    # The object tools.

    def list_objects(self, object_type: str, database_name: str | None = None, schema_name: str | None = None, like: str | None = None, starts_with: str | None = None) -> str:
        scope = () if object_type == "database" else tuple(self.resolved(name) for name in (database_name, schema_name) if name)
        if len(scope) == 1 and schema_name:
            scope = self.full(scope, 2)
        self.find("schema" if len(scope) == 2 else "database", scope) if scope else None
        rows = self.listed(KINDS[object_type], scope)
        found = self.matching(rows, f"%{like.replace('%', '')}%" if like else "%", (starts_with or "").replace("'", ""))
        return answer(found[:1000]) if found else f"No matching {KINDS[object_type]} found."

    def describe_object(self, object_type: str, target_object: Any) -> dict:
        if isinstance(target_object, str):
            try:
                target_object = json.loads(target_object)
            except (ValueError, RecursionError) as error:
                raise ToolError(f"target_object is not JSON: {error}") from None
        needed = TARGETS[object_type]
        if wrong := problem({"type": "object", "properties": dict.fromkeys(needed, NAME), "required": list(needed)}, target_object, "target_object", {}):
            raise ToolError(f"Invalid target_object for a {object_type}: {wrong}")
        path = tuple(self.resolved(target_object[key]) for key in needed)
        found = self.find(object_type, path)
        told = {**dict(zip(needed, path, strict=True)), "comment": found.get("comment")}
        if object_type == "table":
            told["rows"] = len(self.read[path].rows)
            told["columns"] = [{"name": column["name"], "datatype": type_name(column["type"]), "nullable": column.get("nullable", True), "comment": column.get("comment")}
                               for column in found["columns"]]
        return told

    # Cortex Search.

    def cortex_search(self, service_name: str, database_name: str, schema_name: str, query: str, columns: list | None = None, filter_query: dict | None = None, limit: int = 10) -> dict:
        path = tuple(map(self.resolved, (database_name, schema_name, service_name)))
        services = {(service["database_name"], service["schema_name"], service["service_name"]): service for service in self.state.get("search_services", [])}
        if path not in services:
            raise ToolError(f"Cortex Search Error: there is no service {'.'.join(path)}. The services are: {', '.join(map('.'.join, services)) or 'none'}")
        if not 0 <= limit <= 1000:
            raise ToolError("Cortex Search Error: Limit must be between 0 and 1,000")
        service, table = services[path], self.read[(*path[:2], services[path]["table_name"])]
        names, known = [column.name.shown for column in table.columns], [service["search_column"], *service["attributes"]]
        chosen = [self.resolved(name) if name not in known else name for name in columns or known[:1]]
        if odd := [name for name in chosen if name not in known]:
            raise ToolError(f"Cortex Search Error: the service has no column {', '.join(odd)}; it has {', '.join(known)}")
        test = self.filter(filter_query, service["attributes"], {column.name.shown: column for column in table.columns}) if filter_query else lambda row: True
        rows = [dict(zip(names, row, strict=True)) for row in table.rows]
        found = [(hits(query, row[service["search_column"]] or ""), row) for row in rows if test(row)]
        best = sorted((pair for pair in found if pair[0]), key=lambda pair: -pair[0])[:limit]
        return {"results": [{name: plain(row[name]) for name in chosen} for _, row in best]}

    def filter(self, said: Any, attributes: list[str], columns: dict[str, sql.Column]) -> Callable:
        """A filter of Cortex Search as a test of a row."""
        if not isinstance(said, dict) or len(said) != 1:
            raise ToolError("Cortex Search Error: a filter is an object of one operator, such as {\"@eq\": {\"REGION\": \"EU\"}}; put several in {\"@and\": [...]}")
        [(sign, inner)] = said.items()
        if sign in ("@and", "@or"):
            if not isinstance(inner, list) or not inner:
                raise ToolError(f"Cortex Search Error: {sign} takes a list of filters")
            tests = [self.filter(one, attributes, columns) for one in inner]
            return lambda row: (all if sign == "@and" else any)(test(row) for test in tests)
        if sign == "@not":
            test = self.filter(inner, attributes, columns)
            return lambda row: not test(row)
        if sign not in ("@eq", "@gte", "@lte") or not isinstance(inner, dict) or len(inner) != 1:
            raise ToolError(f"Cortex Search Error: {sign} is not supported here, or not with one column and value. There are @eq, @gte, @lte, @and, @or and @not")
        [(name, value)] = inner.items()
        name = name if name in attributes else self.resolved(name)
        if name not in attributes:
            raise ToolError(f"Cortex Search Error: {name} is not an attribute; a filter takes {', '.join(attributes) or 'none'}")
        kind = sql.kind(columns[name].type)
        if sign != "@eq" and kind not in (*sql.NUMBERS, *sql.DATES) or value is None:
            raise ToolError(f"Cortex Search Error: {sign} does not take {json.dumps(value)} for {name}, {columns[name].type}")
        value = value[:10] if kind == "DATE" and isinstance(value, str) else value  # a time after the date is allowed there
        try:
            if kind == "DATETIME" and isinstance(value, str):
                value = sql.naive(sql.read_date(value, "TIMESTAMP", sql.SNOWFLAKE)).isoformat()
            bound = Decimal(str(value)) if kind in sql.NUMBERS and type(value) in (int, float) else cell(value, columns[name])
        except (ValueError, sql.SqlError) as error:
            raise ToolError(f"Cortex Search Error: {name}: {error}") from None
        return lambda row: row[name] is not None and (row[name] == bound if sign == "@eq" else row[name] >= bound if sign == "@gte" else row[name] <= bound)
