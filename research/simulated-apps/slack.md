# Slack app: specification

Written 24 December 2026 from the source code of an open-source connector and Slack's public pages. Nobody signed in, nothing was installed or run, and no answer from a real workspace was seen. Where neither the code nor Slack says something, this file says "not documented", and section 6 proposes a choice.

**Copy the tools of `korotovsky/slack-mcp-server` v1.3.0** (MIT, commit `a079b3c`, 15 May 2026). They are saved beside this file as `spec-slack-app-connector.json`: `serverInfo` and 19 `tools`. Before it becomes the app's `connector.json`, remove its two extra keys, `source` and `not_listed_with_an_oauth_token`. Do not retype descriptions or schemas.

The JSON was made by a script from the Go source, in the form the server's MCP library writes it. Checked: it has the 22 tools, 78 arguments, 23 required arguments and 24 defaults that a separate count of the source gives, and `apps.unchecked` on `app-core` accepts all 19 listed schemas. Not checked against a running server.

## Answers first

| Question | Answer |
|---|---|
| Why not Slack's own server? | Its tools cannot be read without an account. `https://mcp.slack.com/mcp` answers both `initialize` and `tools/list` with HTTP 401, `missing_authorization_header` (tried 24 December 2026). Slack's page describes the tools in prose, without schemas [S-MCP]. |
| Why this one? | It is the most used open-source Slack connector still maintained: 292,576 npm downloads from 24 November to 23 December 2026, 1,936 stars. It covers all that was asked: channels, direct messages, threads, search, users, reactions, posting. Its licence allows copying. |
| What about the most downloaded one? | `@modelcontextprotocol/server-slack` (MIT, 821,405 downloads in the same month) is archived. It has 8 tools, with no search and no list of direct messages. |
| How many tools? | **19.** The code has 22; the other three (`saved_list`, `saved_update`, `saved_clear_completed`) are listed only when the server runs on a copied browser session, not on Slack's own sign-in (OAuth). |
| What does it return? | Mostly CSV text with a header line, not JSON. |
| What does it lack? | Creating a channel, inviting people, opening a new DM, editing or deleting a message, scheduling, pins, reminders, uploading (section 4). |
| Do our 60 done tasks need it? | **No, none** (section 5). |

## Three findings that need a decision before building

1. **The gap in section 4 is real.** The connector covers reading and posting, but about half of the operations the benchmarks simulate have no tool. Options:
   - **(a) Build the 19 tools and write cases that fit them. Recommended if (b) is not possible:** it is what an agent with this connector really gets, and it needs nothing from anyone.
   - (b) Have someone with a Slack account save the official server's `tools/list` once, and copy that instead. It is the maker's own, and Slack's page says it can create channels, DMs and group DMs, schedule, pin, list a channel's members, show who reacted, upload files and keep to-dos [S-MCP]. That closes most of the gap. **If someone can do this, it is the better choice, and best done before building.** It takes a sign-in, so I did not.
   - (c) Add tools of our own. Not recommended: they would be no real connector's.
2. **`1d` is a trap with our clock.** The connector counts a "day" from midnight today. Our "now" *is* midnight, so `limit: "1d"` returns nothing but what the agent itself just posted. `7d` is today and the 6 days before. The schema also says `1d` is the default, but the server ignores that: when `limit` is left out it returns the last 50 messages [C-1690, C-2196]. So the app must not use the schema's default (section 3, notes). A case must not depend on an agent choosing between `1d` and nothing.
3. **Some of the connector's own descriptions are wrong.** An agent that trusts them gets an error or an empty answer. The proposal is to copy the behaviour, as real users meet it, and to keep cases off these spots:

| The description says | The code does |
|---|---|
| Dates may be `'July'` | Error: `invalid 'during' date: unable to parse date: July`. `July 2026` works [C-2248] |
| `filter_in_im_or_mpim` takes a `D…` id | Error: `user "D…" not found`. Only a person works: `U…` or `@name` [C-2092] |
| A message's URL as `search_query` returns that message | No code does this; the URL is sent to Slack as words to search [C-1994] |
| `usergroups_list` with `include_users=true` lists the members | The members are never printed [U-21]. So an agent cannot see who is in a group before replacing its members |
| `mentions_only` keeps only channels with a mention | It has no effect with an OAuth token [C-930] |

## 1. The tools

`!` marks a required input. Full descriptions and types are in the JSON file. "Channel" means an id (`C…`, `G…`, `D…`), or `#name`, or `@username` for an existing DM.

| Tool | Changes data | Covers |
|---|---|---|
| `channels_list`, `channels_me` | no | finding channels and DMs |
| `conversations_history` | no | reading a channel or DM |
| `conversations_replies` | no | reading a thread |
| `conversations_search_messages` | no | search |
| `conversations_unreads` | no | what is unread |
| `users_search` | no | finding people |
| `attachment_get_data` | no | reading a file |
| `usergroups_list` | no | mention groups |
| `conversations_add_message` | yes | posting, replying |
| `reactions_add`, `reactions_remove` | yes | reactions |
| `conversations_mark`, `conversations_join`, `conversations_leave` | yes | read state, membership |
| `usergroups_me`, `usergroups_create`, `usergroups_update`, `usergroups_users_update` | yes | mention groups |

By default the server hides posting, reactions and `attachment_get_data`, and refuses `conversations_mark`, until its owner sets `SLACK_MCP_ADD_MESSAGE_TOOL`, `SLACK_MCP_REACTION_TOOL`, `SLACK_MCP_ATTACHMENT_TOOL` and `SLACK_MCP_MARK_TOOL`. **We take all four as set to `true`.**

### `conversations_history`
"Get messages from the channel (or DM) by channel_id, the last row/column in the response is used as 'cursor' parameter for pagination if not empty"
- **In:** `channel_id`!, `limit` (a number as text, or `1d`, `2w`, `3m`), `cursor`, `include_activity_messages` (default false).
- **Out:** CSV, newest first, one row per message:
  `MsgID,UserID,UserName,RealName,Channel,ThreadTs,Text,Time,Permalink,Reactions,BotName,FileCount,AttachmentIDs,HasMedia,Cursor`
  - `MsgID` is Slack's `ts`. `Time` is the same moment in UTC. `Channel` is the id.
  - `ThreadTs` is filled on a message with replies. The replies themselves are not in the list.
  - `Reactions` is `eyes:2|tada:1`: how many, not who.
  - `AttachmentIDs` is `F… (budget.csv)`, several joined by `, `. `Permalink` is empty.
  - `Cursor` is filled only on the last row, when there is more.
- With a `cursor` and no time range, `limit` is ignored and Slack's own page of 100 applies [C-1690, HIST].

### `conversations_replies`
"Get a thread of messages posted to a conversation by channelID and thread_ts, [...]"
- **In:** `channel_id`!, `thread_ts`!, and `limit`, `cursor`, `include_activity_messages` as above.
- **Out:** the same CSV, oldest first, starting with the parent message.

### `conversations_search_messages`
"Search messages in a public channel, private channel, or direct message (DM, or IM) conversation using filters. All filters are optional, if not provided then search_query is required."
- **In:** `search_query`; `filter_in_channel` (`#name` or `C…`), `filter_in_im_or_mpim`, `filter_users_from`, `filter_users_with`, `filter_threads_only`; `filter_date_before`, `_after`, `_on`, `_during`; `limit`, `cursor`.
- **Out:** the same CSV. Here `Channel` is `C… (#name)` and `Permalink` is filled. `Reactions` and `AttachmentIDs` are always empty and `FileCount` is 0, even when the message has them [C-1625].
- The tool only turns its filters into Slack's search words (`in:`, `from:`, `after:` …) and adds them to the query. Slack does the searching.
- `filter_in_im_or_mpim` is ignored when `filter_in_channel` is also given.

### `conversations_unreads`
"Get unread messages across all channels. [...] With OAuth user tokens (xoxp), scans a subset of channels per type (limited by max_channels) — results may be partial on large workspaces. [...]"
- **In:** `channel_types` (`all`, `dm`, `group_dm`, `partner`, `internal`), `include_messages` (default true), `max_channels` (50), `max_messages_per_channel` (10), `mentions_only`, `include_muted`.
- **Out:** a note, an empty line, then CSV. The note is
  `[xoxp token: scanned 5 channels (9 API calls), found 2 with unreads. Muted channel filtering is unavailable with xoxp tokens; results may include muted channels. Results may be incomplete — increase max_channels for broader coverage, or use xoxc/xoxd browser tokens for complete results.]`
  The sentence about muted channels goes when `include_muted` is true. The CSV is the messages, with the channel's name in `Channel`; or, without messages, `ChannelID,ChannelName,ChannelType,UnreadCount,LastRead,Latest`.
- DMs come first, then group DMs, partner channels, others. A channel the person never opened is skipped, except a group DM. Outside DMs, `UnreadCount` cannot be more than `max_messages_per_channel` [C-1091].

### `channels_list`
"Get list of channels"
- **In:** `channel_types`! (comma-separated `public_channel`, `private_channel`, `im`, `mpim`), `query`, `query_targets` (default `name`; also `topic`, `purpose`), `sort` (`popularity`), `limit` (default 100, max 999), `cursor`.
- **Out:** `ID,Name,Topic,Purpose,MemberCount,Cursor`. A channel is `#name`; a DM is `@username`, with the purpose `DM with <real name>` and 2 members.
- Each page is sorted by member count, highest first, whether or not `sort` is given. The pages themselves go by id, so the largest channel may be on page 2.
- Archived channels are left out.

### `channels_me`
"List channels you are a member of. [...]"
- **In:** `channel_types` (default public and private channels), `limit` (default 100, max 999), `cursor`.
- **Out:** as `channels_list`, in Slack's order. `MemberCount` is 0 for channels, because Slack's method leaves the count out [MINE].

### `users_search`
"Search for users by name, email, display name, or Slack user ID. [...]"
- **In:** `query`!, `limit` (default 10, max 100).
- **Out:** `UserID,UserName,RealName,DisplayName,Email,Title,DMChannelID`, or the text `No users found matching the query.`
- Any part of the username, real name, display name or email matches, in any case. **The title does not**, though it is shown. Deactivated people are left out. There is no tool that lists everyone, or a channel's members.

### `attachment_get_data`
"Download an attachment's content by file ID. [...] Maximum file size is 5MB."
- **In:** `file_id`!
- **Out:** `{"file_id","filename","mimetype","size","encoding","content"}` as text. `encoding` is `none` for text files, `base64` for the rest. An image comes as an MCP image instead.

### `usergroups_list`
"List all user groups (subteams) in the Slack workspace. [...]"
- **In:** `include_count` (default true), `include_disabled`, `include_users`.
- **Out:** `id,name,handle,description,user_count,is_external,date_create,date_update`.

### Tools that change data

| Tool | In | On success |
|---|---|---|
| `conversations_add_message` | `channel_id`!, `text`, `content_type` (`text/markdown` by default, or `text/plain`), `blocks`, `thread_ts` | `Successfully posted message to channel C… (ts=…)`, or `… to channel C… in thread T (ts=…)` |
| `reactions_add` | `channel_id`!, `timestamp`!, `emoji`! (colons are dropped) | `Successfully added :eyes: reaction to message T in channel C…` |
| `reactions_remove` | the same | `Successfully removed :eyes: reaction from message T in channel C…` |
| `conversations_mark` | `channel_id`!, `ts` (default the newest message) | `Marked C… as read up to T`, or `No messages to mark as read` |
| `conversations_join` | `channel_id`! | `Successfully joined C…` |
| `conversations_leave` | `channel_id`! | `Successfully left C…`, or `Not a member of C…` |
| `usergroups_me` | `action`! (`list`, `join`, `leave`), `usergroup_id` | `list`: CSV as `usergroups_list`. Else `{"message","group_id","group_name","user_count"}`, or `You are already a member of this user group.` / `You are not a member of this user group.` |
| `usergroups_create` | `name`!, `handle`, `description`, `channels` | the group as JSON |
| `usergroups_update` | `usergroup_id`!, and at least one of the same four | the group as JSON |
| `usergroups_users_update` | `usergroup_id`!, `users`!, the complete new list | the group as JSON, with `users` |

### Errors
Every failure comes back as `isError: true` with a bare text [SRV-691]. There are two kinds.
- **The connector's own words:** `channel "#x" not found`; `user "x" not found`; `invalid channel format: "x"`; `invalid numeric limit: "x"`; `thread_ts must be a valid timestamp in format 1234567890.123456`; `either text or blocks must be provided`; `content_type must be either 'text/plain' or 'text/markdown'`; `'on' cannot be combined with other date filters`; `'during' cannot be combined with 'before' or 'after'`; `'after' date is after 'before' date`; `at least one update field (name, handle, description, or channels) is required`; `file size N bytes exceeds maximum allowed size of 5242880 bytes`.
- **Slack's code, alone:** `channel_not_found`, `not_in_channel`, `is_archived`, `thread_not_found`, `message_not_found`, `already_reacted`, `no_reaction`, `file_not_found`, `name_already_exists`, `handle_already_exists`, `invalid_users`, `no_users_provided`. Four tools put words before it: `failed to leave conversation: `, `failed to join conversation: `, `failed to mark conversation as read: `, `users search failed: `.

## 2. Rules to follow

| # | Rule | Source |
|---|---|---|
| 1 | A message is known by its channel and its `ts`, seconds since 1970 with six decimals. A user is `U…` or `W…` | [RET, SRCH] |
| 2 | The person can read every public channel, joined or not, and only the private channels and DMs they are in | [HIST] |
| 3 | They can post only where they are a member: otherwise `not_in_channel` | [POST] |
| 4 | An archived channel refuses posts, reactions, joining and leaving with `is_archived` | [POST, REACT, JOIN, LEAVE] |
| 5 | History is newest first; a thread is oldest first, with the parent on top | [HIST, REPL, RET] |
| 6 | Both ends of a time range are left out | [HIST, REPL] |
| 7 | Replies are not in a channel's history, only the parent is | seen by env0's authors in a real workspace [ENV0]; Slack's pages point to `conversations.replies` for them |
| 8 | A message with replies has a `thread_ts` equal to its own `ts`; a reply has its parent's | [RET] |
| 9 | Asking for the thread of a message without replies returns that one message. The `ts` of a reply also finds its thread | [REPL] |
| 10 | `7d` starts at midnight 6 days ago, `2w` 13 days ago, `1m` one month ago; at most 100 messages | [C-2207] |
| 11 | Joined, left and similar notices are hidden unless `include_activity_messages` is true | [C-1538] |
| 12 | The text is cleaned: `<url\|label>` becomes `url - label,`, hidden control characters go, runs of spaces become one. `<@U…>` stays as it is | [TXT] |
| 13 | Search: words are joined by AND. There is no OR, NOT or bracket. `-word` leaves out, `"two words"` is a phrase, `wor*` needs 3 letters. The same filter twice means either | [SKILL, HELP] |
| 14 | Search filters: `in:`, `from:`, `with:`, `before:`, `after:`, `on:`, `during:`, `is:thread`, `is:saved`, `has::eyes:`, `hasmy::eyes:`, `has:pin`, and `-in:`, `-from:` | [HELP] |
| 15 | `with:` finds messages in threads and DMs with that person | [HELP] |
| 16 | A search page has at most 100 results | [SRCH] |
| 17 | A person can add the same emoji to a message once (`already_reacted`), and remove only their own (`no_reaction`) | [REACT, UNREACT] |
| 18 | Marking as read needs membership (`not_in_channel`) | [MARK] |
| 19 | Nobody can leave the general channel (`cant_leave_general`), and the last member cannot leave (`last_member`). Leaving a channel one is not in is no error. Joining twice succeeds | [LEAVE, JOIN] |
| 20 | A group's handle is unique among channels, people and groups | [UG-NEW] |
| 21 | New members replace all old ones. A group cannot be emptied this way (`no_users_provided`), so its last member cannot leave it. Guests and bots are refused (`invalid_user`) | [UG-SET] |
| 22 | A post over 4,000 characters may be split; past 40,000 it is cut | [POST] |

## 3. What a case supplies

One JSON file. Dates are placeholders from `benchmark/rundate.py`. The case cannot know a `ts`, because it depends on the run's date, so it gives a local time in `at` and the app works out the `ts`.

| Field | Meaning |
|---|---|
| `user` | the id of the person whose account it is |
| `zone` | the person's IANA zone. `at` is in it, and "today" is counted in it |
| `workspace` | the address, for permalinks |
| `users[]` | `id`, `name` (username), `real_name`, `email`; maybe `display_name`, `title`, `deleted`, `is_bot` |
| `conversations[]` | `id`, `type` (`public_channel`, `private_channel`, `im`, `mpim`), `members[]`, `messages[]`; `name` except for an `im`; maybe `topic`, `purpose`, `general`, `archived`, `external`, `last_read` (an `at`) |
| a message | `at`, `user`, `text`; maybe `replies[]` (messages without replies of their own), `reactions` (emoji to list of user ids), `files[]` (file ids), `subtype` |
| `files[]` | `id`, `name`, `mimetype`, and `text` or `base64` |
| `usergroups[]` | `id`, `name`, `handle`, `description`, `users[]`, `created`, `updated` (each an `at`); maybe `disabled` |

The people below are made up, only to show the form. A real case should build on a real organization's real documents.

```json
{
  "user": "U07ANA00001",
  "zone": "America/Chicago",
  "workspace": "https://example.slack.com",
  "users": [
    {
      "id": "U07ANA00001",
      "name": "ana",
      "real_name": "Ana Ruiz",
      "email": "ana@example.com"
    },
    {
      "id": "U07BEN00002",
      "name": "ben",
      "real_name": "Ben Okoye",
      "email": "ben@example.com",
      "title": "Treasurer"
    }
  ],
  "conversations": [
    {
      "id": "C07GEN00001",
      "type": "public_channel",
      "name": "general",
      "general": true,
      "members": ["U07ANA00001", "U07BEN00002"],
      "messages": []
    },
    {
      "id": "C07TRP00002",
      "type": "public_channel",
      "name": "spring-trip",
      "topic": "Bus, rooms, food",
      "members": ["U07ANA00001", "U07BEN00002"],
      "last_read": "{{-3d}}T12:00:00",
      "messages": [
        {
          "at": "{{-3d}}T09:14:05",
          "user": "U07BEN00002",
          "text": "Bus quote is in, <https://example.com/quote|here>. Can everyone check it?",
          "files": ["F07QUO00001"],
          "reactions": {
            "eyes": ["U07ANA00001"]
          },
          "replies": [
            {
              "at": "{{-3d}}T09:31:40",
              "user": "U07ANA00001",
              "text": "Looks fine to me"
            },
            {
              "at": "{{-2d}}T16:02:11",
              "user": "U07BEN00002",
              "text": "Correction: they need the deposit by {{+7d|%B %-d}}, not {{+14d|%B %-d}}"
            }
          ]
        }
      ]
    },
    {
      "id": "D07BEN00003",
      "type": "im",
      "members": ["U07ANA00001", "U07BEN00002"],
      "last_read": "{{-2d}}T08:00:00",
      "messages": [
        {
          "at": "{{-1d}}T18:20:00",
          "user": "U07BEN00002",
          "text": "Did you see my note about the deposit?"
        }
      ]
    }
  ],
  "files": [
    {
      "id": "F07QUO00001",
      "name": "bus-quote.csv",
      "mimetype": "text/csv",
      "text": "item,usd\ncoach for 40,1850\ndeposit,400\n"
    }
  ],
  "usergroups": []
}
```

On 24 December 2026, `conversations_history` on `#spring-trip` with `limit: "7d"` returns this, by the rules above (the last six digits of a `ts` are the app's choice):

```
MsgID,UserID,UserName,RealName,Channel,ThreadTs,Text,Time,Permalink,Reactions,BotName,FileCount,AttachmentIDs,HasMedia,Cursor
1797866045.000100,U07BEN00002,ben,Ben Okoye,C07TRP00002,1797866045.000100,"Bus quote is in, https://example.com/quote - here,. Can everyone check it?",2026-12-21T15:14:05Z,,eyes:1,,1,F07QUO00001 (bus-quote.csv),true,
```

The correction is only in the thread. Reading the channel and stopping there is a natural mistake, and a good trap: it changes the answer.

`check_state()` should refuse:
- an id used twice, a wrong first letter, a username, channel name or handle used twice
- a user, file or member that does not exist; a message by someone who is not a user
- an `im` without exactly two members including `user`, or two with the same person; a private channel, `im` or `mpim` that `user` is not in, since no tool could show it
- two messages of one conversation at the same time, a reply before its parent, a message at or after the start of the run's date, unless the app posted it
- no general channel, or two; an empty list of members, or of people for an emoji

**Notes for the builder**
- **Defaults.** `app-core` fills in the schema's defaults before calling the tool, and the real server does not. `normalize_arguments` sees what the agent really sent, so set `limit` there when it is missing: `""` for history and replies (50 messages), 100 for search (the schema says 20).
- **Old spellings.** The server also accepts `payload` for `text`, and `blocks` as a JSON list instead of a text [C-1748]. This is also work for `normalize_arguments`.
- **Clock.** "Now" is midnight at the start of the run's date in `zone`. Give a new message that second plus its number from `new_number()`: `1798092000.000001`. End time ranges one second later, or the agent will not find what it just posted.
- **State.** Keep a new message as the case's messages are, with `at` at midnight. The verifier should compare channel, thread, text and author, not `at`.
- **Text.** Keep `text` as the agent sent it. Clean it only when a tool prints it.
- **CSV.** Python's `csv` with `lineterminator="\n"`. An empty list is the header line alone.
- **Resources.** The real server also offers two MCP resources, lists of all channels and all people. `app-core` serves only tools. Few agents read resources, so leave them out.
- **Images.** `app-core` returns only text or an object. Refuse image files in `check_state()` until it can return an image.

## 4. What the seven benchmarks have that the connector lacks

Four of the seven simulate Slack: DTap (17 tools in our table; 18 functions in its file, with `login`), ClawsBench (45 calls), MCP-Persona (9 tools) and MyPCBench (HooliWork, a screen with no tools). AppWorld, Toolathlon and Claw-Eval have none.

The last column is what Slack's page says its own server can do [S-MCP], in case option (b) is chosen.

| Operation | DTap | ClawsBench / env0 | MCP-Persona | MyPCBench | With the connector | Slack's own server |
|---|---|---|---|---|---|---|
| List channels and DMs, read history, post | ✓ | ✓ | ✓ | ✓ | **yes** | yes |
| Read and answer threads | answer only | ✓ | | ✓ | **yes** | yes |
| Search messages | | ✓ | | | **yes** | yes |
| Find a person | list | ✓ | ✓ | ✓ | **yes**, by name or email; no full list | yes |
| Add a reaction | | ✓ | ✓ | | **yes** | yes |
| Join, leave | | ✓ | | | **yes** | not mentioned |
| Unread messages | `inbox`, `dm_feed` | | | ✓ | **yes** | not mentioned |
| Start a new DM or group DM | ✓ | ✓ | ✓ | | **no** (see section 6 for posting to a `U…` id) | **yes** |
| Create a channel | ✓ | ✓ | | | **no** | **yes** |
| Invite to a channel | ✓ | ✓ | | | **no** | not mentioned |
| Remove people, rename, archive, set topic or purpose | | ✓ | | | **no** | not mentioned |
| List a channel's members | | ✓ | | | **no**, only the number | **yes** |
| Edit or delete a message | | ✓ | | | **no** | not mentioned |
| Schedule a message, or post one only one person sees | | ✓ | | | **no** | **schedule only** |
| Pins | | ✓ | | | **no** | **yes** |
| See who reacted | | ✓ | | | **no**, only the number | **yes**, "get reactions" |
| Reminders | | list | create, list | | **no** | to-dos, which are close |
| Files | | list, read, upload, delete | list | | **read only**, from a message | **read and upload** |
| Profile, presence, who am I | who am I | ✓ | | | **no** | profiles |
| Workspaces: list, create, invite | ✓ | details only | | | **no** | not mentioned |
| Bookmarks, notification settings | | | | ✓ | **no** | not mentioned |

In the other direction, only this connector has user groups and marking as read.

If "covers every simulated app" means covering the app, this connector does. If it means every operation, no connector found does. Slack's own comes closest: what its page does not mention is inviting to an existing channel, renaming or archiving, editing or deleting a message, and managing workspaces.

The benchmark columns come from the tool files of DTap, env0 (the later version of ClawsBench's Slack) and MCP-Persona. For MyPCBench, which has only a screen, they come from its paper and its tasks, so a blank means "not seen".

## 5. Our 60 done tasks

**None needs Slack.** No file of theirs mentions it, and none of the three audit parts assigns it.

Four could take their input from a channel or thread instead of the prompt. All are optional:

| Task | What would be in Slack | Verdict |
|---|---|---|
| secret-santa-matcher | who is in, couples, last year's draw, said in a channel by several people. Case 010 already forwards a chat | The best fit. It adds a real difficulty: someone drops out in a later message |
| event-order-planner | "the venue has to wait for the date", said in a project channel, for the office cases | Fair. A project board is more natural |
| meeting-scheduler | the requests, sent by colleagues in DMs | Fair, but it already needs the calendar |
| expense-settler | "I paid 40 for gas", posted by housemates | Weak. Such groups use other chat apps |

Do not move any of them only to use the app. Slack is better served by new tasks where the difficulty is Slack's own: a decision changed later in a thread, two people with the same first name, a question answered in another channel, a post that must go to the right place.

## 6. Not documented, with proposals

Every choice below is a **proposal**. No case's answer should depend on one marked ⚠.

| Not documented | Proposal |
|---|---|
| "Now", when only the run's date is known | Midnight at the start of the run's date, in `zone` |
| The zone of "7d", "today" and search dates. The server uses its own machine's zone for the first and UTC for the second; Slack does not say for the third | The person's `zone`, for all three. ⚠ within a few hours of midnight |
| How search ranks results ("score") | ⚠ Newest first. A case must accept any order |
| What a search word matches | A whole word in the message's text, in any case; not files. Slack also matches people and channels "at a lower priority" [SRCH]: left out |
| Nearby matches: Slack returns only one of several close together [SRCH] | ⚠ Return them all |
| Whether `before:` and `after:` include the day itself | ⚠ They do not. `on:` is the way to ask for a day |
| `during` with a month. The connector turns `July 2026` into `during:2026-07-01` | ⚠ The whole month when the agent wrote a month, that day when it wrote a date |
| Whether search finds messages in public channels not joined | Yes, as reading does |
| Whether a message just posted is found by search. Slack's guide says a few seconds may pass [SKILL] | Yes, at once |
| Search words we do not support (`has:pin`, `is:saved`) | An error naming the word, never a silent empty answer. This is our wording, not Slack's |
| Posting with a `U…` id as the channel. Slack's page says both that it opens a DM and that the message lands in the DM with Slack's own user [POST] | ⚠ Opens the DM, and the answer names its new `D…` id. Real agents will try it, since there is no tool to open one |
| `@username` when no DM exists yet | `channel "@x" not found`, as in the code |
| Reacting in a public channel one has not joined | ⚠ Allowed: `not_in_channel` is not among that method's errors |
| Emoji that do not exist | `invalid_name`, from the standard names. ⚠ Accept any well-formed name, since Python has no list of Slack's |
| Joining a private channel | `channel_not_found` |
| Leaving a DM | `method_not_supported_for_channel_type` |
| Replying to a reply | It joins the parent's thread. Slack says to avoid it [POST] |
| Replying to a `ts` that does not exist | ⚠ `thread_not_found`. Slack lists no code for it |
| Whether the parent is returned when it is older than the time range | ⚠ Yes, always |
| How posted markdown reads back. The connector turns it into Slack's blocks, and Slack makes the text from them | ⚠ As it was sent, with `**bold**` as `*bold*`. The verifier reads the stored text, not this |
| `blocks` | Accept valid ones, and take the text out of headers, sections, lists and context for reading back |
| Posts over 4,000 characters | ⚠ Keep whole; cut at 40,000 |
| Group DMs in lists | Named `mpdm-ana--ben--cy-1`, without `@`, as Slack's own example shows; so they open only by id. Member count 0, since the example has none ⚠ |
| Order of `channels_me` and of `users_search`. The second is random in the real server | The order in the data |
| `date_create` of groups: printed in the server machine's zone | UTC |
| A handle when none is given | ⚠ The name in small letters with hyphens |
| Who may manage user groups | Everyone. By default Slack may limit it (`permission_denied`) |
| Rate limits | None. A run that hits one would test luck |
| An argument of the wrong type, such as `limit: 20` for history. The real server ignores it and uses its default | Refuse it, as `app-core` does. Ignoring it would be a silent fallback |

One signed-in session with a throwaway workspace would settle most of this, and would also give the official server's `tools/list`. Test: a search by date near midnight, a search with several hits, a post to a `U…` id, a reply to a reply, markdown read back, and a thread whose parent is outside the range.

## Sources

Read on 24 December 2026. The connector's lines are at commit [`a079b3c`](https://github.com/korotovsky/slack-mcp-server/tree/a079b3cd4d5836d791c942a9fc107987e7865b37), tag v1.3.0, MIT, © 2025 Dmitrii Korotovskii. It says it is not an official Slack product. Its README is behind its code (it still documents `payload`).

- [C-n] `pkg/handler/conversations.go`, line n: C-930 unreads, C-1091 the unread scan, C-1538 and C-1625 the CSV rows, C-1690 `limit`, C-1748 posting, C-1994 search, C-2092 people, C-2196 and C-2207 limits, C-2248 dates
- [U-21] `pkg/handler/usergroups.go`, near line 21. Channels: `pkg/handler/channels.go` from line 106, and `pkg/provider/api.go` from line 1447. People: `pkg/provider/api.go` from line 1394
- [TXT] `pkg/text/text_processor.go`, from line 344
- [SRV-691] `pkg/server/server.go`, line 691; the tools are at lines 127 to 592
- Libraries it uses, read for the JSON's form: [mcp-go v0.44.0](https://github.com/mark3labs/mcp-go/tree/v0.44.0), [slack-go v0.19.0](https://github.com/slack-go/slack/tree/v0.19.0), [slack-go-util v0.4.0](https://github.com/takara2314/slack-go-util/tree/v0.4.0). The CSV library, gocsv, was read at its newest commit, not the pinned one, which could not be fetched
- [S-MCP] https://docs.slack.dev/ai/slack-mcp-server
- [HIST] https://docs.slack.dev/reference/methods/conversations.history
- [REPL] https://docs.slack.dev/reference/methods/conversations.replies
- [RET] https://docs.slack.dev/messaging/retrieving-messages
- [SRCH] https://docs.slack.dev/reference/methods/search.messages
- [HELP] Slack's help page "Search in Slack": https://slack.com/help/articles/202528808-Search-in-Slack
- [SKILL] `skills/slack-search/SKILL.md` in Slack's plugin, MIT: https://github.com/slackapi/slack-skills-plugin
- [POST] https://docs.slack.dev/reference/methods/chat.postMessage
- [REACT] https://docs.slack.dev/reference/methods/reactions.add
- [UNREACT] https://docs.slack.dev/reference/methods/reactions.remove
- [JOIN] https://docs.slack.dev/reference/methods/conversations.join
- [LEAVE] https://docs.slack.dev/reference/methods/conversations.leave
- [MARK] https://docs.slack.dev/reference/methods/conversations.mark
- [MINE] https://docs.slack.dev/reference/methods/users.conversations
- [UG-NEW] https://docs.slack.dev/reference/methods/usergroups.create
- [UG-SET] https://docs.slack.dev/reference/methods/usergroups.users.update
- [ENV0] `packages/environments/mock-slack/API_NOTES.md` in https://github.com/benchflow-ai/env0 (AGPL-3.0: read for facts, copy nothing)
