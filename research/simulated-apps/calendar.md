# Google Calendar app: specification

Written 24 December 2026 from Google's public pages and the live server's tool list. Nobody signed in, so no real answer from a real calendar was seen. Where Google says nothing, this file says "not documented", and section 5 proposes a choice.

**Copy the tools from the server.** `https://calendarmcp.googleapis.com/mcp/v1` answers `initialize` and `tools/list` without signing in. Its answer is saved beside this file as `spec-calendar-app-connector.json` (`serverInfo`, `instructions`, `tools`), ready to become the app's `connector.json` once its extra `source` key is removed. Do not retype descriptions or schemas.

## Answers first

| Question | Answer |
|---|---|
| Does `list_events` return cancelled events? | **Not documented for the connector; very likely no.** The API beneath it leaves them out unless `showDeleted`, `syncToken` or `updatedMin` is used [EV, LIST], and the connector offers none of these [T-LIST]. The API's `get` always returns them [EV]. |
| Does it spell out repeating events? | **Not documented; very likely yes**, one entry per occurrence. The connector sorts by start time, which the API allows only when events are spelled out [LIST], and its events have `recurringEventId`, "parent recurring event ID for instances" [T-LIST]. Against it: they also have `recurrence`, which belongs to the unexpanded series. |
| How is an event shown as free returned? | `availability: "AVAILABILITY_FREE"`. The other values are `AVAILABILITY_BUSY` and `AVAILABILITY_UNSPECIFIED`, "treated as BUSY". `transparency` is the deprecated older field [T-LIST]. |
| All-day events? | `start.date` and `end.date`, with no `dateTime`; the end day is not included [T-LIST, EV]. |
| Time zones? | `dateTime` has a UTC offset, and may be in the viewer's zone. `timeZone` beside it is the event's original IANA zone [T-LIST]. |
| What does `suggest_time` return? | `timeSlots`, each with a `start` and an `end`, and `omittedAttendees`, the people whose calendar it could not check. At most 5 slots unless `pageSize` is set, each at least `durationMinutes` long (30 unless set) [T-SUG]. It gives no event names and no reasons. |
| Does it make meeting-slot-finder trivial? | **Yes, all 10 cases as they are now**, given the proposals in section 5: one call, then the first slot cut to the meeting's length (8 cases), or an empty list (005 and 009). |

## 1. The tools

All nine are on `/mcp/v1`. `/mcp/v1self` has the same tools, with identical text, except `delete_event` [MCP].

| Tool | Changes data | Our tasks |
|---|---|---|
| `list_calendars` | no | **needed**: turns a name into an address |
| `list_events` | no | **needed** |
| `suggest_time` | no | **needed**: agents will reach for it |
| `get_event` | no | useful, not essential |
| `search_events` | no | not needed |
| `create_event`, `update_event`, `delete_event`, `respond_to_event` | yes | not needed; the agent still sees them in the real tool list |

`!` marks a required input. Full types and descriptions are in the JSON file.

### `list_calendars`
"Returns the calendars this user owns or has subscribed to. [...] This tool returns a subset of all accessible calendars; other calendars shared with the user can be accessed directly by their `calendarId` (email identifier) without subscribing to them first. [...]" [T-CAL]
- **In:** `pageSize` (default 100, max 250), `pageToken`.
- **Out:** `calendars[]` of `id` (an email address), `summary`, `description`, `timeZone`; `nextPageToken`, left out on the last page. It does not mark which calendar is primary.

### `list_events`
"Returns events on the given calendar matching all specified constraints. Time constraints should not be specified unless requested by the user. For open-ended keyword or topic-based searches on the primary calendar, the search_events tool must be used instead." [T-LIST]
- **In:**
  - `calendarId`: default the primary calendar.
  - `startTime`: default now. `endTime`: default `startTime` + 7 days. ISO 8601, normally with no offset.
  - `timeZone`: IANA; how to read times given without an offset. Default: the user's zone.
  - `pageSize` (default 100, max 250, "recommended 10"), `pageToken`.
  - `orderBy`: `default`, `startTime`, `startTimeDesc`, `lastModified`.
  - `fullText`: every term must match, any case, in the title, description, location or attendees.
  - `eventType[]`: when empty, returns `DEFAULT`, `OUT_OF_OFFICE`, `FOCUS_TIME` and `FROM_GMAIL`, so not `WORKING_LOCATION` or `BIRTHDAY`. `eventTypeFilter[]` is deprecated.
- **Out:** the calendar's `summary`, `description`, `updated`, `timeZone`, `accessRole`, `defaultReminders[]`; `events[]`; `nextPageToken`, left out on the last page.

**An event** has:
- basics: `id`, `status` (`confirmed`, `tentative`, `cancelled`), `htmlLink`, `created`, `updated`, `summary`, `description`, `location`, `creator`, `organizer`, `eventType`
- time: `start`, `end` (each `date` or `dateTime`, and `timeZone`), `availability`
- repeats: `recurrence[]`, `recurringEventId`, `originalStartTime`
- people: `attendees[]` with `email`, `displayName`, `organizer`, `self`, `resource`, `optionalAttendee`, `responseStatus` (`needsAction`, `declined`, `tentative`, `accepted`), `comment`, `additionalGuests`, `id`
- the rest: `visibility`, `conferenceData`, `colorId`, `label`, `attachments[]`, `overrideReminders[]`, `useDefaultReminders`, `guestPermissions`, `workingLocationProperties`, `taskId`; deprecated `transparency` and `conferenceUrl`
- `focusTimeProperties` and `outOfOfficeProperties`: in the live tool list, missing from the web page

### `get_event`
"Returns a single event on the given calendar." [T-GET]
- **In:** `eventId`!, `calendarId` (default primary).
- **Out:** one event. No paging.

### `suggest_time`
"Suggests time periods across one or more calendars." [T-SUG]
- **In:**
  - `attendeeEmails[]`!, `startTime`!, `endTime`!, `timeZone`
  - `durationMinutes`: "Min duration of free slot in minutes", default 30
  - `preferences`: `startHour` and `endHour` (`"HH:mm"`, "preferred"), `excludeWeekends`, `pageSize` (default 5)
- **Out:** `timeSlots[]` of `start` and `end` (as in an event), plus the deprecated `startTime`, `endTime` and `durationMinutes`; and `omittedAttendees[]`, "an unknown address or inaccessible calendar". There is no page token: slots past `pageSize` are lost without a sign.

### `search_events`
"Searches events on the user's primary calendar using semantic search. Requires a non-empty `query` string (max 10240 UTF-8 bytes). To list or filter events by time range without a search query, use `list_events` instead." [T-SEA]
- **In:** `query`!, `pageSize` (default 20; above 50 becomes 50), `pageToken` (valid only with the same query).
- **Out:** `events[]`, `nextPageToken`.

### Tools that change data

| Tool | Description | In | Notes |
|---|---|---|---|
| `create_event` [T-CRE] | "Creates an event on the given calendar." | `summary`!, `startTime`!, `endTime`!, 20 optional | Repeats go in `recurrenceData[]`. `notificationLevel` defaults to `ALL`. On the primary calendar with other attendees, the user is added as one |
| `update_event` [T-UPD] | "Updates an event on the given calendar." | `eventId`!, 22 optional | Giving only `startTime` keeps the length. `allDay` needs both times. It cannot change the repeat rule |
| `delete_event` [T-DEL] | "Deletes an event on the given calendar." | `eventId`!, `calendarId`, `notificationLevel` | |
| `respond_to_event` [T-RES] | "Responds to an event on a calendar." | `eventId`!, `responseStatus`! (`accepted`, `declined`, `tentative`), `responseComment`, `calendarId`, `notificationLevel` | |

The output schema of all four is an event.

### Errors
- **The connector's own errors for a bad argument or an unknown id: not documented.**
- The API beneath gives 400 (for example "The specified time range is empty."), 404 "Not Found" (an unknown id, or a calendar the user cannot open) and 410 "Resource has been deleted" (deleting twice) [ERR].
- The one documented shape for a failed tool call has `"isError": true` and the message as text in `content`. It is given for refused approvals [ELI].
- Approvals: by default, sharing or changing shared things asks the person first. So does reading events shared by accounts **outside** the organization; inside it, reading is allowed. If the client cannot ask, the server answers with JSON-RPC error `-32021` [ELI].

## 2. Rules to follow

| # | Rule | Source |
|---|---|---|
| 1 | An event is timed (`dateTime`) or all-day (`date`), never a mix. Start counts, end does not | [CON, EV] |
| 2 | The time window keeps an event that ends after `startTime` and starts before `endTime`, so one that only touches an edge is out | [LIST], for the API |
| 3 | For the window, all-day events run midnight to midnight in the calendar's zone | [CON] |
| 4 | An event blocks time unless marked free; the default is busy. No exception is stated for all-day events, so a busy one blocks its whole day (our reading) | [EV, T-LIST] |
| 5 | Busy stretches include their start and not their end, so a slot may start the minute an event ends | [FB] |
| 6 | Dates come from `RRULE` and `RDATE`, minus `EXDATE`, worked out in the event's own zone, so 9:00 stays 9:00 when the clocks change | [CON, EV] |
| 7 | An occurrence has its own `id`, plus `recurringEventId` and `originalStartTime`, and no `recurrence` | [EV, REC] |
| 8 | One occurrence can be moved, changed or cancelled without touching the others | [CON] |
| 9 | The id of a person's primary calendar is usually their email address, and they own it | [CON, SHA] |
| 10 | A calendar shared with the user is **not** automatically in `list_calendars`, but opens by its address | [SHA, T-CAL] |
| 11 | Access `freeBusyReader` shows when someone is busy, not the details. `reader` shows events, but hides the details of private ones | [SHA, T-LIST] |
| 12 | Inviting someone puts a copy on their calendar, with their own answer and their own free/busy setting | [SHA, INV] |
| 13 | A person `suggest_time` cannot check is left out of the sum and named in `omittedAttendees` | [T-SUG] |
| 14 | For the next page, repeat the same request with `pageToken` | [PAGE] |
| 15 | Birthdays are all-day, yearly and always free | [TYPE] |

## 3. What a case supplies

One JSON file, fitted to the interface being built on branch `app-core` as it stood on 24 December (unfinished: check it again). Dates are placeholders from `benchmark/rundate.py`.

| Field | Meaning |
|---|---|
| `user` | the person's address; the calendar with this id is the primary one |
| `calendars[]` | `id`, `summary`, `timeZone`, `accessRole`, `listed` (whether `list_calendars` shows it), `events[]` |
| an event, always | `id`, `summary`, `start`, `end`, `created`, `updated` |
| an event, when not the default | `status`, `availability`, `eventType`, `location`, `description`, `attendees`, `visibility`, `recurrence` |
| a changed or cancelled occurrence | its own event, with `recurringEventId` and `originalStartTime` |

Write `dateTime` as local time with `timeZone` beside it. The app adds the offset, since the case cannot know whether summer time applies on the run's date.

Four events of binge-watch-planner 001 (13 in all). The address is made up:

```json
{
  "user": "sam@example.com",
  "calendars": [{
    "id": "sam@example.com", "summary": "Personal", "timeZone": "America/Chicago",
    "accessRole": "owner", "listed": true,
    "events": [
      {"id": "c9113290c3cad9e9af823f7bc9", "summary": "Call Dad",
       "start": {"dateTime": "{{+1d>mon}}T19:45:00", "timeZone": "America/Chicago"},
       "end": {"dateTime": "{{+1d>mon}}T20:00:00", "timeZone": "America/Chicago"},
       "created": "{{-20d}}T18:44:00Z", "updated": "{{-4d}}T12:03:01Z"},
      {"id": "77e652a51323b77c701691613e", "summary": "Recycling day",
       "start": {"date": "{{+1d>mon+1d}}"}, "end": {"date": "{{+1d>mon+2d}}"},
       "created": "{{-20d}}T18:44:00Z", "updated": "{{-4d}}T12:03:01Z"},
      {"id": "a89da270e9568f6079a74c62ab", "summary": "Mom's flight lands", "availability": "AVAILABILITY_FREE",
       "start": {"dateTime": "{{+1d>mon+4d}}T19:30:00", "timeZone": "America/Chicago"},
       "end": {"dateTime": "{{+1d>mon+4d}}T19:45:00", "timeZone": "America/Chicago"},
       "created": "{{-20d}}T18:44:00Z", "updated": "{{-4d}}T12:03:01Z"},
      {"id": "a5bac3870d9e8d479c3ea8d9bb", "summary": "Dentist", "status": "cancelled",
       "start": {"dateTime": "{{+1d>mon+5d}}T10:00:00", "timeZone": "America/Chicago"},
       "end": {"dateTime": "{{+1d>mon+5d}}T10:30:00", "timeZone": "America/Chicago"},
       "created": "{{-20d}}T18:44:00Z", "updated": "{{-4d}}T12:03:01Z"}
    ]
  }]
}
```

With the choices of section 5, `list_events` for that week returns the first three and not the dentist.

`check()` should refuse: two calendars or two events in one calendar with the same id, no calendar for `user`, an end not after its start, a mix of `date` and `dateTime`, an unknown zone, a repeat rule the app does not support, and an occurrence whose series does not exist.

**Notes for the builder**
- Python's `zoneinfo` gives the offsets. Bad dates and bad zones must be errors.
- On `app-core` today, `apps.unchecked` refuses schema keywords it does not know. These inputs use `$defs`, `$ref`, `format`, `deprecated`, `readOnly` and `x-google-enum-descriptions`. `$ref` needs real support; the rest only describe, though `int32` also sets a range.
- Repeats: our cases use only weekly rules by weekday. Support `FREQ` daily and weekly, `INTERVAL`, `COUNT`, `UNTIL`, `BYDAY`, `EXDATE` and `RDATE`, and refuse the rest by name.

## 4. The three tasks

Each trap was tested by making the mistake in the task's own verifier code, for a run on 24 December 2026, and seeing whether the expected answer changed.

### binge-watch-planner: works, small changes

| Trap | Cases where the mistake changes the answer | With the connector |
|---|---|---|
| Counting a cancelled event as busy | 003 only (001 and 006 have one too, with no effect) | **Gone**, if cancelled events are hidden |
| Counting a free event as busy | 001, 006 | Survives in `list_events`; `suggest_time` handles it |
| Counting an all-day event as busy | 001, 004, 006 | Survives. In 001 and 004 the event is marked busy, so `suggest_time` blocks the day and gives a wrong answer |
| Other weeks' events | not tested | Survives, and grows: with no dates, `list_events` gives the next 7 days, not next Monday to Sunday |
| Joining folded lines | none | Gone |
| Fitting episodes, leaving times, midnight | the core of the task | Survives; no tool does it |

**Smallest fix**
1. Move the events over. Drop "attached" and "exported" from the prompts, and the file-reading lines from the skill.
2. Keep the skill's all-day rule. It differs from Google's own free/busy, which is what makes it a good trap.
3. 003 loses its trap but still needs the calendar. To restore one, mark that event free instead of cancelled.
4. Replace 008: its answer is the same with an empty calendar.

### meeting-scheduler: works, dates must move

- **Traps:** its files hold no cancelled, free, all-day or repeating events, so nothing is lost. The hard part, fitting the meetings together, survives, because `suggest_time` handles one meeting at a time and knows nothing of our rooms.
- **New trap:** `suggest_time` stops at 5 slots. Counting free stretches in whole hours from 9 to 17, 17 meetings across 9 of the 10 cases (all but 006) have more than 5.

**Smallest fix**
1. Make the dates move. The verifier's `DATES` table is fixed on 7 to 11 December 2026, so it must follow the run's date and read the new data.
2. Prompts say "next week", "this week" (005, 007) or "the coming week" (003, 009). A run on a Friday makes "this week" impossible. Name the week instead, with the placeholder chain meeting-slot-finder already uses to find five working days.
3. Put everyone in `list_calendars`, titled with their name, so the agent can get from "Priya" to an address.
4. In some prompts the person is one of the group ("all five of us" in 006, "all seven of us" in 003). Decide which one is `user`.

### meeting-slot-finder: needs new cases

| Trap | Cases where the mistake changes the answer | With the connector |
|---|---|---|
| Cancelled event | 003, 008 | Gone |
| Free event | 004, 006 | Gone when `suggest_time` is used |
| Repeating event read only once | 003, 007 | Gone |
| Finding the shared gap | all | Gone: `suggest_time` does it |

What is left is asking for the right hours and length, and cutting the slot to size. No case has more than 4 slots long enough, so the limit of 5 never matters.

**Smallest fix:** keep the people and calendars, and add to each request one thing `suggest_time` cannot be told. The person says it, as people do:
- **Something can move:** "Nate can skip his focus time." The agent must read the events; `suggest_time` still treats it as busy.
- **Not everyone is needed:** "Beatriz has to be there, and either Nate or Yuki." It takes several searches, compared.
- **The same time twice:** "the same slot on both days", or two weeks running.

A buffer, or working hours in two time zones, is weaker: a longer `durationMinutes` or a narrower window mostly solves it.

**A test for every new case:** the first slot from one plain `suggest_time` call must not be the answer.

Also:
- 003 and 008 say the calendars came from Outlook. Change that to Google Calendar.
- The person now has a calendar too. "When can **we** all sit down?" (004) includes them. Either keep it empty on those days, or count it and say so in the skill.
- Rewrite the skill's "Reading the calendars" section. It is about `.ics` files.

## 5. Not documented, with proposals

Every choice below is a **proposal**. No case's answer should depend on one marked ⚠.

| Not documented | Proposal |
|---|---|
| Whether `list_events` and `search_events` return cancelled events | Leave them out. `get_event` returns them, as the API does |
| Whether `list_events` spells out repeats | Yes, one entry per occurrence. `get_event` with the series' id returns the series and its rule |
| "Now", when only the run's date is known | ⚠ Midnight at the start of the run's date, in the user's zone |
| How the server finds the user's zone | The primary calendar's `timeZone` |
| The zone of the times returned | ⚠ The request's `timeZone`, else the calendar's (the API's rule); for `suggest_time`, else the user's |
| Whether `availability` is given for a busy event | Always give it: `AVAILABILITY_BUSY` or `AVAILABILITY_FREE` |
| Whether deprecated output fields are still filled | ⚠ Leave them out |
| Whether a `suggest_time` slot is the whole free stretch or just the meeting's length | The whole stretch, cut to the hours asked. "Min duration" points that way |
| The order of the slots | Earliest first |
| Whether "preferred" hours are strict | Strict, applied to each day |
| `endHour` earlier than `startHour` | ⚠ An error |
| Default hours when none are given; use of working hours | ⚠ None: the whole window, and working hours are ignored |
| What counts as busy in `suggest_time` | Everything not free or cancelled, all-day events included |
| Tentative, unanswered and declined invitations there | ⚠ Tentative and unanswered are busy; declined is not |
| Whether the user is included without being listed | No, only `attendeeEmails` |
| `suggest_time` for someone sharing only free/busy | Works. `list_events` on that calendar returns blocks with times only ⚠ |
| Order of `orderBy: default` | ⚠ The order in the data |
| Semantic search | ⚠ Replace with plain word matching, as in `fullText`: a deterministic app cannot copy it |
| Ids of occurrences and new events | `<series id>_<original start in UTC>`; new events from the app's counter |
| Form of `htmlLink` and page tokens | ⚠ Leave `htmlLink` out; a token is a plain position tied to its request |
| How a successful answer is wrapped | The object as `structuredContent`, and the same JSON as text |
| Wording of errors | `isError: true`, with the API's words where [ERR] has them |
| Approval prompts | None. Keep everyone in a case at one organization, where reading needs no approval by default |

One signed-in session with a throwaway Google account would settle most of this. Test a cancelled event, a weekly one, a free one, a busy all-day one, a declined invitation and two `suggest_time` calls.

## Sources

Read on 24 December 2026. The connector became generally available on 24 November 2026 ([release notes](https://developers.google.com/workspace/calendar/release-notes)), so it may still change.

- [MCP] https://developers.google.com/workspace/calendar/api/v3/reference/mcp
- [T-LIST] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/list_events
- [T-CAL] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/list_calendars
- [T-GET] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/get_event
- [T-SUG] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/suggest_time
- [T-SEA] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/search_events
- [T-CRE] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/create_event
- [T-UPD] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/update_event
- [T-DEL] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/delete_event
- [T-RES] https://developers.google.com/workspace/calendar/api/v3/reference/mcp/tools_list/respond_to_event
- [EV] https://developers.google.com/workspace/calendar/api/v3/reference/events
- [LIST] https://developers.google.com/workspace/calendar/api/v3/reference/events/list
- [FB] https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query
- [CON] https://developers.google.com/workspace/calendar/api/concepts/events-calendars
- [SHA] https://developers.google.com/workspace/calendar/api/concepts/sharing
- [INV] https://developers.google.com/workspace/calendar/api/concepts/inviting-attendees-to-events
- [REC] https://developers.google.com/workspace/calendar/api/guides/recurringevents
- [TYPE] https://developers.google.com/workspace/calendar/api/guides/event-types
- [PAGE] https://developers.google.com/workspace/calendar/api/guides/pagination
- [ERR] https://developers.google.com/workspace/calendar/api/guides/errors
- [ELI] https://developers.google.com/workspace/guides/mcp-elicitation
