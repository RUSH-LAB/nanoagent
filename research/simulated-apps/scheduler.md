# Scheduler (Claw-Eval's scheduler service): spec

Connector: https://github.com/claw-eval/claw-eval at `5680b8b1` (MIT, LICENSE kept), tools and schemas copied from `tasks/T042_scheduled_task_management/task.yaml`, behaviour from `mock_services/scheduler/server.py`. No product's connector.

## Tools: 6 of 6
`scheduler_list_jobs`, `scheduler_get_job`, `scheduler_create_job`, `scheduler_update_job`, `scheduler_delete_job`, `scheduler_job_history`.

## Rules
| Rule | Source |
|---|---|
| Unknown job: `{"error": ...}` as an ordinary result; the list omits action and runs; nothing runs | server.py |
| Five fields, names, lists, ranges, steps; either day field if both are restricted, else both | man7.org crontab(5) |
| Clocks forward: a skipped daily job runs at once after the gap; back: not twice | man7.org cron(8) (crontab(5) disagrees on the first) |
| `next_run` derived from the expression in the data's time zone, null when disabled; last_run, last_status, error derived from the latest run | ours; the service never updates its next_run |
| Refused: wrong or never-coming expressions, updates that change nothing, unknown status or tag | ours |
| Blank text or empty tags = not given; id = highest + 1; created_by = the data's user | ours |

## Data
```json
{"user": "Maya Ortiz", "time_zone": "America/Chicago",
 "jobs": [{"job_id": "JOB-001", "name": "daily_backup", "cron_expression": "0 2 * * *", "action": "Back up the database to /backup/db/", "enabled": true,
           "created_by": "ops", "tags": ["backup"], "created_at": "2025-06-15T10:00:00-05:00",
           "execution_history": [{"run_time": "2026-12-24T02:00:00-06:00", "status": "failed", "duration_seconds": 12, "error": "disk full"}]}]}
```
Runs are latest first and before the run's date. Optional: a job's description, notes, last_disable_reason; a run's error, notes. Claw-Eval's `depends_on` is left out: a description can say it.
