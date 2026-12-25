# Specification: the simulated Gmail app

Written 2026-12-24 from Google's public pages. Nothing in the repo was changed.

- `gmail-tools-list-v1.json` and `gmail-tools-list-v1self.json`, beside this file, are the live server's own answers to `tools/list` that day. **Copy names, descriptions and schemas from there.** Google allows this call without signing in [SRV].
- The published reference pages word some descriptions differently from the live server. Follow the live server.
- A rule with a source is in brackets, for example [T:search_threads]. "Proposal" marks a choice of ours, never a fact about Gmail.

## 0. The three questions

**How does search behave?** One tool, `search_threads`, takes a query in Gmail's search syntax. It finds *messages* that match, then returns their *threads*: one matching message is enough, so `-is:starred` can return a thread that holds a starred message. The whole query must match one message, not be spread over the thread [FILTER]. Each thread shows up to 5 messages with subject and snippet, never a body [T:search_threads]. The order of the threads is **not documented**; messages inside a thread are oldest first.

**How are bodies and attachments returned?** By `get_thread` and `get_message`. The default is plain text (`plaintextBody`). `FULL_CONTENT` adds `htmlBody`. An email with only HTML is converted to "plain text/markdown". Attachments come as **metadata only** (id, file name, type, part). No tool returns an attachment's content; Google says to use the Gmail API for that [REL]. So everything a task needs must be in the email's body.

**Can it send?** Yes, since 26 November 2026: `send_message`, `reply`, `forward` [REL]. But the server asks the person to approve each send, through MCP form elicitation [ELIC]. Google also offers a second address, `/mcp/v1self`, for agents that cannot ask a person. It can draft but not send.

## Two findings that need a decision before building

1. **Two of the three tasks' employers do not appear to use Gmail.** Public DNS on 2026-12-24: `alaska.gov` receives mail at `alaska-gov.mail.protection.outlook.com` (Microsoft 365). `aiib.org` receives it through a FortiMail filter, and its SPF record names Outlook, not Google. A person at either would connect Outlook. Options: build Gmail for bill-split and give the other two Outlook, or accept Gmail there as a small inaccuracy.
2. **Only one of the five bill-split people has a Gmail address** (007, `bea.okafor@gmail.com`). The others use fastmail, outlook, icloud and proton. Change those addresses to gmail.com.

## 1. The tools

Address to copy — proposal: **`/mcp/v1self`** (25 tools). A benchmark run has no person to approve anything, which is the case Google made it for [ELIC, "Headless agents that can't reach users"]. Reads there return everything for a personal account [ELIC, "Personal Google Account policies"]. A later task that must send needs `/mcp/v1` and a scripted approval.

**Our tasks need three: `search_threads`, `get_thread`, `get_message`.** Proposal: build the reads and drafts first (the 7 marked "first"), then the rest. List a tool only once it works.

### Needed by our tasks

**`search_threads`** (read-only) [T:search_threads]

| Input | Type | Rule |
|---|---|---|
| `query` | string | Gmail search syntax. Omitted: all threads except spam and trash |
| `pageSize` | integer | 0 or omitted is 20; most is 50 |
| `pageToken` | string | from the last page's `nextPageToken` |
| `includeTrash` | boolean | default false |
| `view` | enum | `THREAD_VIEW_MINIMAL` (default), `_METADATA_ONLY`, `_IDS_ONLY`, `_SUMMARY`, `_UNSPECIFIED` (same as minimal) |

Returns `{threads[], nextPageToken, resultCountEstimate, omittedContent}`.
- A thread is `{id, messageCount, viewUrl, messages[]}`. `resultCountEstimate` is a string and a lower bound.
- Minimal view, per message: `id, snippet, subject, sender, toRecipients, ccRecipients, bccRecipients, addressDisplayNames, date, labelIds, viewUrl`.
- Metadata view: the same without `subject` and `snippet`. Summary view: only the newest message. IDs view: only each thread's `id`.
- Nothing found returns `{}`, not an error. No `nextPageToken` means there are no more results.

**`get_thread`** (read-only) [T:get_thread]: `threadId` (required), `messageFormat`. Returns `{id, messageCount, viewUrl, messages[]}`, oldest first, drafts left out. It has no paging.

**`get_message`** (read-only) [T:get_message]: `messageId` (required), `messageFormat`. Returns one message. Drafts are not supported.

| `messageFormat` | Returns |
|---|---|
| `PLAIN_TEXT` (default; also `_UNSPECIFIED`) | the minimal fields, `plaintextBody`, `attachmentIds`, `attachments` |
| `FULL_CONTENT` | the same plus `htmlBody` |
| `MINIMAL` | the minimal fields: subject and snippet, no body |
| `METADATA_ONLY` | no subject, snippet or body |
| `RAW` | `get_message` and `get_draft` only: raw MIME. `INVALID_ARGUMENT` if the email has an attachment, inline image or other non-body part |

Message fields worth care:
- `sender` and the recipient lists hold bare addresses; names are in `addressDisplayNames: [{emailAddress, displayName}]`.
- `date` is UTC, `YYYY-MM-DDTHH:MM:SSZ`.
- An attachment is `{id, filename, mimeType, partId}`.

### The other tools

The full schemas are in the JSON files. "Returns" lists what the description promises. Required inputs are in bold.

| Tool | Inputs | Returns | In v1self | Order |
|---|---|---|---|---|
| `list_labels` | none | `{labels[]}`: `labelId, name, labelType`, counts, visibility, colour | yes | first |
| `list_drafts` | `query, pageSize` (20, most 50)`, pageToken, view` | `{drafts[], nextPageToken, omittedContent}` | yes | first |
| `get_draft` | **`draftId`**`, messageFormat` | a draft | yes | first |
| `create_draft` | `to, cc, bcc, subject, body, htmlBody, attachments, replyToMessageId, includeSignature` | `id, threadId, viewUrl` | yes | first |
| `update_draft` | **`draftId`**`, to, cc, bcc, subject, body, htmlBody, attachments` | `id, threadId, viewUrl` | yes | later |
| `send_message` | `to, cc, bcc, subject, body, htmlBody, attachments, draftId, replyThreadId, replyToMessageId, includeSignature` | `id, threadId, viewUrl` | **no** | later |
| `reply` | **`messageId`**`, body` or `htmlBody, replyAll, to, cc, bcc, attachments, includeSignature` | `id, threadId, viewUrl` | **no** | later |
| `forward` | **`messageId`**`, to, cc, bcc, forwardText, htmlBody, attachments, includeSignature` | also `originalMessageId` | **no** | later |
| `label_thread`, `unlabel_thread` | **`threadId, labelIds`** | `{}` | yes | later |
| `label_message`, `unlabel_message` | **`messageId, labelIds`** | `{}` | yes | later |
| `update_message_labels` | **`messageId`**`, addLabelIds, removeLabelIds` (at least one) | `messageId, labelIds` | yes | later |
| `trash_thread`, `untrash_thread`, `mark_thread_spam`, `unmark_thread_spam` | **`threadId`** | `{}` | yes | later |
| `trash_message`, `untrash_message`, `mark_message_spam`, `unmark_message_spam` | **`messageId`** | `{}` | yes | later |
| `apply_sensitive_thread_label` | **`threadId, labelOption`** (`TRASH`, `SPAM`) | `{}` | **no** | later |
| `apply_sensitive_message_label` | **`messageId, labelOption`** | `{}` | **no** | later |
| `create_label` | **`displayName`**`, autoCreateParentLabels` (default true)`, colorPreset, labelListVisibility, messageListVisibility, color` (deprecated) | the label | yes | later |
| `update_label` | **`labelId`**`, displayName, colorPreset, labelListVisibility, messageListVisibility, color` | the label | yes | later |
| `create_filter` | **`criteria, action`** | `{id, criteria, action}` | yes | later |
| `list_filters` | `pageSize` (20, above 50 becomes 50)`, pageToken` | `{filters[], nextPageToken}` | yes | later |

### Errors

| Case | What the pages say |
|---|---|
| Nothing found | `{}` [T:search_threads, list_drafts, list_labels, list_filters] |
| `RAW` on an email with attachments or other parts | `INVALID_ARGUMENT` [T:get_message] |
| The call needs approval and the client cannot ask | JSON-RPC error `-32021`, "Action could not be completed. This action requires user confirmation, which this client does not support. Use a client that supports form elicitation to perform this action." with `data.requiredCapabilities` [ELIC] |
| The person declines | result with `isError: true`, "Action canceled. The user declined the confirmation request." [ELIC] |
| Unknown tool or invalid arguments | JSON-RPC protocol error; MCP's example is `-32602` [MCP] |
| Unknown thread, message, label or draft id | **not documented** for the connector. The Gmail API uses 404 Not Found [ERR] |
| Bad `pageToken`, bad query, `pageSize` above 50 | **not documented** |

## 2. The rules, with their sources

**Search**
1. Match messages first, then return their threads [OPS; T:search_threads]. The query must hold within one message: the API has no thread-wide search [FILTER].
2. Archived and sent mail is included. Drafts are never included. Trash only with `includeTrash`, `in:trash` or `in:anywhere` [T:search_threads].
3. Spam never appears, even with `in:anywhere`, and is usually not counted in `omittedContent` [T:search_threads]. Gmail's help page says `in:anywhere` includes spam [OPS]; the connector's page wins here.
4. Terms are joined by AND. `OR` or `{ }` means any, `-` excludes, `( )` groups, `" "` is an exact phrase, `+word` an exact word, `AROUND n` nearness [T:search_threads; OPS].
5. `from:`, `to:`, `cc:`, `bcc:`, `deliveredto:`, `list:`, `subject:`, `filename:`, `rfc822msgid:`, `has:`, `label:`, `category:`, `in:`, `is:`, `size:`, `larger:`, `smaller:` work as the tool's description says. `from:amy` works, so a name is enough [OPS].
6. `after:D` and `newer:D` include day D; `before:D` and `older:D` exclude it. Both mean midnight [T:search_threads]. That midnight is in **PST**; a time in seconds is also accepted [FILTER]. `04/16/2004` is accepted as well as `2004/04/16` [OPS].
7. `older_than:` and `newer_than:` take `d`, `m`, `y` [OPS].
8. A space or dash splits numbers, a dot is a decimal point; quote an id such as `"INV-12345"` [T:search_threads].
9. `label:` takes the label's name, not its id. Spaces and `/` may be written as `-` [T:search_threads].

**Threads and messages**

10. A message joins a thread when it carries the thread's id, has matching `References` and `In-Reply-To` headers, and has the same subject [THREADS]. So two receipts with the same subject and no such headers are two threads. This matters in bill-split 007.
11. A new subject, or more than 100 emails, starts a new conversation [CONV].
12. Time order comes from when Google received the email, not from its `Date` header [MSG].

**Labels and writes**

13. Labels live on messages; a thread shows the labels of any of its messages [LABELS]. `SENT` and `DRAFT` cannot be set by hand [T:list_labels].
14. A message has at most one category. Adding one removes the other [T:list_labels].
15. Archiving is removing `INBOX`; marking as read is removing `UNREAD` [T:unlabel_thread]. Leaving trash or spam does not return a message to the inbox [T:untrash_thread, unmark_thread_spam].
16. `update_draft` keeps any field left out, but drops attachments that are not given again [T:update_draft].
17. `replyAll` is false by default; `to` and `cc` replace the default recipients [T:reply].
18. On a personal account, reads and most private writes, such as a draft, run without approval. Sending asks. Trashing always asks. Leaving spam and some filters ask [ELIC]. So on `/mcp/v1self`, trashing from a client that cannot ask gives `-32021`.

**Protocol**

19. A tool with an output schema returns `structuredContent`, and should also return the same JSON as a text block [MCP].

## 3. The data one case supplies

One JSON file per mailbox, dates written as the repo's placeholders (`benchmark/rundate.py`). Proposal for its shape:

| Field | Meaning |
|---|---|
| `account` | `{name, email}` of the mailbox's owner |
| `labels` | the person's own labels: `[{id, name}]`. System labels are built in |
| `messages[]` | every email |
| `.id`, `.thread` | fixed ids; messages of one conversation share `thread` |
| `.at`, `.zone` | local date and time, and its IANA zone. The app works out UTC, so summer time is right on any run date |
| `.from`, `.to`, `.cc`, `.bcc` | `Name <address>` as in a header |
| `.subject`, `.text` | the subject and the plain-text body |
| `.html` | optional |
| `.labels` | such as `["INBOX", "CATEGORY_UPDATES"]` |
| `.attachments` | optional: `[{filename, mimeType}]`. No content, since no tool returns it |
| `drafts[]` | optional, same fields without `at` |

The app derives the rest: snippet, UTC date, size, thread count, URLs, attachment ids.

`check` should reject: a repeated id, a message without `text`, a bad address or zone, an unknown label, a message dated after the run's date, a thread whose subjects differ (apart from `Re:` and `Fwd:`), and an owner who neither sent nor received a message.

**Write the JSON indented.** `rundate.render` rejects any leftover `}}`, so nested objects must not close on one line.

Example, from bill-split 006. Only the dates and the owner's address differ from today's file. The other, everyday emails are left out here.

```json
{
  "account": {
    "name": "Dev Raman",
    "email": "dev.raman@gmail.com"
  },
  "labels": [],
  "messages": [
    {
      "id": "m-lucca-receipt",
      "thread": "t-lucca-receipt",
      "at": "{{-7d>fri}} 22:14:03",
      "zone": "America/New_York",
      "from": "Osteria Lucca <receipts@osterialucca.com>",
      "to": [
        "Dev Raman <dev.raman@gmail.com>"
      ],
      "subject": "Your receipt from Osteria Lucca",
      "text": "Thanks for dining with us, Dev!\n\n             OSTERIA LUCCA\n    287 Smith St, Brooklyn NY 11231\n             (718) 555-0186\n\nCheck #2214                     Table 12\nServer: Marco                  Guests: 5\n{{-7d>fri|%m/%d/%Y}}                       9:58 PM\n----------------------------------------\nFOR THE TABLE\n1  Focaccia                         9.00\nAPPETIZERS\n1  Burrata                         17.00\n1  Fried Calamari                  19.00\nPASTA\n2  Cacio e Pepe                    48.00\nMAINS\n1  Braised Short Rib               38.00\n1  Whole Branzino                  36.00\n1  Wild Mushroom Risotto           27.00\nCOCKTAILS\n2  Negroni                         32.00\nWINE\n1  Montepulciano btl               62.00\n----------------------------------------\nSubtotal                          288.00\nPromo: 20% off Appetizers          -7.20\nSales Tax 8.875%                   24.92\nTip                                57.60\n----------------------------------------\nTotal                             363.32\nVisa ending 4417                  363.32\n",
      "labels": [
        "INBOX",
        "CATEGORY_UPDATES"
      ]
    }
  ]
}
```

`{{-7d>fri}}` is always a Friday 1 to 7 days before the run, so "Friday's dinner" is true on any day.

**A trap to know about:** the tools show UTC. This dinner, 22:14 on Friday in New York, is returned as Saturday, 02:14Z. That is how the real connector behaves. The receipt's own printed date still says Friday.

## 4. The tasks

### bill-split, 006 to 010

**Survive:** all of them. The rules turn on lines in the receipt's body, which arrives whole.
- 006: the promo covers "Appetizers" only, and the focaccia stands under "For the table"; it needs the section headings.
- 007: two receipts, two tax rates, a late arrival, a treated guest.
- 008: tied cents. 009: a voucher on two items, and a guest who had nothing. 010: food and liquor taxes, a treated guest.

**Disappear:** none. **New:** in 007 the agent must notice both receipts. They have the same sender and subject but are separate threads.

**Smallest fix**
1. Move each `.eml` into the case's mailbox data; change the prompt's words about the folder or attachment to "in my email".
2. `verifiers/emailed.py`: `body()` reads the text from the mailbox data instead of the `.eml`. Nothing else in the verifiers changes, and no expected answer depends on a date.
3. Dates: 006 `-7d>fri`, 007 `-7d>sat`, 008 `-7d>sun`, 009 `-7d>thu`, 010 `-7d>wed`, in the header and in the receipt.
4. Use gmail.com addresses.
5. Two email headers have the wrong time offset today: Halyard (Minneapolis) has -0800 and Cellar Door (Denver) has -0700 in April. Zones fix both: `America/Chicago`, `America/Denver`.
6. Add a few everyday emails, but no second receipt that could also fit. 009 and 010 never name the restaurant, so only one email may match "wine bar on Thursday" or "team dinner on Wednesday".

Known and separate: in 007 the two printed totals add to $366.08 while the answer is $366.09. Raising one dinner main by $3 (the burger from 19.00 to 22.00) makes both $369.93; the receipt's subtotal, tax, tip and total lines then change too.

### aiib-delegation-entitlement, 001, 002, 004, 005

003 has no email: its flights are typed in the prompt.

**Survive:** all of them.
- 001: Sam's flight time is 1h55 + 1h45 = 3h40, under four hours, while the email also prints "Total travel time: 5h30".
- Which traveller is on which option, "First not offered", and the fares are all in the body.
- The role, reporting-chain and budget-holder traps are in the staff files, which go to Drive.

**Disappear:** none.

**Smallest fix**
1. Move the four quotes into mailboxes, and use the audit's prompt wording.
2. `delegation.quoted_options()` takes the email's text instead of a path. No expected answer depends on a date.
3. Give the recipients an address. The files say only `To: Rita Gomes`, and the connector returns addresses. Which domain to use follows from decision 1 above.
4. Dates: the quote is sent on the run's date in `Asia/Shanghai`, because it is held "until 17:00 Beijing time tomorrow". In 001 the mission date appears in the prompt and the subject; use one placeholder for both, such as `+14d>mon>work`. In 002 the prompt says "next month", which needs no date.
5. 002's subject starts with "RE:", so put Nina's own request before it in the same thread, labelled `SENT`.

### alaska-aam60-flight-policy, 001 to 010

**Survive** if the email prints every column of today's table: arrival times, connections, the day of each leg (002 and 006 offer two days), cabin, refundable or not, airline, fare.

**Disappear:** the sold-out flights in 001, 007, 009 and 010, as an agency would not offer a full flight. All four matter: in each, the sold-out option is cheaper than the right one, so removing it makes the case easier.

**Smallest fix**
1. An email from CTM, the state's travel agency, lists the options in its body. Not as an attached PDF, which the connector cannot read. CTM does email quotes to state employees, for a fee ([CTM]).
2. In those four cases, a second email in the same thread, later that day: option X has just sold out. `get_thread` returns both. The search result also shows its snippet, so the notice is easy to see but must still be applied.
3. Keep the option ids (`BCHV-JTCZ`), so the answer format stays. Dates: sent on `-4d>work`, which is always a working day before the run.
4. The skill's paragraph about `search_results.csv` describes the email instead.
5. `booking.read_offers()` reads the options and the sold-out notice from the emails' text. The rules and the expected answers stay.

Optional: 002 and 010 paste a colleague's email into the prompt; it could sit in the mailbox instead. Not needed.

An alternative for this task: a state employee normally sees these flights, sold-out ones aside, in the state's booking site, E-Travel Online ([CTM]), not in an email.

## 5. Not documented, and what we propose

Everything in the right column is a **proposal**.

| Not documented | Proposal |
|---|---|
| Order of `search_threads` results. The API guide says `messages.list` is newest first [LIST]; Gmail's own site offers "Most relevant" and "Most recent" [SEARCH] | Newest first, by each thread's newest matching message; ties by id |
| Which 5 messages of a long thread are shown | The newest 5, oldest first. No case of ours needs more |
| What a plain word matches. `+word` is "exact", so a plain word is looser | Whole words, ignoring case and accents, with a plural "s" or "es" ignored. In subject, body, names, addresses and attachment names. No synonyms |
| Whether `subject:team dinner` covers both words | Only the first; the second may be anywhere. `subject:(team dinner)` covers both |
| An operator Gmail does not list | `INVALID_ARGUMENT` naming it, as our rule is to fail clearly |
| Whether "PST" moves with summer time | Fixed UTC-8, the literal reading. Every bill-split receipt falls on its own day either way |
| "Now" for `newer_than:2d`, when only the run's date is known | From midnight, 2 days before the run's date; `older_than:` is everything earlier. A month or year counts back on the calendar |
| Snippet length | The first 200 characters of the text, with spaces collapsed |
| Whether column spacing survives in `plaintextBody` | Return the text unchanged |
| How HTML becomes text when an email has no text part | Never needed: `check` requires `text` |
| Form of ids and `viewUrl` | Ids as the case writes them, new ones from a counter; `https://mail.google.com/mail/#all/<thread id>` |
| Empty fields | Left out, as `{}` for no results suggests |
| `resultCountEstimate` | The exact number, as a string |
| `pageSize` above 50; bad `pageToken` | Use 50, as `list_filters` documents; `INVALID_ARGUMENT` |
| Unknown id | Result with `isError: true` and "NOT_FOUND: no thread with id X" |
| Trashed messages in `get_thread` | Returned, with the `TRASH` label |
| Whether new replies in a labelled thread get its label. `label_thread` says yes, the API guide says no | No, as the guide explains it in detail. No task needs it |
| `omittedContent` | Never sent: cases hold no blocked mail |

One oddity: the live server's `initialize` answer says it is "provided by Keep API". It looks like Google's mistake. Proposal: do not copy it; give no instructions text.

Not checked: whether any of our five harnesses can show an approval form. The `/mcp/v1self` choice does not depend on it, except that trashing would ask.

## Sources

All read on 2026-12-24.

- **[T:name]** the tool's description on the live server, saved beside this file; its page is `https://developers.google.com/workspace/gmail/api/reference/mcp/tools_list/<name>`
- **[REL]** https://developers.google.com/workspace/gmail/release-notes (24 and 26 November, 1 December 2026)
- **[SRV]** https://developers.google.com/workspace/guides/configure-mcp-servers
- **[ELIC]** https://developers.google.com/workspace/guides/mcp-elicitation
- **[FILTER]** https://developers.google.com/workspace/gmail/api/guides/filtering
- **[LIST]** https://developers.google.com/workspace/gmail/api/guides/list-messages
- **[THREADS]** https://developers.google.com/workspace/gmail/api/guides/threads
- **[LABELS]** https://developers.google.com/workspace/gmail/api/guides/labels
- **[MSG]** https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages
- **[ERR]** https://developers.google.com/workspace/gmail/api/guides/handle-errors
- **[OPS]** https://support.google.com/mail/answer/7190
- **[SEARCH]** https://support.google.com/mail/answer/6593
- **[CONV]** https://support.google.com/mail/answer/5900
- **[MCP]** https://modelcontextprotocol.io/specification/2025-06-18/server/tools
- **[CTM]** https://doa.alaska.gov/dof/travel/resource/Creating_State_Authorized_Fare_Quote.pdf
- Employers' mail: `dig MX alaska.gov`, `dig MX aiib.org`, `dig TXT aiib.org`
