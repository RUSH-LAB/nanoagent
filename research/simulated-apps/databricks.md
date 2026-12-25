# Specification: the simulated Databricks app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-data`, `apps/databricks/`, on the shared SQL engine `benchmark/sql.py`.

## Connector

**Databricks' own SQL MCP server**, `system.ai.dbsql`. Its tools, arguments and answer are on docs.databricks.com/aws/en/agents/mcp-tools/databricks-sql; the server lists them only to an account and the page has no licence to copy it, so the descriptions are ours. For search, **DTap's** `databricks-vector-search` (AI-secure/DecodingTrust-Agent-Platform at `09416d38`, Apache-2.0, LICENSE kept): Databricks' own search has one tool per index, named after it.

Not chosen: databrickslabs/mcp (its README points to the managed servers) and databricks-solutions/ai-dev-kit; both have the "DB license", for use with Databricks' services only.

## Tools: 4

`execute_sql, execute_sql_read_only, poll_sql_result, databricks-vector-search`

Left out: Genie (a model answers) and Unity Catalog functions.

SQL: the engine's SELECT, INSERT, UPDATE and DELETE; SHOW CATALOGS / SCHEMAS / TABLES / COLUMNS; DESCRIBE [TABLE] [EXTENDED], also of one column; COMMENT ON, also of several columns; ALTER TABLE ... ALTER COLUMN ... COMMENT; information_schema.schemata, tables and columns, in each catalog and in `system` for all.

## Rules and sources (docs.databricks.com, read 2026-12-25)

| Rule | Source |
|---|---|
| Tools, arguments, `status.state`, `result.data_typed_array` | agents/mcp-tools/databricks-sql |
| The other parts of an answer | api: Statement Execution, StatementResponse |
| SQL | `benchmark/sql.py` and its sources |
| SHOW, its patterns with * and \|; DESCRIBE; COMMENT ON; ALTER COLUMN | sql/language-manual: sql-ref-syntax-aux-*, -ddl-comment, -ddl-alter-table-manage-column |
| information_schema, ordinal_position from 0 | sql/language-manual/information-schema |

## Data a case supplies

`user`, `catalogs`; maybe `catalog` and `schema` (the current ones), `search_index`. Names of catalogs, schemas and tables in lowercase.

```json
{"user": "ana@acme.com", "catalog": "main", "schema": "shop",
 "catalogs": [{"name": "main", "schemas": [{"name": "shop", "tables": [
   {"name": "products", "columns": [{"name": "id", "type": "BIGINT", "nullable": false}, {"name": "name", "type": "STRING"}, {"name": "price", "type": "DECIMAL(10,2)", "comment": "in euro"}],
    "rows": {"file": "001/products.csv"}}]}]}],
 "search_index": {"catalog": "main", "schema": "shop", "table": "products", "columns": ["name"]}}
```

## Not documented, and our choice

- The inside of `data_typed_array`: `{"values": [{"str": "1"}]}`, as users of Genie's API report it; a NULL is `{"null_value": "NULL_VALUE"}`.
- At most 1,000 rows; `manifest.truncated` tells. The page says only that large results are cut.
- Every statement is done at once; a failed one is an answer with the state FAILED.
- Each statement is its own session: USE, SET and temporary views are refused.
- Search finds by words, not by meaning; `_score` is the number of words found.
- Types are BIGINT, DOUBLE, DECIMAL(p,s), STRING, BOOLEAN, DATE, TIMESTAMP, TIMESTAMP_NTZ only, so no INT.
- CREATE and DROP are refused: a table the agent is to fill is there, empty.
