"""A company's job scheduler: its cron jobs, their runs, and changing them.

The six tools and their schemas (connector.json) are those of the scheduler service in https://github.com/claw-eval/claw-eval at
5680b8b1 (MIT, see LICENSE): tasks/T042_scheduled_task_management/task.yaml, served there by mock_services/scheduler/server.py. It is
no product's connector, so its code is the only source for what they answer. As there: a job that is not there is answered with
{"error": ...} as an ordinary result, the list leaves out a job's action and runs, and a change to a job runs nothing.

A cron_expression means what crontab(5) and cron(8) say, read on 2026-12-25 at https://man7.org/linux/man-pages/man5/crontab.5.html
and .../man8/cron.8.html: five fields, minute, hour, day of month, month (or jan to dec), day of week (0 or 7 is Sunday, or sun to
sat); each *, a number, a range, a list, or a step after * or a range; a range does not run backwards. A job runs when either day
field matches if neither contains *, and else when both do. When clocks go forward, a job at a skipped time runs at once after it,
unless it runs hourly or more often, which waits for its next time; when they go back, it is not run twice. (crontab(5) also says a
skipped time never runs; cron(8), which describes the change of clocks itself, is followed.) Random times (~) and nicknames (@daily)
are refused.

Where the service would mislead, or nothing settles it, the choice made here is this:

  * ``next_run`` is worked out from the expression, now or later, and null for a disabled job; the service keeps the one of its data,
    whatever changes. ``last_run``, ``last_status`` and ``error`` are those of the latest run. Now is midnight at the start of the run's
    date in the scheduler's ``time_zone``, which the list shows: expressions are read in it;
  * an expression that is wrong or never comes (30 February), and an update that changes nothing, are refused, where the service says
    updated. Two jobs may have the same name, or run at the same time;
  * status is success, failed or stopped, a job's last (all, too, gives every one); another status, and a tag that no job has, is refused
    with those there are, not answered with an empty list. Neither depends on case;
  * a blank text and an empty list of tags count as not given, so no tool takes a job's last tag away: an update of only that says so;
  * a new job's id is one above the highest there was, and its ``created_by`` the data's ``user``: the service leaves it null;
  * disabling a job drops its last_disable_reason, which was of an earlier time; enabling it does not;
  * a limit of runs below 1 is refused; the total counts all of them.

The data file: ``user``, whose account it is; ``time_zone``, such as Asia/Shanghai; and ``jobs``. JOB and RUN have the fields. Times
have the offset of the time_zone, and runs are before now, latest first. A job's last run, next run and last status are not in the data, but derived.
"""

import json
import re
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from apps import App, ToolError, problem

STATUSES = ("success", "failed", "stopped")
MONTHS, DAYS = "jan feb mar apr may jun jul aug sep oct nov dec".split(), "sun mon tue wed thu fri sat".split()
FIELDS = (("minute", 0, 59, {}), ("hour", 0, 23, {}), ("day of month", 1, 31, {}), ("month", 1, 12, {name: at + 1 for at, name in enumerate(MONTHS)}), ("day of week", 0, 7, {name: at for at, name in enumerate(DAYS)}))
# Every date falls on every day of the week within 40 years, 29 February too, even across a year such as 2100 without one.
AHEAD = 40 * 366

TEXT, TIME = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$"}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


RUN = record({"run_time": TIME, "status": TEXT | {"enum": list(STATUSES)}, "duration_seconds": {"type": "number", "minimum": 0, "maximum": 10**9}}, error=TEXT, notes=TEXT)
JOB = record(
    {
        "job_id": {"type": "string", "pattern": r"^JOB-\d{3,}$"}, "name": TEXT, "cron_expression": TEXT, "action": TEXT, "enabled": {"type": "boolean"},
        "created_by": TEXT, "tags": {"type": "array", "items": TEXT}, "created_at": TIME, "execution_history": {"type": "array", "items": RUN},
    },
    description=TEXT, notes=TEXT, last_disable_reason=TEXT,
)
DATA = record({"user": TEXT, "time_zone": TEXT, "jobs": {"type": "array", "items": JOB}})


def refused(wrong: str) -> ToolError:
    """The service's error, which it gives as an ordinary result."""
    return ToolError(json.dumps({"error": wrong}, ensure_ascii=False), flagged=False)


def times(expression: str) -> list[set[int]]:
    """The numbers each of the five fields allows, a Sunday as 0: a ValueError when the expression is wrong."""
    fields = expression.split()
    if len(fields) != 5:
        raise ValueError("it is not the 5 fields minute, hour, day of month, month and day of week, such as 0 9 * * 1")
    allowed = []
    for field, (name, low, high, names) in zip(fields, FIELDS):
        found = set()
        for part in field.lower().split(","):
            if (form := re.fullmatch(r"(?:(\*)|(\w+)(?:-(\w+))?)(?:/([0-9]{1,4}))?", part, re.ASCII)) is None or form[4] and not (form[1] or form[3]):
                raise ValueError(f"its {name}, {part}, is not *, a number, a range such as 1-5, or a step such as */15")
            ends = [names.get(end) if end in names else int(end) if end.isdigit() and len(end) < 5 else None for end in (form[2], form[3] or form[2]) if end]
            first, last = ends or (low, high)
            if first is None or last is None or not low <= first <= last <= high or form[4] and not int(form[4]):
                raise ValueError(f"its {name}, {part}, is not from {low} to {high}, a range from the lower to the higher, with a step of 1 or more")
            found |= set(range(first, last + 1, int(form[4] or 1)))
        allowed.append(found)
    allowed[4] = {day % 7 for day in allowed[4]}
    return allowed


@lru_cache(2**12)
def next_run(expression: str, today: date, zone: str) -> str:
    """The first time from midnight of ``today`` on that the expression names: a ValueError when it is wrong or never comes."""
    minutes, hours, days, months, weekdays = times(expression)
    fields, there = expression.split(), ZoneInfo(zone)
    either = "*" not in fields[2] and "*" not in fields[4]
    for ahead in range(AHEAD):
        day = today + timedelta(ahead)
        on = [day.day in days, (day.weekday() + 1) % 7 in weekdays]
        if day.month in months and (any(on) if either else all(on)):
            for clock in ((hour, minute) for hour in sorted(hours) for minute in sorted(minutes)):
                at = datetime(day.year, day.month, day.day, *clock, tzinfo=there)
                if real(at):
                    return at.isoformat()
                if len(hours) < 24:
                    while not real(at):
                        at += timedelta(minutes=1)
                    return at.isoformat()
    raise ValueError("it names a day that never comes")


def real(at: datetime) -> bool:
    """Whether the clocks show this time, which they skip when they go forward."""
    return at.astimezone(UTC).astimezone(at.tzinfo).replace(tzinfo=None) == at.replace(tzinfo=None)


class Scheduler(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        try:
            there = ZoneInfo(self.state["time_zone"])
        except (ZoneInfoNotFoundError, OSError) as error:
            raise ValueError(f"the data: there is no time zone {self.state['time_zone']}") from error
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=there)
        self.jobs = {job["job_id"]: job for job in self.state["jobs"]}
        # Kept when a job is deleted, so that no id is used twice.
        self.highest = max([self.highest if hasattr(self, "highest") else 0, *(int(job_id[4:]) for job_id in self.jobs)])
        if len(self.jobs) < len(self.state["jobs"]):
            raise ValueError("the data: two jobs have the same id")
        for job in self.state["jobs"]:
            try:
                next_run(job["cron_expression"], self.today, self.state["time_zone"])
            except ValueError as error:
                raise ValueError(f"the data: {job['job_id']}: its cron_expression, {job['cron_expression']}: {error}") from error
            times_given = [job["created_at"], *(run["run_time"] for run in job["execution_history"])]
            if any(datetime.fromisoformat(at).astimezone(there).isoformat() != at for at in times_given):
                raise ValueError(f"the data: {job['job_id']}: a time does not have the offset of {self.state['time_zone']}")
            made, runs = datetime.fromisoformat(job["created_at"]), [datetime.fromisoformat(run["run_time"]) for run in job["execution_history"]]
            if made > self.now or runs and (runs[0] >= self.now or runs[-1] < made) or any(later <= earlier for later, earlier in zip(runs, runs[1:])):
                raise ValueError(f"the data: {job['job_id']}: its runs are not latest first, between its created_at and the start of the run's date")
            if any("error" in run and run["status"] == "success" for run in job["execution_history"]):
                raise ValueError(f"the data: {job['job_id']}: a run that was a success has an error")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The service takes null for an argument that may be left out, and "5" for 5; a blank one is here as one left out."""
        required = tool["inputSchema"]["required"]
        given = {name: value for name, value in arguments.items() if name in required or value not in (None, "") and not (isinstance(value, str) and value.isspace())}
        if isinstance(limit := given.get("limit"), str) and re.fullmatch("[0-9]{1,9}", limit):
            given["limit"] = int(limit)
        if isinstance(enabled := given.get("enabled"), str) and enabled.strip().lower() in ("true", "false"):
            given["enabled"] = enabled.strip().lower() == "true"
        return given

    def job(self, job_id: str) -> dict:
        if (job := self.jobs.get(job_id.strip().upper())) is None:
            raise refused(f"Job {job_id} not found")
        return job

    def due(self, expression: str) -> str:
        try:
            return next_run(expression, self.today, self.state["time_zone"])
        except ValueError as error:
            raise refused(f"cron_expression: {expression}: {error}") from error

    def expression(self, given: str) -> str:
        """The expression as it is kept, one space between its fields."""
        self.due(given)
        return " ".join(given.split())

    def summary(self, job: dict) -> dict:
        last = job["execution_history"][0] if job["execution_history"] else {}
        return {
            **{name: job[name] for name in ("job_id", "name", "cron_expression", "enabled")}, "last_status": last.get("status"), "last_run": last.get("run_time"),
            "next_run": self.due(job["cron_expression"]) if job["enabled"] else None, "tags": job["tags"],
        }

    def details(self, job: dict) -> dict:
        last = job["execution_history"][0] if job["execution_history"] else {}
        return self.summary(job) | ({"error": last["error"]} if "error" in last else {}) | job

    def written(self, name: str | None, action: str | None, tags: list[str] | None) -> dict:
        """The fields given, checked."""
        for what, texts in (("name", [name]), ("action", [action]), ("tags", tags or [])):
            if any(text is not None and not text.strip(" \t\r\n") for text in texts):
                raise refused(f"{what} must not be blank")
        return {field: value for field, value in (("name", name), ("action", action), ("tags", tags and list(dict.fromkeys(tags)))) if value is not None}

    def scheduler_list_jobs(self, status: str | None = None, enabled: bool | None = None, tag: str | None = None) -> dict:
        jobs = self.state["jobs"]
        if status is not None and (status := status.strip().lower()) != "all":
            if status not in STATUSES:
                raise refused(f"status: {status} is not the status of a job's last run: {', '.join(STATUSES)}, or all")
            jobs = [job for job in jobs if self.summary(job)["last_status"] == status]
        if enabled is not None:
            jobs = [job for job in jobs if job["enabled"] == enabled]
        if tag is not None:
            tags = sorted({tag for job in self.state["jobs"] for tag in job["tags"]})
            if tag.strip().casefold() not in map(str.casefold, tags):
                raise refused(f"No job has the tag {tag}. The tags are: {', '.join(tags)}")
            jobs = [job for job in jobs if tag.strip().casefold() in map(str.casefold, job["tags"])]
        return {"jobs": [self.summary(job) for job in jobs], "total": len(jobs), "time_zone": self.state["time_zone"]}

    def scheduler_get_job(self, job_id: str) -> dict:
        return self.details(self.job(job_id))

    def scheduler_create_job(self, name: str, cron_expression: str, action: str, enabled: bool = True, tags: list[str] | None = None) -> dict:
        fields = self.written(name, action, tags) | {"cron_expression": self.expression(cron_expression)}
        job = {
            "job_id": f"JOB-{self.highest + 1:03}", "enabled": enabled, "created_by": self.state["user"],
            "tags": [], "created_at": self.now.isoformat(), "execution_history": [], **fields,
        }
        self.state["jobs"].append(job)
        return {"status": "created", "job": self.details(job)}

    def scheduler_update_job(
        self, job_id: str, enabled: bool | None = None, cron_expression: str | None = None, name: str | None = None, action: str | None = None, tags: list[str] | None = None,
    ) -> dict:
        job, fields = self.job(job_id), self.written(name, action, tags or None)
        if cron_expression is not None:
            fields["cron_expression"] = self.expression(cron_expression)
        if enabled is not None:
            fields["enabled"] = enabled
        if tags == [] and not fields:
            raise refused("tags: a job's last tag cannot be removed here; give the tags it should have")
        if all(job[field] == value for field, value in fields.items()):
            raise refused(f"Nothing to change: {job['job_id']} is already so" if fields else "Nothing to change: give enabled, cron_expression, name, action or tags")
        if job["enabled"] and enabled is False:
            job.pop("last_disable_reason", None)
        job.update(fields)
        return {"status": "updated", "job": self.details(job)}

    def scheduler_delete_job(self, job_id: str) -> dict:
        job = self.job(job_id)
        removed = self.details(job)
        self.state["jobs"].remove(job)
        return {"status": "deleted", "job": removed}

    def scheduler_job_history(self, job_id: str, limit: int = 10) -> dict:
        job = self.job(job_id)
        if limit < 1:
            raise refused(f"limit: {limit} is not a number of runs, 1 or more")
        runs = job["execution_history"]
        return {"job_id": job["job_id"], "history": runs[:limit], "total": len(runs)}
