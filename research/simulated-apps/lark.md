# Specification: the simulated Lark (Feishu) app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-chat`, `apps/lark/`.

## Connector

**[`larksuite/lark-openapi-mcp`](https://github.com/larksuite/lark-openapi-mcp) v0.5.1** (commit `2192035`, 14 August 2025, MIT, LICENSE kept): Lark's own, 24 of its about 1,400 tools, in its snake case names. `connector.json` is written from its zod schemas as the MCP SDK lists them. 16 of the 24 are MCP-Persona's; for these, descriptions and schemas equal the list that benchmark recorded, word for word.

## Tools

| Tools | Change data |
|---|---|
| `contact_v3_user_batchGetId`, `contact_v3_user_get` | no |
| `im_v1_chat_list`, `_search`, `_get`, `im_v1_chatMembers_get`; `im_v1_chat_create`, `im_v1_chatMembers_create` | no; yes |
| `im_v1_message_list`; `im_v1_message_create`, `im_v1_message_reply` | no; yes |
| `calendar_v4_calendar_primary`, `_list`, `calendar_v4_freebusy_list` | no |
| `calendar_v4_calendarEvent_list`, `_search`, `_get`; `_create`, `_patch`, `_delete`, `_reply` | no; yes |
| `calendar_v4_calendarEventAttendee_list`; `_create`, `_batchDelete` | no; yes |

Refused by name: repeating events, rooms, groups as invitees, attachments, colours, check-in, threads, posts, cards, pictures and files, sync tokens. Not built: documents, tasks, tables, approvals, mail (other rows of the table, or no benchmark's).

## Two identities

As in the connector, `useUAT: true` acts for the person signed in, and without it for the app's bot. The bot sends every message (the connector lets nobody else) and is in every group; the calendars are the person's, so a calendar call without `useUAT` fails and says to set it.

## Rules and sources (open.larksuite.com/document/server-docs, read 25 December 2026)

| Rule | Page |
|---|---|
| Text content, mentions, 150 KB | im-v1/message/create; message-content-description |
| Oldest first, 20 a page, at most 50 | im-v1/message/list |
| A group is the bot's unless `owner_id` is given; public names have 2 characters | group/chat/create |
| Search by group and member names; empty or over 64 characters finds none | group/chat/search |
| Who may change, invite, see invitees, delete | calendar-event/patch, delete; calendar-event-attendee/create, list, batch_delete |
| Visibility, busy or free, and reminders are each person's own: an invitee may change them, and a change is for oneself only | calendar-event/patch |
| Time zone Asia/Shanghai unless given; seconds, not milliseconds | calendar-event/create |
| `page_size` 50 to 1000; a range is not paged | calendar-event/list |
| Search looks at titles, and only at the past month without a range | calendar-event/search |
| At most 90 days | freebusy/list |

## Data a case supplies

The docstring of `app.py` tells every field. Hours are in the company's `timezone`.

```json
{"timezone": "Asia/Shanghai", "me": 1, "app": "Office Assistant",
 "people": [{"id": 1, "name": "Lin Chen", "email": "lin.chen@example.com"}, {"id": 2, "name": "Fang Wang", "email": "fang.wang@example.com"}],
 "chats": [{"id": 1, "name": "Office move", "members": [1, 2], "messages": [
     {"id": 1, "at": "{{-2d}}T09:14:05", "from": 2, "text": "Can we meet about the boxes? <at user_id=\"1\"></at>"}]}],
 "direct": [], "calendars": [],
 "events": [{"id": 1, "summary": "Budget talk", "start": "{{+3d}}T09:30", "end": "{{+3d}}T11:00", "organizer": 2, "invitees": [{"person": 1, "reply": "accept"}]}]}
```

## Not documented, and our choice

| Point | Choice |
|---|---|
| Last day of a whole-day event | Included. Lark's pages do not say; their example has the same date twice |
| A declined event | In no list and not busy, but can be read and replied to |
| An invitation not answered | Busy, and shown as `tentative` |
| The organizer | The first attendee, unless a shared calendar organizes |
| Adding who is there, changing nothing, a `uuid` used before | Refused; Lark may say done |
| The app's own calendar | None here |
| Blank texts, empty lists and objects | Count as left out; they erase nothing |
| A private event on a calendar the person may only read | Refused in the data: Lark hides its details, and does not say what is shown |
| The video meeting's link | Made from the event's number |
| A list cut short in a range | Says `has_more`, without a token |

A person known only by name is found through a group they share (`im_v1_chat_search`, then `im_v1_chatMembers_get`): a case must give an email, a mobile number or such a group.
