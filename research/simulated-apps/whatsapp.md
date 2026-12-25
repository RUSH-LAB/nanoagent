# WhatsApp app: specification

Written 24 December 2026 from the source of an open-source connector. Nobody signed in, none of its code was run, and no answer from a real account was seen.

**Tools of [`verygoodplugins/whatsapp-mcp`](https://github.com/verygoodplugins/whatsapp-mcp/tree/aa8aba5294ab1336e614b41d32969a5450b1afd7) v0.8.0** (commit `aa8aba5`, 24 December 2026, MIT): 13 of its 17.

| Question | Answer |
|---|---|
| Why not Meta's own server? | `https://mcp.facebook.com/whatsapp_business_tools` answers `tools/list` with HTTP 401, and it is for managing a business account (numbers, templates, webhooks), not for a person's chats |
| Why this one? | The most used maintained connector that can send: 401 stars, released the day this was written. It is the maintained fork of `lharries/whatsapp-mcp` (7,135 stars, no commit since 13 July 2025) and keeps all 12 of its tools |
| Others? | `finereli/whatsapp-mcp` (430 stars, MIT, maintained) only reads. `FelixIsaac/whatsapp-mcp-extended` (54 stars, MIT, maintained) also creates groups, lists members, edits and deletes messages: the choice if a task needs that |
| How was `connector.json` made? | The signatures and docstrings were taken from `main.py` with `ast`, and given to the MCP library the connector locks (`mcp` 1.30.0, `pydantic` 2.11.1), which wrote the list. No function body ran |

## Tools

| Tool | Changes data |
|---|---|
| `search_contacts`, `get_contact` | no |
| `list_chats`, `get_chat`, `get_direct_chat_by_contact`, `get_contact_chats` | no |
| `list_messages`, `get_message_context`, `get_last_interaction` | no |
| `send_message` (also a quoted reply and mentions), `send_reaction`, `mark_messages_read` | yes |
| `transcribe_audio` | yes: the transcript becomes the voice note's text |

Left out: `send_file`, `send_audio_message`, `download_media` (files on the connector's own disk, which an agent in the sandbox does not share) and `view_media` (an image, which `benchmark/apps.py` cannot return).

## Rules (`whatsapp.py`, `main.py`, `transcription.py`; the bridge's `main.go`; its library whatsmeow `64f7de68a738`)

1. A person is a number with country code, no `+`; a chat is `<number>@s.whatsapp.net` or `<id>@g.us`. `sender_jid` in a message is the bare number.
2. Times have the offset of the person's zone. `after` and `before` are compared with the local time as text: an offset the agent gives is ignored.
3. Search is the exact text anywhere in a message, in any case for a-z only. Accents count. `%` and `_` are wildcards for numbers only.
4. `list_messages` adds one message before and after each hit unless told not to. `limit` is 1 to 500 (chats: 1 to 200).
5. A chat is unread when its last message is someone else's and newer than `last_read`. Reactions are listed as messages, but do not make a chat unread or move it up.
6. Marking read: messages of one chat and one sender, not one's own; the sender is required in a group. The marker never goes back.
7. An unknown number or group fails: `recipient is not on WhatsApp`, `that group does not exist`.
8. A failed send, reaction or mark is an ordinary answer with `"success": false`, not an MCP error. A chat that does not exist is an MCP error (the library's own validation message).
9. A chat the connector itself starts has no name in `list_messages`; `list_chats` finds the contact's.
10. A reaction the agent sends is not listed afterwards: the bridge does not store it. It is in the final state.

## What a case supplies

| Field | Meaning |
|---|---|
| `user`, `zone` | the person's number; their IANA zone, in which every `at` is |
| `contacts[]` | `number` and at least one of `name` (address book), `push_name` (the person's own), `business_name` |
| `others[]` | optional: numbers on WhatsApp the account has no name for |
| `chats[]` | `jid`, `messages[]` in order of time, `name` for a group only; maybe `last_read` |
| a message | `id`, `at`, `from`, `text`; maybe `reply_to`, `media` (image, video, document, sticker, audio), `transcript` of an audio; or `reaction_to`, its `text` the emoji, empty when taken back |

```json
{
  "user": "13125550101",
  "zone": "America/Chicago",
  "contacts": [
    {"number": "13125550102", "name": "Ben Okoye"},
    {"number": "13125550103", "push_name": "Cy"}
  ],
  "chats": [
    {
      "jid": "120363041234567890@g.us",
      "name": "Spring trip",
      "last_read": "{{-2d}}T09:00:00",
      "messages": [
        {"id": "3A5F0C1D2E3F40516273", "at": "{{-2d}}T08:14:05", "from": "13125550102", "text": "Deposit is $1,400, due Friday"},
        {"id": "3A5F0C1D2E3F40516274", "at": "{{-1d}}T18:02:11", "from": "13125550103", "text": "They moved it to Monday", "reply_to": "3A5F0C1D2E3F40516273"}
      ]
    }
  ]
}
```

A sent message is `{id, number, from, text}`, maybe with `reply_to`, `quoted_content` and `mentions`; `number` stands for its time, the start of the run's date. A reaction sent is `reacted` on its message, `""` when it took back one of the data's. A transcribed note has `transcribed: true`.

## Not documented: the choices

| Point | Choice |
|---|---|
| Messages of the same second | In the order of the data, sent ones last. The connector drops them from a message's context and may page them in any order |
| Made-up or contradictory arguments the connector would pass on and call a success: a quoted message that is not in the chat, a wrong author, a quoted text that is not the message's, a group reply without the author, a quote's author or text without its id, a mention without its `@number` in the text or of a number not on WhatsApp, a reaction to a missing message, a wrong `from_me`, a text that is no single emoji, taking back a reaction that is not there, an unknown `sort_by` | Refused, in our words |
| A mention of someone outside the group | Accepted: the data holds no members |
| Recipients on `@lid`, `@newsletter`, `@broadcast` | Refused by name |
| Transcription | Set up, with the model `ggml-large-v3-turbo`; hears exactly `transcript` |
| Group members, admins, blocking, disappearing messages, deleted messages, calls | Not in the data: no tool shows them |

## What the benchmarks have that no tool here does

DTap (23 tools): create a contact, forward, delete a message or chat, calls, list groups' details. HooliChat is a screen with one-to-one and group chats, which this covers. AppWorld and the others have no WhatsApp.

## What `benchmark/apps.py` lacks for this app

- (The manager decided: this stays, verifiers read the state.) A failure that still has `structuredContent`. The connector's tools declare an output schema and answer a failed send as an ordinary object; `ToolError(flagged=False)` drops that object, which the official MCP client libraries may reject. So the app returns the object, and `calls.jsonl` says `is_error: false` for it. A verifier must read the state, not that flag.
- One text block for each item of a list, as the connector's library writes it. The app gives the same list in one text; `structuredContent` is exact.
- Images, and files shared with the sandbox: the reason for the four tools left out.
