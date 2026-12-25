# Spec: the app `todoist`

One person's Todoist, behind Doist's own connector. Covers Todoist and Claw-Eval's to-do service.

## Connector

`@todoist/mcp` 26.4.0, https://github.com/Doist/todoist-ai (now todoist/todoist-mcp), commit 66f63139, MIT. It is the maker's own. The hosted
server answers tools/list with 401 without an account, but every tool is in the public source (55 of them; 22,889 downloads a month).
`connector.json` is generated from that source. What is not here is left out of it, arguments, answers and descriptions alike: workspaces, folders,
templates, icons, isUncompletable, a label's order, `*` in names. An argument left out is refused by name.
Results are JSON (text and structuredContent). A batch tool never fails as a whole: it returns `failures`, one an item.

## Tools: 21 of 55

- tasks: add-tasks, find-tasks, find-tasks-by-date, find-completed-tasks, update-tasks, reschedule-tasks, complete-tasks, uncomplete-tasks
- projects: add-projects, find-projects, update-projects, project-management
- sections: add-sections, find-sections
- labels: add-labels, find-labels
- comments: add-comments, find-comments
- any: delete-object, user-info, find-project-collaborators (the only tool that says who an id is)

Left out: fetch-object, workspaces, folders, saved filters, reminders, templates, attachments' contents, activity log, statistics, health, status, reordering,
moving projects, renaming sections and labels, editing comments, assigning in bulk, import and export, search and fetch (made for ChatGPT).
Claw-Eval's list, get, create, update and delete map to find-tasks (list and get), add-tasks, update-tasks or complete-tasks, delete-object.
A saved filter named in find-tasks is answered as one that is not there.

## Rules and where they come from

Developer documentation (developer.todoist.com/api/v1/):
- closing a task completes it and its subtasks; a recurring one moves to its next date, and its subtasks keep their status
- reopening a task reopens its completed ancestors and puts it at the end of its list
- a task moves to one of: project, section, parent, and becomes the last there
- deleting a project, section or task deletes what is in it; deleting a label takes it off the tasks
- archiving a project archives its sub-projects; unarchiving brings back that project alone, as a root project, last
- a due date is a day, or a day and time without a zone

Help pages (todoist.com/help):
- dates in words; "next Friday" is that of the following week; "next week" is Monday; "this weekend" is Saturday
- a new date or time for one occurrence is for that one only: fixed days go on as before, "every 3 days" counts from the new date
- `every` counts from the task's date and `every!` from the day it is completed; only future dates are scheduled; `ending` is inclusive
- filters: `& | ! ()`, `#project`, `/section`, `@label`; `search:` needs all of its words; `due` looks at the
  deadline when there is no date
- limits: 300 active tasks and 20 sections a project, 5 or 300 projects (free, Pro), 500 labels, lengths; deadlines and durations need Pro

The connector's source: who a name means, who may be assigned, who a comment notifies, page sizes and cursors, the order of a day's
tasks, moves that change nothing, the refusal to overwrite a recurrence, the filter language's keywords.

## Due dates in words that are understood

- today, tonight, tomorrow, yesterday; Friday, on or this Friday, next Friday; this or next weekend; next week, month, year; end of month,
  mid January; in 5 days/weeks/months/years, in a week, +5 days; in 2 hours/minutes; 27th; Jan 27, 27 Jan, Fri Jan 1; 2027-01-27, 2027/01/27, 01/27/2027
- a time: at 10, 3pm, 15:00, noon, morning (9), afternoon (12), evening (19), night (22); alone, it means today
- every day, everyday, week, month, year, weekday, weekend, morning; every 3 days, every two weeks, every other week; every mon, fri; every other fri,
  every 2 weeks on friday; every 2, 15, 27; every month on the 1st; last day; 3rd or last fri; daily ...; every!; with a time, starting, ending
- all else is refused, some of Todoist's own forms too: 01/02/2027 (depends on a setting), zones, every hour, days of the year, first workday, quarters,
  after 3 days, for 3 weeks, 3rd friday jan. Filters refused by name: ##, {date}, comma lists, created, added by, assigned by, uncompletable, a date with a time

## The data a case supplies

```json
{
  "user": {"id": "48213377", "name": "Maya Lindqvist", "email": "maya@example.com", "timezone": "America/Chicago", "plan": "pro"},
  "people": [{"id": "48213901", "name": "Tom Okafor", "email": "tom@example.com"}],
  "projects": [
    {"id": "6Xh2vPq7RwMc4Kd9", "name": "Inbox", "inbox": true},
    {"id": "6Xh2vR5mJ8Tz3Ln6", "name": "House move", "color": "blue", "members": ["48213377", "48213901"]}
  ],
  "sections": [{"id": "6Xh2vW3bN7Qf5Gs8", "project": "6Xh2vR5mJ8Tz3Ln6", "name": "Paperwork"}],
  "labels": [{"id": "6Xh2vY9cD4Hk2Jp5", "name": "calls"}],
  "tasks": [
    {"id": "6Xh2w3tF6Vm8Bx2C", "content": "Cancel the electricity", "project": "6Xh2vR5mJ8Tz3Ln6", "section": "6Xh2vW3bN7Qf5Gs8",
     "priority": "p1", "labels": ["calls"], "due": {"date": "2026-12-28T10:00:00"}, "assignee": "48213901", "added": "2026-12-20T15:30:00Z"},
    {"id": "6Xh2w5gH9Zr4Ny7S", "content": "Water the plants", "project": "6Xh2vPq7RwMc4Kd9",
     "due": {"date": "2026-12-27", "recurring": "every 3 days"}, "added": "2026-11-02T09:00:00Z"}
  ],
  "comments": [{"id": "6Xh2w8kL3Pd6Qv9T", "task": "6Xh2w3tF6Vm8Bx2C", "content": "Account 5521", "posted": "2026-12-21T08:00:00Z", "by": "48213901"}]
}
```

A list's order is the order shown. Tasks may also have description, parent, deadline, duration, assigned_by, added_by, completed; a recurring due date with an end has `until`.
What calls leave is in the same form, and loads again. `occurrences` records each completion of a recurring task, for a verifier.
A task due every other Friday that was moved off its day has `counts_from`, the day it was moved from, and the weeks go on being counted from it.

## Not documented, and my choice

- "Friday" on a Friday is a week later, and "every Friday" set on a Friday starts today
- a day without a year that has passed is next year's; "27th" is the next 27th; a month's end stands in for a day the month lacks
- a recurring task closed after its last date is completed
- `7 days` in a filter is today and the six after; `no date` ignores the deadline
- a filter naming a project or section that is not there is refused, not answered with nothing
- a search needs all its words, or their beginnings, in name or description (the shared `apps.has`), within a project too
- a time the words of a recurring date lack, in the data too, is gone after completion; a date past the end of the recurrence is refused
- a weekly task moved to the day before and completed then is due on its usual day again
- active tasks of an archived project are found by no search, completed ones by find-completed-tasks; none can be changed until it is unarchived
- find-completed-tasks's note, which in the real one sends the agent to the activity log, says that log is not here
- a date with a time zone is refused
- a task moved to a project its assignee is not in loses the assignee

The full list is in the docstring of `app.py`.
