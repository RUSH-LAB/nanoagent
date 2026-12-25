# Specification: the simulated Notion app

Written 2026-12-24 from the connector's source and Notion's public pages. Nothing in the repo was changed. Nobody signed in, no key was used, and nothing from the connector was run, so no answer from a real workspace was seen.

- **Copy the tools from `spec-notion-app-connector.json`**, beside this file: `serverInfo` and 24 `tools`, ready to become `connector.json`. Do not retype them.
- `spec-notion-app-example.json` is the example of section 3, complete.
- A rule with a source is in brackets, for example [FILTER]. "Proposal" marks a choice of ours, never a fact about Notion.

## Answers first

| Question | Answer |
|---|---|
| Which connector? | Notion's own open-source server, `makenotion/notion-mcp-server` **2.7.0**, MIT, commit `9508ae7` of 18 December 2026 [SRC] |
| Why not the hosted one, which Notion recommends? | `https://mcp.notion.com/mcp` answers `tools/list` with 401 unless you sign in. Its public pages describe the tools in words and give no schemas [HOSTED] |
| How exact are the schemas? | Exact in content. The server makes its tool list from an OpenAPI file, by code in the repo. A script repeats that conversion, and its names, descriptions, inputs and required inputs equal the repo's own test snapshot for all 24 tools. The parts the snapshot leaves out (types, nested schemas) follow the same code but were not compared with a live server |
| What does a call return? | The Notion API's JSON, as one text, unchanged [PROXY] |
| What does search look at? | Titles of pages and databases only, never their contents [SEARCH, LIMITS] |
| Where are a database's rows? | In its *data source*. The path is database → data source → pages. The two kinds of id are not interchangeable [UP25] |

## Decisions needed before building

**1. Is this the right connector, now that Notion has stopped supporting it?** Its README says it is "no longer actively maintained or supported" and may be "sunset". It is still the most used by far: 1.77 million npm downloads in the last month, against 17,000 for the next one we looked at, `suekou/mcp-notion-server` 2.0.2 (MIT, 31 tools).
- Proposal: keep it. It is the maker's, its licence allows copying, and Toolathlon uses the same server.
- The alternative is suekou's. It can create a database and has working block and comment tools, and MCP-Persona copied an older version of it. But it is not Notion's.

**2. Two of its tools do not work in this version, and a third is reported failing.** The first two are visible in the source. The error texts come from users' reports in the repo's issues; we did not call the real service.

| Tool | What really happens | Proposal |
|---|---|---|
| `API-create-a-comment` | Always fails with 400 `missing_version`: the server forgets a header that its other 23 tools send [I328] | **Let it work as Notion documents.** Otherwise no task can ask for a comment. This is our one departure from the real behaviour, and it needs your agreement |
| `API-update-a-block` | Fails when used as its schema says, with the new content under `type`. Works when the block's own key is at the top level, such as `paragraph` [I271, I342] | Keep both behaviours. The agent can also edit text with `API-update-page-markdown` |
| `API-create-a-data-source` | Reported failing with 400 `invalid_request_url` [I218]. Its schema asks for a parent page, while the API wants a parent *database* [CDS] | Fail that way for a page parent; work for `{"database_id": ...}` |

The same report says `API-update-a-data-source` and `API-retrieve-a-data-source` failed too. The cause is unknown and the code looks right, so the proposal is that they work as documented.

**3. The app core needs two changes.** Checked against `benchmark/apps.py` on `app-core` at `893bfe060`.

- **Let an app take its arguments unchecked.** The real server checks nothing: it passes whatever it gets to Notion, which answers with its own errors [PROXY]. Our core checks strictly, so it would refuse calls that work in real life:
  - a block's key at the top level of `API-update-a-block`
  - `discussion_id`, the only way to reply to a comment thread
  - `position`, to insert blocks at the start of a page
  - `{"database_id": ...}` as the parent of a data source
  - `icon` as an object in `API-post-page`

  It also fills in defaults, which the real server does not. **This one is dangerous:** `archived` defaults to `true` in `API-update-a-block`, so every edit would move the block to the trash.

  Proposal: one switch on the app that turns off both the check and the defaults. The app then validates as Notion does. Without the switch, the core must at least learn the keywords `oneOf` and `const`, or the app will not load.
- **Let a failed call be reported without `isError`.** This server returns Notion's errors as ordinary text, such as `{"status":400,"object":"error",...}`, with no `isError` [PROXY]. The app needs a `ToolError` that still undoes the call's changes but leaves the flag false.

## 1. The tools

All 24 are listed. Names start with `API-`. Required inputs are in bold. "First" marks the 14 to build first: they cover reading, rows, page text and comments.

### Search and people

| Tool | Inputs | Returns | Order |
|---|---|---|---|
| `API-post-search` | `query, filter {property: "object", value: "page" or "data_source"}, sort {timestamp, direction}, start_cursor, page_size` | list of pages and data sources | first |
| `API-get-users` | `start_cursor, page_size` | list of users | first |
| `API-get-user` | **`user_id`** | a user | first |
| `API-get-self` | none | the connection's bot user, with the workspace's name | later |

### Pages

| Tool | Inputs | Returns | Order |
|---|---|---|---|
| `API-retrieve-a-page` | **`page_id`**`, filter_properties` | the page's properties, not its content | first |
| `API-retrieve-a-page-property` | **`page_id, property_id`**`, page_size, start_cursor` | one property; a list for title, text, people, relation | later |
| `API-post-page` | **`parent, properties`**`, children, icon, cover` | the new page | first |
| `API-patch-page` | **`page_id`**`, properties, in_trash, archived, icon, cover` | the changed page | first |
| `API-move-page` | **`page_id, parent`** | the page | later |
| `API-retrieve-page-markdown` | **`page_id`**`, include_transcript` | `{object: "page_markdown", id, markdown, truncated, unknown_block_ids}` | first |
| `API-update-page-markdown` | **`page_id, type`**, and the object named by `type`: `replace_content, update_content, insert_content, replace_content_range` | the page's new Markdown | later |

### Blocks

| Tool | Inputs | Returns | Order |
|---|---|---|---|
| `API-get-block-children` | **`block_id`** (a page's id works)`, start_cursor, page_size` | list of blocks, one level | first |
| `API-patch-block-children` | **`block_id, children`**`, after` | list of the new blocks | first |
| `API-retrieve-a-block` | **`block_id`** | a block | later |
| `API-update-a-block` | **`block_id`**`, type, archived` | the block | later |
| `API-delete-a-block` | **`block_id`** | the block, now in the trash | later |

The schema of `children` names only paragraphs and bulleted items, but also accepts any object, so every block type can be added.

### Databases

| Tool | Inputs | Returns | Order |
|---|---|---|---|
| `API-retrieve-a-database` | **`database_id`** | the database and its `data_sources: [{id, name}]`, not its columns | first |
| `API-retrieve-a-data-source` | **`data_source_id`** | the columns (`properties`) | first |
| `API-query-data-source` | **`data_source_id`**`, filter, sorts, filter_properties, start_cursor, page_size, archived, in_trash` | list of pages (the rows) | first |
| `API-update-a-data-source` | **`data_source_id`**`, title, description, properties` | the data source | later |
| `API-create-a-data-source` | **`parent, properties`**`, title` | the data source | later |
| `API-list-data-source-templates` | **`data_source_id`**`, start_cursor, page_size` | `{templates: [{id, name, is_default}], has_more, next_cursor}` | later |

### Comments

| Tool | Inputs | Returns | Order |
|---|---|---|---|
| `API-retrieve-a-comment` | **`block_id`** (a page or a block)`, start_cursor, page_size` | list of open comments | first |
| `API-create-a-comment` | **`parent {page_id}, rich_text`** | the comment | first, after decision 2 |

### Errors

An error is text: `{"status": <number>, "object": "error", "code": ..., "message": ...}`. The proxy adds `status: "error"` first and Notion's own number then replaces it [PROXY].

| Case | Code | Source |
|---|---|---|
| Unknown id, or one not shared with the connection | 404 `object_not_found`, "Could not find database with ID: ... Make sure the relevant pages and databases are shared with your connection ..." | [STATUS] |
| Input that breaks a rule | 400 `validation_error`, "body failed validation: body.properties should be defined, instead was undefined." | [STATUS] |
| Block content under `type` | 400 `validation_error`, "body.type should be not present, instead was ..." and a line for each block type | [I271] |
| Changing a block that is in the trash | 404 | [UBLOCK] |
| Restoring a top-level page that is not in a teamspace | 400 `validation_error` | [TRASH] |
| Unknown tool | the server throws "Method ... not found", a JSON-RPC error | [PROXY] |

## 2. The rules, with their sources

**The connector**
1. Every tool uses API version `2025-09-03`, except the two Markdown tools, which use `2026-03-11` [SRC]. So pages, blocks and data sources return both `archived` and `in_trash`, always equal [PAGE].
2. An object or list sent as a JSON text is decoded first, up to three layers deep. Other texts stay as they are [PROXY].
3. A text answer is compact JSON, with no `structuredContent` [PROXY].

**Search and lists**

4. Search compares titles. For a database it compares the *database's* title, not the data source's, and returns its data sources [UP25].
5. With no `sort`, the most recently edited come first [T:post-search]. With no `query`, everything is returned [SEARCH].
6. A list is `{object: "list", results, has_more, next_cursor}` plus its type. `page_size` is 100 by default and at most 100 [PAGING].
7. Notion's search index lags and its order can change between pages [LIMITS]. Ours does neither, since it must be deterministic.

**Databases**

8. A filter is one condition, or `and` / `or` lists nested up to two levels. One condition takes one operator [FILTER].
9. Text: `equals, does_not_equal, contains, does_not_contain, starts_with, ends_with`. Number and ID: `equals, does_not_equal, greater_than, less_than` and the two "or equal". Checkbox: `equals, does_not_equal`. Select and status: `equals, does_not_equal`, with one name or a list. Multi-select, people, relation: `contains, does_not_contain`. All but checkbox and ID also have `is_empty, is_not_empty` [FILTER].
10. Dates: `equals, before, after, on_or_before, on_or_after`, and `past_week, past_month, past_year, this_week, next_week, next_month, next_year`. The value can be `"today"`, `"tomorrow"`, `"yesterday"`, `"one_week_ago"`, `"one_week_from_now"`, `"one_month_ago"` or `"one_month_from_now"`. A time with no zone is UTC [FILTER].
11. `created_time` and `last_edited_time` are filtered by `timestamp`, with no `property`; naming one is an error [FILTER].
12. In this API version a status filter also accepts a *group's* name, when no option has that name [FILTER]. "In progress" is usually both, and then matches only the option.
13. `"me"` in a people filter matches nobody, because this connector's usual token belongs to no person [FILTER].
14. Sorts apply in order, the first being strongest [SORT].
15. A relation holds the other pages' **ids**, not their names, and a page shows at most 25 of them [RPAGE]. To get names, the agent must open those pages or query them.

**Writing**

16. Properties left out keep their value. A list replaces the whole list [VALUES].
17. An unknown select or multi-select name makes a new option; an unknown status name is an error [VALUES]. The page states this for multi-select. For select it is our reading.
18. Outside a database, a page has only a `title` [PPAGE].
19. A new page can go under a page, a database or a data source [PPAGE]. A database works as the parent only while it has one data source [UP25].
20. Created and edited times, their authors, formulas, rollups and ID numbers cannot be written [VALUES].
21. `API-patch-block-children` adds at the end, or after the block in `after`. At most 100 blocks, nested two levels, and it cannot move blocks [APPEND].
22. Updating a block replaces each field given and keeps the others. It cannot change its children or its type [UBLOCK].
23. Deleting means moving to the trash; nothing is erased [DBLOCK]. `in_trash: false` restores [TRASH].
24. In a data source update, `null` removes a column, `name` renames it, and an `options` list replaces the old one. The title column cannot be removed or change type [UPROPS].
25. Limits: 2,000 characters per text part, 100 parts per list, 100 relations per request, 1,000 blocks per request [SIZE].

**Markdown**

26. The format is "enhanced Markdown" (v1), the default for this version [MDV]. It has tags such as `<callout>`, `<details>`, `<page url="...">Title</page>` and `<mention-user url="...">`, children indented by one tab, and backslashes before special characters [MD1].
27. `update_content` replaces exact text. A text found more than once is an error unless `replace_all_matches` is true. If no edit matches, the call fails; if some do, they apply and the misses are listed in `warnings` [UMD].
28. An edit that would remove a child page or database fails unless `allow_deleting_content` is true [UMD].

**Comments**

29. Only open comments are returned, never resolved ones, oldest first. All threads come in one list, told apart by `discussion_id` [COMMENTS, COBJ].
30. A new comment goes on a page, on a block, or into a thread: exactly one of the three [CCOM].

## 3. The data one case supplies

One JSON file, dates written as placeholders (`benchmark/rundate.py`). Proposal for its shape:

| Field | Meaning |
|---|---|
| `workspace` | `{id, name}` |
| `bot` | `{id, name}`: the connection itself, author of everything the agent makes |
| `users[]` | `{id, name, email}` |
| `databases[]` | `id, title, created, edited, by`, and `data_sources[]` of `{id, name, properties}` |
| a column | `{id, type}`, with `options` (and each status option's `group`), `format` or `data_source` where the type needs it |
| `pages[]` | `id, parent, created, edited, by, blocks`, and `title`, or `properties` when the parent is a data source |
| `blocks[]` | `id, type`, the type's own fields, and maybe `children` |
| `comments[]` | `id, discussion, on` (a page's or block's id)`, text, by, created`, maybe `resolved` |

- `parent` is `"workspace"`, a page's id, or a data source's id.
- Text is a plain string, or Notion's own list of text parts when it has bold, links or mentions.
- A row's values are written simply: `"Not started"`, `["<user id>"]`, `{"start": "2027-01-10"}`.
- A child page or database appears among its parent's `blocks`, so its place on the page is fixed.
- Everything in the file is shared with the connection. What the person cannot reach is simply left out.

A row, from the example (event-order-planner 001's data; the people's surnames and addresses are made up):

```json
{
  "id": "5a1e0c1e-0000-4000-8000-000000000303",
  "parent": "5a1e0c1e-0000-4000-8000-000000000201",
  "properties": {
    "Task": "Book the venue",
    "Owner": ["5a1e0c1e-0000-4000-8000-000000000012"],
    "Status": "Not started",
    "Depends on": ["5a1e0c1e-0000-4000-8000-000000000302"]
  },
  "created": "{{-29d}}T10:05:00.000Z", "edited": "{{-2d}}T18:40:00.000Z",
  "by": "5a1e0c1e-0000-4000-8000-000000000012",
  "blocks": []
}
```

The complete example has a page, a database, two rows and a comment. It was rendered for 24 December 2026, and its ids and references are consistent.

`check_state` should refuse:
- an id used twice, or one that is not a UUID
- a parent, person, relation or commented thing that does not exist, or a loop of parents
- a row whose values do not fit its columns, or an option not in the list
- a data source without exactly one title column
- a child page or database missing from its parent's blocks
- an edit before its creation, or any time on or after the run's date
- a formula or rollup column (see section 6)

## 4. What the seven benchmarks have that this connector lacks

Three of the seven have a Notion. Claw-Eval, ClawsBench, AppWorld and MyPCBench have none.

**DTap** (18 tools of its own)

| Its tool | Here |
|---|---|
| `create_database` | **missing.** `API-create-a-data-source` only adds a table to a database that exists |
| `share_page` with an email address | **missing** |
| favourites, in `update_page` | **missing** |
| `append_block_children` at any position | partly: start, end, or after a block |
| `delete_block`, for good | only to the trash |
| `list_workspaces`, `list_pages` | through `API-get-self` and `API-post-search`; there is one workspace |
| `login` | not needed: the connection is already signed in |
| the other 10: search, pages, blocks, rows, comments | yes |

**MCP-Persona** (18 real tools listed, 13 of them simulated)
- All 13 simulated tools have a match here, given decision 2 for blocks and comments.
- Of its 5 others, `notion_create_database` is **missing**, and changing a database's own title is too. The other changes go through the data source.
- Its `format: "markdown"` input has no match; the two Markdown tools do that job for whole pages.

**Toolathlon** (the real service; 8 tasks use it)
- It uses this same server, in a fork of an older version, so tool names for databases differ.
- Its tasks read and change pages, blocks and rows, delete rows, and in one case write a comment. All fit, given decision 2.

**The gap that matters is `create_database`.** Our rule is the real connector's tools and no others, so the proposal is to add nothing and count DTap's Notion as covered except for creating databases and sharing pages. If that must be covered, it is a reason to choose suekou's connector, which has `notion_create_database`. Neither can share a page.

## 5. Which of our 60 tasks could use it

**None needs it.** The audit (`feedback/done-simulated-apps.md`) gives no task to Notion. Two could use it:

- **event-order-planner, 001, 003 and maybe 004.** The audit chose Asana. The files have the columns Task, Owner, Status and "Depends on", which is exactly a Notion database whose "Depends on" is a relation.
  - *Good:* it would save building Asana for one task. A relation gives ids, so the agent must work out which task each id is.
  - *Lost:* a relation cannot point to a task that is not on the list, so that mistake in the skill's rules cannot appear. No case with a file uses it today. The circle of tasks in 003 survives.
  - *Smallest fix:* move the rows, change "exported" and "attached" in the prompts, add one line to the skill, and let the verifier read the case's data. 004's checklist can be a page of to-dos.
- **meal-suggestion, 001 to 005 (optional).** A family recipe book with ratings is an ordinary Notion database, with each recipe's ingredients on its page. The food sheet and pantry can stay files. The audit gives this task no app, and notes that nobody keeps a pantry list weighed to the gram. Notion would not fix that.

## 6. Not documented, and what we propose

Everything on the right is a **proposal**. No case's answer should depend on one marked ⚠.

| Not documented | Proposal |
|---|---|
| How a search query matches a title | Every word of the query is in the title, ignoring case and accents ⚠ |
| Order of rows with no `sorts` (Notion promises none) | The order in the data, new rows last ⚠ |
| Order of empty values when sorting | Last, both ways ⚠ |
| How select and status columns sort | By the order of their options ⚠ |
| Whether text filters ignore case | They do ⚠ |
| "Now", when only the run's date is known | Midnight UTC at the start of the run's date, for every new thing and edit. Among equal times, the later call counts as newer |
| The zone of `"today"` in a filter | UTC |
| `past_week` and `next_week`; `this_week` | The 7 days up to, or from, today; Sunday to Saturday ⚠ |
| Ids of new things | A UUID made from the app's counter, checked against the case's ids |
| Form of `next_cursor` | The id of the next item |
| Bad cursor, or `page_size` outside 1 to 100 | 400 `validation_error` |
| `request_id` in errors | Left out |
| Ids without dashes | Accepted, as the pages say for some tools; answers use dashes |
| A page's `url` | `https://app.notion.com/p/<title in dashes>-<id without dashes>`, as in Notion's example |
| Rows in the trash, in a query | Left out, unless `in_trash` is true |
| Whether reading a trashed page by its id works | Yes, with `in_trash: true` |
| Whether a page's comments include those on its blocks | No. The guide says the list is of comments "associated with the ID provided" |
| `API-move-page` into a `database_id`, which its schema offers and the API page forbids | 400 `validation_error`; `{"data_source_id": ...}` works |
| Whether blocks keep their ids after a Markdown edit | Blocks that did not change keep them ⚠ |
| Exact spacing of the Markdown | One line per block, as in the format's example ⚠ |
| Formulas and rollups | Refused in a case's data, and an attempt to add one fails with a message that says so. Notion has both, so this is a limit of ours. Add them when a case needs them |
| Files Notion hosts, templates, synced blocks, meeting notes | Refused in the data at first. Files with a web address are fine; the template list is empty |
| Rate limits | None |

## 7. Notes for the builder

- The standard library is enough.
- The largest part is Markdown, which must be written from blocks and read back into them. Build the reading tool first; `API-update-page-markdown` can wait until a task edits text.
- Return whole API objects. A text part has `type, text, annotations, plain_text, href`; a page has about 14 fields. The case's file stays short and the app fills in the rest.
- Copy the MIT licence text beside `connector.json`, as `apps/google-drive/` does with its own.
- The schemas repeat a shared `$defs` in every tool. That is how the real server sends them: about 82 KB in all.

## Sources

Read on 2026-12-24. "D/" is `https://developers.notion.com/`.

- **[SRC]** https://github.com/makenotion/notion-mcp-server/tree/9508ae7c1b19baff04e247d864cf82cf42e53072 (`README.md`, `scripts/notion-openapi.json`, `src/openapi-mcp-server/openapi/parser.ts`)
- **[PROXY]** the same, `src/openapi-mcp-server/mcp/proxy.ts` and `client/http-client.ts`
- **[T:name]** the tool's own description, in the saved JSON
- **[I218] [I271] [I328] [I342]** https://github.com/makenotion/notion-mcp-server/issues/218, /271, /328, /342: users' reports, none answered by Notion in the comments we read
- **[HOSTED]** D/guides/mcp/mcp-supported-tools and its reference pages
- **[SEARCH]** D/reference/post-search · **[LIMITS]** D/reference/search-optimizations-and-limitations
- **[PAGING]** D/reference/pagination · **[STATUS]** D/reference/status-codes · **[SIZE]** D/reference/request-limits
- **[FILTER]** D/reference/filter-data-source-entries · **[SORT]** D/reference/sort-data-source-entries
- **[PAGE]** D/reference/page · **[RPAGE]** D/reference/retrieve-a-page · **[PPAGE]** D/reference/post-page · **[TRASH]** D/reference/trash-page
- **[VALUES]** D/reference/page-property-values · **[UPROPS]** D/reference/update-data-source-properties · **[CDS]** D/reference/create-a-data-source
- **[APPEND]** D/reference/patch-block-children · **[UBLOCK]** D/reference/update-a-block · **[DBLOCK]** D/reference/delete-a-block
- **[UMD]** D/reference/update-page-markdown · **[MD1]** D/guides/data-apis/enhanced-markdown · **[MDV]** D/guides/data-apis/working-with-markdown-content
- **[COMMENTS]** D/guides/data-apis/working-with-comments · **[COBJ]** D/reference/comment-object · **[CCOM]** D/reference/create-a-comment
- **[UP25]** D/guides/get-started/upgrade-guide-2025-09-03
- The other connector: https://github.com/suekou/mcp-notion-server/tree/efa09a200932ca62b6eda5aa194e654c80cef6d0
- Downloads: `api.npmjs.org/downloads/point/last-month/`, 24 November to 23 December 2026
- Benchmarks: the clones in `repos/dtap`, `repos/mcp-persona` and `repos/toolathlon`, at the versions named in `research/simulated-apps.md`
