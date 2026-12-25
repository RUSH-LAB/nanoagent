# Specification: the simulated Discord app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-chat`, `apps/discord-server/` (not `discord`: that is a Hermes toolset, and `./run.sh check` refuses it).

## Connector

**[`SaseQ/discord-mcp`](https://github.com/SaseQ/discord-mcp) v1.0.0** (commit `e134c03`, 23 October 2026, MIT, LICENSE kept): 24 of its 82 tools. It signs in as a bot in one server.

| Candidate | Stars, last push | Why not |
|---|---|---|
| hanweg/mcp-discord (the table's), MIT | 169, July 2025 | not maintained; `read_messages` shows no message ids, so what is read cannot be deleted or reacted to |
| cappyeo/discord-mcp, Apache-2.0 | 190, December 2026 | less used |
| Discord's own | none found | |

`connector.json` is written from its annotations as Spring AI 2.0.0-M4, which it uses, lists them. Answers are JSON texts in quotes, as Spring AI sends them.

## Tools

| Tools | Change data |
|---|---|
| `read_messages`, `search_messages`, `get_message`, `read_private_messages` | no |
| `send_message`, `edit_message`, `delete_message`, `add_reaction`, `remove_reaction`, `send_private_message` | yes |
| `get_server_info`, `list_channels`, `get_channel_info`, `list_active_threads`; `create_text_channel` | no; yes |
| `search_members`, `get_member_by_id`, `list_roles`; `assign_role`, `remove_role` | no; yes |
| `list_guild_scheduled_events`, `get_guild_scheduled_event_users`; `create_guild_scheduled_event`, `edit_guild_scheduled_event` | no; yes |

Left out: kicks, bans and time-outs, permissions, webhooks, invites, emojis, forum settings, voice, attachments. The connector itself cannot reply to a message, show reactions, or tell an event's place in its list.

## Rules and sources (discord/discord-api-docs at `391bea7`, read 25 December 2026)

| Rule | Source |
|---|---|
| An id holds the time it was made | reference, Snowflakes |
| Messages newest first, 1 to 100, before, after or around an id | resources/message |
| 2,000 characters; only the author edits; deleting another's needs MANAGE_MESSAGES | resources/message |
| Permissions are those of all roles together; ADMINISTRATOR has all; a bot gives and takes only roles below its highest | topics/permissions |
| Event limits, needed fields, and which status follows which | resources/guild-scheduled-event |
| Order of channels and events, checks and error words | JDA 6.4.1, the connector's library |

## Data a case supplies

The docstring of `app.py` tells every field. Times are UTC, all the agent sees: a prompt that names an hour must tell its time zone. A message has a small number as id; the agent sees the long one Discord would give it, made of its time and number.

```json
{"server": {"id": "1100000000000000001", "name": "Board Games", "owner": "1100000000000000003"}, "bot": "1100000000000000002",
 "roles": [{"id": "1100000000000000022", "name": "Helper", "permissions": 17592454488080}, {"id": "1100000000000000023", "name": "Player", "permissions": 0},
           {"id": "1100000000000000001", "name": "@everyone", "permissions": 274879024192}],
 "members": [{"id": "1100000000000000003", "name": "nora.l", "joined": "2023-06-01T10:00:00", "roles": []},
             {"id": "1100000000000000002", "name": "helper", "bot": true, "joined": "2023-06-02T10:00:00", "roles": ["1100000000000000022"]}],
 "channels": [{"id": "1100000000000000033", "name": "sign-ups", "type": "TEXT", "messages": [
     {"id": 1, "at": "{{-3d}}T18:00:00", "from": "1100000000000000003", "text": "Friday: Catan or Azul?"}]}],
 "threads": [], "dms": [], "events": []}
```

## Not documented, and our choice

| Point | Choice |
|---|---|
| Name of a new text channel | Lower case, - for spaces, as the app shows it; last in its category |
| `after` and `around` | `after` gives what follows the id at once; `around` half before, the rest from it on. A blank one counts as left out, though the connector refuses it |
| A reaction or role that is there already, or is not there to remove; an edit that changes nothing | Refused; Discord would say done |
| What is an emoji | The characters of Unicode's emoji blocks; the server's own are not supported |
| Private messages | Everyone takes them but bots and those with `closed_dms` |
| Events over or canceled | Gone from the list and the data |
| `nsfw`, `slowmode`, `position` | Refused by name |
| Channels the bot cannot see | A case leaves them out |
