# Specification: the simulated Telegram app

Written 25 December 2026 from the source of an open-source connector and Telegram's own pages. Nobody signed in, no key was used, none of the connector's code was run. Built on branch `app-telegram`, `apps/telegram/`.

## Connector

**[`chigwell/telegram-mcp`](https://github.com/chigwell/telegram-mcp/tree/9b959269fa1cbee048d7388baef57e3ec7d79fc1) v3.5.62** (commit `9b95926`, 24 December 2026, Apache-2.0, LICENSE kept): 25 of its 181 tools.

| Question | Answer |
|---|---|
| Why this one? | The most used one with a licence that allows copying: 2,294 stars, last pushed the day before this was written. It acts as a person's own account |
| Others? | `chaindead/telegram-mcp`: 356 stars, MIT, last push May 2026. `groupultra/telegram-search`: 4,165 stars, AGPL-3.0, an export and search tool |
| MCP-Persona's? | Zapier's Telegram: its tools need an account |
| How was `connector.json` made? | Signatures and docstrings were taken with `ast` and listed by the library it locks (`mcp` 1.30.0, `pydantic` 2.13.4). No function body ran |

## Tools

| Tools | Changes data |
|---|---|
| `get_me`, `list_contacts`, `search_contacts`, `list_chats`, `get_chat`, `get_participants`, `get_admins` | no |
| `list_messages`, `search_messages`, `search_global`, `get_message_context`, `get_pinned_messages`, `get_message_reactions` | no |
| `send_message`, `reply_to_message`, `forward_message`, `edit_message`, `delete_message`, `pin_message`, `unpin_message`, `mark_as_read`, `send_reaction` | yes |
| `add_contact`, `create_group`, `invite_to_group` | yes |

Left out though a benchmark or an errand may ask: `list_calls` and `delete_chat_history` (DTap has both), `send_scheduled_message`, `create_poll`, `leave_chat`, `remove_user`, `mute_chat`, `archive_chat`, `remove_reaction`, and all tools for files. DTap's `make_call` has no counterpart: the connector cannot call.

## Rules and sources (core.telegram.org unless another is named; read 25 December 2026)

| Rule | Source |
|---|---|
| Private chats and basic groups number their messages together, a supergroup or channel its own; a basic group has at most 200 members | api/channel |
| A text has at most 4,096 characters, a caption 1,024, a title 128 | bots/api; api/config |
| Any message of a private chat can be deleted, for both sides; in a group only one's own, but an admin may delete all | telegram.org/faq |
| A group may keep members, not admins, from sending, pinning, inviting | constructor/chatBannedRights; api/rights |
| No limit on editing in a channel, for its admins | telegram.org/tour/channels |
| Nor in Saved Messages, or in a supergroup for whoever may pin; a forwarded message is never edited | Telegram Desktop at `ee5819b`, `canEditMessagesIndefinitely`, `canBeEdited` |
| A text or name is read without the spaces around it and its control and invisible characters; the state keeps it as sent | the connector's `sanitize.py` |
| A protected chat's messages cannot be forwarded | method/messages.forwardMessages |
| One reaction to a message without Premium, of a list of 73; a channel does not tell who reacted | api/config; bots/api; method/messages.getMessageReactionsList |
| A number shows once one has it. Adding someone by username does not show theirs | telegram.org/faq; api/contacts |
| People who are no contacts can be found by username | telegram.org/faq; method/contacts.search |
| A failure is an ordinary answer (no `isError`), except in `get_participants`; dates are days in UTC; `list_messages` with `from_date` starts at the oldest | the connector's source |

## Data a case supplies

The docstring of `app.py` tells every field. Times are UTC, all the agent sees: when a case asks about days, its messages stay further from midnight UTC than the user's UTC offset. A post in the user's own channel names who posted it (`by`); a message's id is at most 10^9 and a basic group's at least -10^11, but for what the run itself makes. No case should turn on `refuses_invites`: `invite_to_group` says "not added" and the id, never why.

```json
{"user": {"id": 500100200, "first_name": "Nora", "last_name": "Lindqvist", "username": "noralind", "phone": "13125550100"},
 "users": [{"id": 500100201, "first_name": "Ben", "last_name": "Okoye", "username": "benokoye", "phone": "13125550102", "contact": true},
           {"id": 500100204, "first_name": "Priya", "username": "priya_r", "hidden_phone": "13125550104"}],
 "chats": [{"id": 500100201, "read_to": 11, "messages": [
              {"id": 11, "at": "{{-2d}}T08:14:05", "from": 500100201, "text": "Deposit is $1,400"},
              {"id": 14, "at": "{{-1d}}T18:00:00", "from": 500100201, "text": "Signed?", "reply_to": 11}]},
           {"id": -4021, "type": "group", "title": "Spring trip", "members": [500100200, 500100201, 500100204], "admins": [500100201], "members_cannot": ["pin"],
            "messages": [{"id": 12, "at": "{{-2d}}T09:00:00", "from": 500100204, "text": "Due Friday", "pinned": true}]},
           {"id": -1001234567891, "type": "channel", "title": "City News", "username": "citynews", "member_count": 5321, "admins": [], "messages": []}]}
```

What is sent, created or added has the same form, so the state after a run is such a file too.

## Not documented, and our choice

| Point | Choice |
|---|---|
| How a search matches | Every word of the query, by its beginning or as the shared `apps.hits` compares words, "in quotes" word for word; newest first, as Telegram lists by time and does not rank |
| How long a message can be edited, in private chats, basic groups, and supergroups where the user may not pin | 48 hours. Telegram says there is a limit, and gives 48 hours only for bots |
| `**bold**` in `edit_message` | Kept as typed; the connector would format it |
| Rights in a channel | An admin may do all; nobody else may post, or see members and admins |
| Things the connector would answer as done | Refused: unknown messages, pinning twice, the same reaction twice, a limit below 1, an unknown `chat_type`, an empty query |
| A name the connector cannot resolve | It tells the agent to ask the user and save an alias with a tool left out here. The app names the tools that give ids instead |
| Formatting, topics, scheduling, `send_as`, custom emoji | Refused by name |
| Deleted messages, service messages, links | A reply loses its `reply_to`; pins and new members leave no message; `links` and `formatting` are not given |
| When a reaction was made | `null` |
