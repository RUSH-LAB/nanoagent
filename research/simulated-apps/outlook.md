# Specification: the simulated Outlook

Written 25 December 2026. Nobody signed in, nothing from a cloned repository was run. Built on branch `app-chat`, `apps/outlook/`: one work account's mail and calendar, and its colleagues' free time.

## Connector

**[`Softeria/ms-365-mcp-server`](https://github.com/Softeria/ms-365-mcp-server) 0.208.0** (commit `ab1d5f8`, MIT, LICENSE kept). Its tools are calls to Microsoft Graph, whose rules Microsoft documents page by page. Names and descriptions are copied from the published package.

Changed in its schemas: arguments and fields the app does not support are left out and refused by name; the value `unknown` of `showAs` is left out; `contentBytes` and `isRead` are added, which the connector takes but its schema forgets; a wrong `default: false` of `SendResponse` and `SaveToSentItems` is dropped, since Microsoft's pages say true.

## Tools: 29 of 380

- Mail (15): `list-mail-messages`, `list-mail-folder-messages`, `list-mail-folders`, `get-mail-message`, `list-mail-attachments`, `create-draft-email`, `update-mail-message`, `send-mail`, `send-draft-message`, `reply-mail-message`, `reply-all-mail-message`, `forward-mail-message`, `create-reply-draft`, `move-mail-message`, `delete-mail-message`
- Calendar (11): `list-calendar-events`, `get-calendar-view`, `get-calendar-event`, `create-`, `update-`, `delete-`, `accept-`, `decline-`, `tentatively-accept-` and `cancel-calendar-event`, `get-schedule`
- People (3): `get-current-user`, `get-mailbox-settings`, `list-users`

Left out: the rest of Microsoft 365, mail rules, creating folders, several calendars, shared mailboxes, reading a file: an attachment's content is given only as the base64 the data has.

## Rules and source

All from Microsoft's pages under https://learn.microsoft.com/en-us/graph/, read 25 December 2026.

| Rule | Page |
|---|---|
| 10 mails a page, all folders with Deleted Items; `orderby` with `filter` needs the same properties first | user-list-messages |
| Words alone are looked for in from, subject and body; two of one property are either; UTC dates; newest first | search-query-parameter, KQL |
| Moving, and so deleting, gives a mail a new id | message-move |
| A reply goes to `replyTo`, else `from`; `Comment` or a body, not both | message-reply |
| Only a draft's text and recipients can change; a due date needs a start date | message-update, followupflag |
| Lists give series, views give occurrences; UTC unless `timezone` says | user-list-events, user-list-calendarview |
| Invitations, updates and cancellations go out by themselves; only the organizer cancels | user-post-events, event-update, event-delete, event-cancel |
| An occurrence cannot be moved to the day of its neighbour, or past it | event-update |
| No new time can be proposed when the organizer does not allow it | event-decline |
| 0 free, 1 tentative, 2 busy, 3 out of office | calendar-getschedule |

## Data a case supplies

```json
{"user": {"name": "Dana Swope", "address": "dana@contoso.com", "timeZone": "America/New_York"},
 "people": [{"name": "Priya Patel", "address": "priya@contoso.com", "department": "Finance",
             "busy": [{"start": {"dateTime": "{{+3d}}T09:00:00", "timeZone": "America/New_York"}, "end": {"dateTime": "{{+3d}}T10:00:00", "timeZone": "America/New_York"}}]}],
 "folders": [{"id": "receipts", "name": "Receipts"}],
 "messages": [{"id": "m1", "folder": "inbox", "at": "{{-2d}}T09:14:05", "from": "priya@contoso.com", "to": ["dana@contoso.com"], "subject": "Q3 report", "body": "Can we meet on Monday?", "unread": true}],
 "events": [{"id": "e1", "subject": "Vendor call", "start": {"dateTime": "{{+3d}}T14:00:00", "timeZone": "America/New_York"}, "end": {"dateTime": "{{+3d}}T15:00:00", "timeZone": "America/New_York"},
             "organizer": "priya@contoso.com", "attendees": [{"address": "dana@contoso.com"}]}],
 "notices": []}
```

The docstring lists the optional fields. `at` is by the mailbox's clock. An event without `organizer` is the person's own. A colleague's `busy` leaves out meetings with the person, which are worked out. A verifier finds sent mail in `messages` with folder `sentitems`, and the calendar's own messages in `notices` as {event, kind, to, comment, proposed}. A mail moved from `m1` is `m1.1`: compare `id.split(".")[0]`.

## Not documented, and our choice

| Point | Choice |
|---|---|
| Search | Plain words keep the mails with most of them. AND binds before OR. A property's value may be the beginning of a word. At most 1,000 characters |
| Refused in a search | size, kind, dates in words (today, this month), `<>`, and `filter`, `orderby` or `skip` beside it |
| Filter | and, or, not, comparisons, contains, startswith, endswith, `categories/any`; case is ignored |
| Blank texts, empty lists | Count as left out; an update of one empty list alone empties it, and beside another change a blank for what holds something is refused |
| Reply-all | Leaves the person out |
| A next page | `skiptoken` takes the whole link, with the same search, filter and orderby |
| Bodies | Given as text; HTML is turned into it |
| Mail to oneself | Sent, but arrives nowhere |
| Repeats on the 31st | The last day of a shorter month |
| A series whose time or pattern changes | Loses the changes to its occurrences; attendees' answers are asked again. When only its range changes, both are kept |
| A start or end given as it was, in another zone | No change. A series ends in the zone it starts in |
| Attendees added to or removed from a series | Are so in its changed occurrences too |
| Another attendee of an invitation | Tentative in `get-schedule`, as their answer is not known |
| A private busy time | Shown without subject and location |
| Unanswered, declined, cancelled | Shown as tentative, free, free; a declined event stays |
| Time zones | IANA names and 37 common Windows names; others are refused |
| Longest view, longest schedule | 5 years, 62 days |
