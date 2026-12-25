# Specification: the simulated Snowflake app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-data`, `apps/snowflake/`, on the shared SQL engine `benchmark/sql.py`.

## Connector

**Snowflake's own MCP server**, github.com/Snowflake-Labs/mcp at `662cb486`, version 1.4.2 (Apache-2.0, LICENSE kept). The tools are in the form its locked FastMCP 2.14.7 lists them.

## Tools: 4 of 18

`run_snowflake_query, list_objects, describe_object, cortex_search`

Left out: Cortex Analyst and Cortex Agent (a model answers), semantic views, `create_object`, `create_or_alter_object`, `drop_object`. Object kinds are database, schema and table, three of ten.

`run_snowflake_query` takes the engine's SELECT, INSERT, UPDATE and DELETE, and SHOW DATABASES / SCHEMAS / TABLES / CORTEX SEARCH SERVICES, DESCRIBE TABLE, USE [DATABASE | SCHEMA], COMMENT ON, and ALTER TABLE for a comment. INFORMATION_SCHEMA has TABLES and COLUMNS.

## Rules and sources (docs.snowflake.com, read 2026-12-25)

| Rule | Source |
|---|---|
| SQL | `benchmark/sql.py` and its sources |
| A name without double quotes is read in capitals | sql-reference/identifiers-syntax |
| SHOW: LIKE without case, STARTS WITH with it, IN | sql-reference/sql/show-tables |
| Comments on a table or a column | sql-reference/sql/comment, alter-table-column |
| A text longer than VARCHAR(n), or a NULL in a NOT NULL column, is refused | sql-reference/sql/insert, data types |
| Search filters: @eq, @gte, @lte, @and, @or, @not | user-guide/snowflake-cortex/cortex-search/query-cortex-search-service |

## Data a case supplies

`user`, `databases`; maybe `database` and `schema` (the current ones), `search_services`. Names mostly in capitals, as Snowflake holds them.

```json
{"user": "ANA", "database": "SHOP", "schema": "PUBLIC",
 "databases": [{"name": "SHOP", "schemas": [{"name": "PUBLIC", "tables": [
   {"name": "PRODUCTS", "columns": [{"name": "ID", "type": "NUMBER(38,0)", "nullable": false}, {"name": "NAME", "type": "VARCHAR(60)"}, {"name": "PRICE", "type": "NUMBER(10,2)", "comment": "in euro"}],
    "rows": {"file": "001/products.csv"}}]}]}],
 "search_services": [{"service_name": "PRODUCT_SEARCH", "database_name": "SHOP", "schema_name": "PUBLIC", "table_name": "PRODUCTS", "search_column": "NAME", "attributes": ["ID", "PRICE"]}]}
```

## Not documented, and our choice

- An answer is a list of objects by column name; NUMBER with decimals and dates are texts. Two result columns of one name are refused, as one would be lost.
- `cortex_search` finds by words, not by meaning, so a case must not depend on a synonym. The search column is a text.
- SHOW, DESCRIBE and `describe_object` give only what the data has: no owner, no creation time.
- CREATE and DROP are refused: a table the agent is to fill is there, empty. A table whose name starts with a digit needs double quotes.
- No transactions, Time Travel, roles or warehouses.
