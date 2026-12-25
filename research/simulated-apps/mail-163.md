# Specification: the simulated 163 Mail

Written 25 December 2026. Nobody signed in, nothing from a cloned repository was run. Built on branch `app-chat`, `apps/mail-163/`.

## Connector

**[`TimeCyber/email-mcp`](https://github.com/TimeCyber/email-mcp) v1.0.1** (commit `69509fb`, 4 November 2026, MIT, LICENSE kept): the connector MCP-Persona names for 163 Mail. Its three tools here equal the list that benchmark recorded, word for word. NetEase has no connector of its own that I found.

## Tools: 3 of 7

`send_email`, `get_recent_emails` (limit, days), `get_email_content` (uid). Descriptions and answers are in Chinese. Left out: setting up an account, configuring a server, testing the connection and listing providers, as the account is signed in already.

There are no folders, search, drafts or read marks: the connector has none. An agent looks further back with `limit` and `days`.

## Rules and source

All from the connector's `index.js`: a 163 account is read by POP3; the newest 20 mails of the last 3 days unless told otherwise; the words of each answer; an error is an ordinary answer, "错误: ...". Addresses and dates look as mailparser 3.9.8 and Node.js write them.

## Data a case supplies

```json
{"account": "lin.chen88@163.com",
 "inbox": [{"uid": 7, "at": "{{-1d}}T18:20:00", "from": "王芳 <fang@example.cn>", "to": ["lin.chen88@163.com"], "subject": "周五聚餐", "text": "七点半，外滩。"}],
 "sent": []}
```

Mails are oldest first, times are China's. Maybe `cc`, `html` and `attachments` [{filename, size}], whose contents no tool gives. A sent mail is added to `sent` as {to, subject, text}, maybe cc, bcc, html and attachments, as the agent wrote them.

## Not documented, and our choice

| Point | Choice |
|---|---|
| The uid | The number the list shows. In the connector the list shows a POP3 number and the other tool wants an IMAP one |
| `limit` 0, an unknown uid | An error; the connector waits forever |
| Attachments by path | Refused: an app cannot read the agent's files. Content in base64 works |
| Mail to oneself | Sent, but arrives nowhere |
| 163's limits on size and mails a day | Not enforced: I found no page of NetEase that states them |
| Recipients in `cc` or `bcc` alone | Accepted, as the connector's mail library does |

The list counts what it shows: with more than 20 mails in the days asked, only the newest 20 are there unless the agent raises `limit`. The connector does the same.
