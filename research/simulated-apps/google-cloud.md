# Specification: the simulated Google Cloud app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-data`, `apps/google-cloud/`, on the shared SQL engine `benchmark/sql.py`. Covers the rows Google Cloud and BigQuery.

## Connector

**Google's own remote MCP servers**, whose tool lists answer without an account: `bigquery.googleapis.com/mcp`, `storage.googleapis.com/storage/mcp`, `logging.googleapis.com/mcp`, `compute.googleapis.com/mcp` (54 tools). Text also on the reference pages, CC BY 4.0. The four are one app. None writes a log entry, which Toolathlon needs: `logging_write_log` is from lockon-n/google-cloud-mcp `7df9ca22` (MIT, LICENSE kept), the server Toolathlon uses.

## Tools: 21

- BigQuery: `execute_sql_readonly, execute_sql, get_query_results, list_dataset_ids, get_dataset_info, list_table_ids, get_table_info`
- Storage: `list_buckets, create_bucket, list_objects, read_object, write_text, delete_object`
- Logging: `list_log_entries, list_log_names, logging_write_log`
- Compute: `list_instances, get_instance_basic_info, start_instance, stop_instance, get_zone_operation`

Left out: storage metadata tools, `read_text`, `delete_bucket`; log buckets and views; `get_job`, `cancel_job`; creating, resizing and deleting machines. Output schemas (very large) and `_meta` are dropped.

## Rules and sources (docs.cloud.google.com, read 2026-12-25)

| Rule | Source |
|---|---|
| SQL | `benchmark/sql.py` and its sources |
| Exact case for datasets and tables; one location a query; INFORMATION_SCHEMA.TABLES and COLUMNS, of a dataset or a location (`region-us`) | bigquery/docs: lexical, locations, information-schema |
| Bucket and object names, locations, prefixes | storage/docs: buckets, objects, locations, list |
| Log filters: NOT, then OR, then AND; no case; missing fields; severities | logging/docs/view/logging-query-language |
| A stopped machine is TERMINATED | compute/docs/instances/stop-start-instance |

## Data a case supplies

`user`, `project`, and any of `datasets`, `buckets`, `logs`, `instances`; the docstring tells every field.

```json
{"user": "ana@acme.com", "project": "acme-prod-1",
 "datasets": [{"datasetId": "shop", "location": "US", "tables": [
   {"tableId": "orders", "schema": [{"name": "id", "type": "INTEGER", "mode": "REQUIRED"}, {"name": "total", "type": "NUMERIC"}], "rows": {"file": "001/orders.csv"}}]}],
 "buckets": [{"bucketName": "promo-1", "location": "US", "timeCreated": "2025-01-01T00:00:00Z", "objects": []}],
 "logs": [{"logName": "projects/acme-prod-1/logs/exam_log", "timestamp": "2025-08-19T11:30:00Z", "severity": "INFO", "insertId": "i1", "resource": {"type": "global", "labels": {}}, "textPayload": "started"}],
 "instances": []}
```

## Not documented, and our choice

- Results have the form of the REST API's `jobs.query`; a TIMESTAMP is `2025-08-19 11:30:00+00`; no bytes processed or billed, also for a dry run.
- After a change a table's rows are a list of objects, NUMERIC and dates as BigQuery's cast to text.
- CREATE, DROP, AI and ML functions, wildcard tables are refused by name, and the two `execute_sql` descriptions no longer name them or `cancel_job`. A case that needs a new table supplies it empty.
- A location in the data is US, EU or lowercase, as us-central1. An empty line in a CSV is refused.
- int64 arguments that Google's schema declares as a string (readOffset, startIndex) are taken only as a string.
- Regular expressions and functions but `log_id` are refused in log filters.
- Machines start and stop at once; a second stop is refused.
- A log exists only with an entry, so one the agent is to find needs one in the data.
