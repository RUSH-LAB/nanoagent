---
name: analyze-log
description: Labels one web server log line as access or error and classifies any error text. Use when asked to parse and categorize a single log record.
---

# Analyze log

## Job

You are given one raw web server log line and its declared type: `access` or `error`. Parse it only according to the declared type, never infer it from the line's shape. You can use a shell, Python, or other available tools.

## Access records

For an access record, the line contains, in order: client address, two placeholder hyphens, date-time in square brackets, a quoted request segment, a three-digit HTTP status code, a response size, then two quoted or hyphen fields: the referring page and the client application string.

- The client address is the first token.
- The date-time is inside the square brackets; keep it as written.
- The quoted request segment contains the HTTP method, request path, and HTTP protocol, separated by spaces.
- The HTTP status code is the next token and is a three-digit integer.
- The response size is the next token; if it is a hyphen, output null, otherwise output it as a whole number.
- For the referring page and the client application string, output null when the field is a hyphen; when it is quoted, output the text inside the quotes.
- Leave all error-record values and the error classification as null.

## Error records

For an error record, the line contains, in order: date-time, severity level in square brackets, process id and thread id separated by `#`, a colon, then an optional connection id followed by the error text.

- The date-time is the date and time at the start of the line (`YYYY/MM/DD HH:MM:SS`, two space-separated parts); keep it as written.
- The severity level is the word inside the square brackets.
- The process id is the integer before the `#`. The thread id after the `#` is ignored.
- After the colon, if the next whitespace-delimited token begins with `*` followed by digits, it is the connection id. Output it with the `*` and remove it from the error text. Otherwise the connection id is null.
- The error text is the remainder after the optional connection id. Remove one leading space if present. Keep spelling and case.
- Leave all access-record values as null.

## Error classification

Only for error records, classify the error text by checking in this order, case-insensitively, using the first match:

1. contains `connection refused` → `connection_refused`
2. contains `permission denied` → `permission_denied`
3. contains `no such file or directory` → `file_not_found`
4. contains `timed out` or `timeout` → `timeout`
5. contains `upstream` → `upstream_error`
6. otherwise → `unknown`

## Conventions

- The record kind is exactly `access` or `error` as declared.
- Output parsed whole numbers as whole numbers; output everything else as text, preserving spelling and case.
- Use null for hyphens and for any absent optional parts.
- Do not reformat, round, or timezone-convert any parsed value.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "kind": "<access or error, as declared>",
  "timestamp": <text or null: the date-time exactly as written>,
  "remote_addr": <text or null: client IP for an access log, else null>,
  "method": <text or null: HTTP method for an access log, else null>,
  "path": <text or null: request path for an access log, else null>,
  "protocol": <text or null: HTTP protocol for an access log, else null>,
  "status": <a whole number or null: HTTP status code for an access log, else null>,
  "bytes_sent": <a whole number or null: response size in bytes for an access log, else null>,
  "referer": <text or null: referer for an access log, else null>,
  "user_agent": <text or null: User-Agent for an access log, else null>,
  "level": <text or null: severity level for an error log, else null>,
  "message": <text or null: error text for an error log, else null>,
  "pid": <a whole number or null: process id for an error log, else null>,
  "connection": <text or null: connection id with its * for an error log, else null>,
  "category": <text or null: error classification for an error log, else null>
}
```

Its fields:

- `kind` (text): `access` or `error`, as declared
- `timestamp` (text or null): The date-time exactly as written
- `remote_addr` (text or null): Client IP for an access log, else null
- `method` (text or null): HTTP method for an access log, else null
- `path` (text or null): Request path for an access log, else null
- `protocol` (text or null): HTTP protocol for an access log, else null
- `status` (whole number or null): HTTP status code for an access log, else null
- `bytes_sent` (whole number or null): Response size in bytes for an access log, else null
- `referer` (text or null): Referer for an access log, else null
- `user_agent` (text or null): User-Agent for an access log, else null
- `level` (text or null): Severity level for an error log, else null
- `message` (text or null): Error text for an error log, else null
- `pid` (whole number or null): Process id for an error log, else null
- `connection` (text or null): Connection id with its `*` for an error log, else null
- `category` (text or null): Error classification for an error log, else null
