# Google Docs and Google Sheets apps: specification

Written 24 December 2026 from Google's public pages and the live servers' tool lists. Nobody signed in, so no real answer from a real document or sheet was seen. Nothing in the repo was changed. A source is in brackets, such as [T:read_doc]; "proposal" marks a choice of ours, never a fact about Google.

**Copy the tools from the servers.** Both answer `initialize` and `tools/list` without signing in. Beside this file:

| File | What it is |
|---|---|
| `spec-google-docs-app-connector.json`, `spec-google-sheets-app-connector.json` | each server's `serverInfo`, `instructions` and `tools`, unchanged: ready to be the app's `connector.json` |
| `spec-google-docs-app-api-schemas.json`, `spec-google-sheets-app-api-schemas.json` | every type of the API beneath, from Google's public API description (Docs v1, revision 20261217; Sheets v4, revision 20261216). The two big update tools describe their requests only in prose, so check requests against these |

## Answers first

| Question | Answer |
|---|---|
| Which connector? | **Google's own**, `docsmcp.googleapis.com` and `sheetsmcp.googleapis.com`, generally available since 24 November 2026 [REL-D, REL-S]. It is the maker's, its list is readable without an account, and Gmail and Calendar already copy its sisters |
| How many tools? | **Docs 2, Sheets 9.** But `update_doc` takes 46 kinds of request and `update_spreadsheet` 74: that is where the work is |
| Can they find, create, share or delete a file? | **No.** Both work on a file id only, "the same as file_id from Drive tools" [T:read_doc]. A case with a Doc or a Sheet therefore always has Drive too |
| Can a document disagree with its copy in Drive? | Not if there is no copy. Proposal: one data file, held once in memory, that all three apps read and change (section 4) |
| Does a done task need them? | 9 of the 60 could use them. Only baseball-elimination-proof cannot be done with Drive alone: Drive exports a sheet's first tab only [EXP] |

## Three decisions for you

1. **The shared data file** (section 4). It needs a small change to `benchmark/apps.py` and `benchmark/plugins.py`, and a few lines in Drive's `app.py`. Best decided while app-core is being corrected.
2. **Editing a shared file.** Google's servers ask the person before changing a file that others can see, and refuse with error `-32021` when the client cannot ask; an unshared file is edited freely [ELIC]. Proposal: refuse in the same words, as the Gmail app does, unless the case says the person earlier chose "Always allow this tool", a documented choice [ELIC]. Without that switch, no task could have the agent fill in a shared sheet.
3. **Drive's connector.** Our Drive copies the open-source google_workspace_mcp v2.11.0, while Gmail, Calendar and these two copy Google's. Google's own Drive server also lists its tools without an account (18 on `/mcp/v1`, 12 on `/mcp/v1self`). They work together either way. My proposal is to keep ours:
   - *For ours:* its code is public, so we know its answers exactly. It can take a file out of the trash and stop sharing it, which DTap's apps do and Google's cannot.
   - *For Google's:* a person with Google's Docs would more likely have Google's Drive too, and `feedback/done-simulated-apps.md` lists Google's tools for the tasks. It clearly creates an empty Doc or Sheet. Ours takes the type of a Google Doc, but the connector's description says it stores files "without converting them", so how the real one behaves there is unsure.

## 1. The tools

`/mcp/v1` and `/mcp/v1self` give identical lists for both servers (compared on 24 December), so there is no choice between them. `!` marks a required input.

### Google Docs

**`read_doc`** (read-only) [T:read_doc]: "retrieves a JSON representation of the Google Doc given its document ID."
- **In:** `documentId`!, `commentsIncluded` (default no), `suggestionsViewMode`: `DEFAULT_FOR_CURRENT_ACCESS` (default), `SUGGESTIONS_INLINE`, `PREVIEW_SUGGESTIONS_ACCEPTED`, `PREVIEW_WITHOUT_SUGGESTIONS`. With comments, the two previews are not allowed.
- **Out:** `{content}`, an object. No paging.

**`update_doc`** [T:update_doc]: "Updates a document using batch update requests."
- **In:** `documentId`!, `requests[]`, `writeControl` of `requiredRevisionId` or `targetRevisionId`, and `writeMode` (`EDIT`, `SUGGEST`).
- **Out:** `replies[]`, and `writeControl` with the new revision.

Its 46 kinds of request:

| Group | Kinds | Order |
|---|---|---|
| Text | `insertText`, `deleteContentRange`, `replaceAllText` | first |
| Style | `updateTextStyle`, `updateParagraphStyle`, `createParagraphBullets`, `deleteParagraphBullets` | first |
| Tables | `insertTable`, `insertTableRow`, `insertTableColumn`, `deleteTableRow`, `deleteTableColumn` | first |
| Comments | `insertComment`, `addCommentReply` (also resolves and reopens), `updateCommentPost` | first |
| Suggestions | `acceptSuggestion`, `rejectSuggestion`, `deleteSuggestion`, and `writeMode: SUGGEST` | first |
| Tabs, named ranges | `addDocumentTab`, `deleteTab`, `updateDocumentTabProperties`, `createNamedRange`, `deleteNamedRange`, `replaceNamedRangeContent` | second |
| Page parts | `createHeader`, `createFooter`, `createFootnote`, `deleteHeader`, `deleteFooter`, `insertPageBreak`, `insertSectionBreak`, `insertPerson`, `insertRichLink`, `insertDate` | second |
| Looks only | `updateTableColumnProperties`, `updateTableCellStyle`, `updateTableRowStyle`, `mergeTableCells`, `unmergeTableCells`, `pinTableHeaderRows`, `updateDocumentStyle`, `updateSectionStyle`, `updateNamedStyle` | second |
| Images | `insertInlineImage`, `replaceImage`, `deletePositionedObject` | second; the first two fetch a public address, which the app cannot |

### Google Sheets

| Tool | In | Out |
|---|---|---|
| `get_values` (read-only) | `spreadsheetId`!, `range`! | `range`, `values[][]`; empty last rows and columns are left out |
| `get_spreadsheet` (read-only) | `spreadsheetId`!, `ranges[]`, `includeGridData` (default no), `fields[]`, `commentsIncluded` (default no) | `content`: the API's `Spreadsheet` |
| `update_values` | `spreadsheetId`!, `range`!, `values`! | `content`: the API's answer plus a `status` |
| `update_formulas` | `spreadsheetId`!, `range`!, `formulas`! | same |
| `append_values` | `spreadsheetId`!, `range`!, `values`! | same |
| `batch_clear_values` | `spreadsheetId`!, `ranges`! | same |
| `insert_dimension` | `spreadsheetId`!, `sheetId`!, `dimension`! (`ROWS`, `COLUMNS`), `startIndex`!, `endIndex`!, `inheritFromBefore` | same |
| `copy_sheet_to_another_spreadsheet` | `spreadsheetId`!, `sheetId`!, `destinationSpreadsheetId`! | the new tab's properties plus a `status` |
| `update_spreadsheet` | `spreadsheetId`!, `requests`!, `writeControl.requiredRevisionId` | same as the API's `batchUpdate`, plus a `status` |

`update_spreadsheet` takes all 74 kinds the API has:

| Group | Kinds | Order |
|---|---|---|
| Cells | `updateCells`, `repeatCell`, `appendCells`, `findReplace`, `copyPaste`, `cutPaste`, `pasteData`, `textToColumns`, `trimWhitespace`, `deleteDuplicates`, `sortRange` | first |
| Rows, columns, ranges | `insertDimension`, `deleteDimension`, `moveDimension`, `appendDimension`, `insertRange`, `deleteRange`, `updateDimensionProperties` | first |
| Tabs, file | `addSheet`, `deleteSheet`, `duplicateSheet`, `updateSheetProperties`, `updateSpreadsheetProperties` | first |
| Filters, names, comments | `setBasicFilter`, `clearBasicFilter`, `addFilterView`, `updateFilterView`, `deleteFilterView`, `duplicateFilterView`, `addNamedRange`, `updateNamedRange`, `deleteNamedRange`, `insertComment`, `addCommentReply`, `updateCommentPost`, `deleteComment`, `deleteCommentReply` | first |
| Protection, validation, charts | `addProtectedRange`, `updateProtectedRange`, `deleteProtectedRange`, `setDataValidation`, `addChart`, `updateChartSpec`, `deleteEmbeddedObject` | second; a chart is kept as its description, never drawn |
| Tables, groups, looks | `addTable`, `updateTable`, `deleteTable`, `addSlicer`, `updateSlicerSpec`, `addDimensionGroup`, `updateDimensionGroup`, `deleteDimensionGroup`, `addBanding`, `updateBanding`, `deleteBanding`, `addConditionalFormatRule`, `updateConditionalFormatRule`, `deleteConditionalFormatRule`, `mergeCells`, `unmergeCells`, `updateBorders`, `autoResizeDimensions`, `updateEmbeddedObjectPosition`, `updateEmbeddedObjectBorder` | second |
| Odd ones | `autoFill`, `randomizeRange`, `createDeveloperMetadata`, `updateDeveloperMetadata`, `deleteDeveloperMetadata` | second |
| BigQuery | `addDataSource`, `updateDataSource`, `deleteDataSource`, `refreshDataSource`, `cancelDataSourceRefresh` | not built: they need a Google Cloud project |

A kind not built must fail by name and never be skipped. The tool's description still lists it, because we copy that text.

## 2. The rules

**Both**

| # | Rule | Source |
|---|---|---|
| 1 | The Drive file's id is the document's or spreadsheet's id | [T:read_doc, T:update_doc]; for Sheets [CON-S] shows it in the file's address |
| 2 | Requests run in order. If one is invalid, none is applied | [T:update_doc, T:update_spreadsheet] |
| 3 | Each request has one reply, in the same order, empty when there is nothing to say | [BAT-S, RES-D] |
| 4 | A `requiredRevisionId` that is not the latest gives a 400 error and changes nothing | [T:update_doc, T:update_spreadsheet] |
| 5 | A field mask lists what changes. A field in the mask but not in the message is cleared. `*` means all | [MASK] |
| 6 | Someone who may only view gets a document without its suggestions; asking for them fails with 403 | [T:read_doc] |
| 7 | You can change or delete only your own comment posts | [SUG, REQ-S] |
| 8 | On a personal account reading never asks; changing an unshared file does not ask; changing a shared one does. In an organization, reading a file from outside it also asks | [ELIC] |

**Docs**

| # | Rule | Source |
|---|---|---|
| 9 | A document has tabs, a tab has a body, and a body is a list of paragraphs, tables and section breaks | [STR] |
| 10 | Positions count UTF-16 units, so most emoji count as two. Each header, footer and footnote counts from its own start | [STR] |
| 11 | The body starts with a section break at 0, so its text starts at 1 | [T:update_doc] |
| 12 | A paragraph ends with a newline. A text run never crosses a paragraph | [STR] |
| 13 | Text goes only inside an existing paragraph. A new line makes a new paragraph with the same style and bullet | [REQ-D] |
| 14 | Not allowed: deleting half an emoji, a body's or cell's last newline, part of a table, or the newline before a table | [REQ-D] |
| 15 | A new table gets a newline before it, so it starts one place after the position asked for | [REQ-D] |
| 16 | `replaceAllText` works on every tab unless `tabsCriteria` names some, and its reply counts the changes | [REQ-D, RES-D] |
| 17 | Only `SUGGESTIONS_INLINE` gives positions that can be used for an edit | [SUG] |
| 18 | In `SUGGEST` mode, eight kinds fail: `addDocumentTab`, `createNamedRange`, `deleteFooter`, `deleteHeader`, `deleteNamedRange`, `deleteTab`, `updateDocumentTabProperties`, `updateTableColumnProperties` | [SUG] |
| 19 | Accepting a suggestion takes edit access; rejecting takes edit access or being its author; deleting takes being its author | [SUG] |

**Sheets**

| # | Rule | Source |
|---|---|---|
| 20 | `Sheet1!A1:B2`, `Sheet1!A:A`, `Sheet1!1:2`, `Sheet1!A5:A` and `Sheet1` are ranges. With no tab name, the first visible tab is meant. Names with spaces need single quotes. A named range wins over a tab of the same name. R1C1 works too | [CON-S] |
| 21 | Values come back as shown on screen: `$1.23`, not `1.23` | [GET, RENDER], for the API |
| 22 | The answer's `range` is the whole range asked for, though empty last rows and columns are left out | [VAL] |
| 23 | When writing, `null` leaves a cell alone and `""` empties it | [T:update_values] |
| 24 | Appending finds the last table that touches the range and writes under it, from its first column. The guide's example gives eight ranges with their results: use them all as a check | [APP] |
| 25 | Appending overwrites what is under the table, unless told to insert rows. The connector has no input for that | [APP, T:append_values] |
| 26 | Clearing removes values and keeps formats and validation | [CLR] |
| 27 | Dates are numbers: days since 30 December 1899. The format decides how they look | [FMT] |
| 28 | Formulas are worked out when read. `TODAY()` is the current date | [RENDER, FN] |
| 29 | Tab ids do not change when a tab is renamed. Using an existing id for a new tab is an error | [CON-S, REQ-S] |
| 30 | In a new column or row, `inheritFromBefore` needs a start above 0 | [T:insert_dimension] |
| 31 | `deleteDuplicates` keeps the first row, and ignores letter case, format and formula | [REQ-S] |
| 32 | A sort uses its later keys only to break ties | [REQ-S] |

## 3. What a case supplies

One file, in the form of Drive's data. A Doc or Sheet is an ordinary Drive file whose `content` may now also be an object. A plain text stays allowed, so Drive's cases do not change.

| Where | Field | Meaning |
|---|---|---|
| top level | `approved` | optional: tools the person allowed for good, such as `["update_values"]` (decision 2) |
| a Doc's `content` | `tabs[]` | `title`, `body[]`; maybe `id`, `headers`, `footers` |
| | an item of `body` | a text (a normal paragraph), or an object: `{"style": "HEADING_1", "text": ...}`, `{"bullet": 0, "text": ...}`, `{"runs": [{"text", "bold", "link"...}]}`, `{"table": [[cell, ...], ...]}` |
| | `comments[]`, `suggestions[]` | optional: author's address, text, quoted text, replies, status |
| a Sheet's `content` | `timeZone`, `sheets[]` | `locale` is always `en_US` |
| | a tab | `id`, `title`, `rows[][]`; maybe `columns[]`, `hidden`, `frozenRows`, `merges`, `filter`, `protected` |
| | a cell | a number, a yes or no, a text, `null`, or a text starting with `=` (a formula). An object when it has its own format, note or link |
| | `columns[]` | one a column: `{}` or `{"format": "$#,##0.00"}`. In a column with a date format, write `2026-10-05`; the app turns it into Google's number |
| | `namedRanges`, `comments` | optional |

Positions, revision ids, formula results, shown values and the CSV are worked out by the app and never stored, so nothing in the file can contradict anything else.

Example: the first rows of expense-settler 001, and a made-up trip note. The address is made up.

```json
{
  "user": "maya@example.com",
  "root": "0AMayaRoot",
  "people": {
    "maya@example.com": "Maya"
  },
  "groups": {},
  "drives": [],
  "files": [
    {
      "id": "1TripExpenses",
      "name": "Beach trip expenses",
      "mimeType": "application/vnd.google-apps.spreadsheet",
      "parents": ["0AMayaRoot"],
      "createdTime": "{{-9d}}T15:02:00Z",
      "modifiedTime": "{{-2d}}T18:40:00Z",
      "permissions": [
        {"type": "user", "role": "owner", "emailAddress": "maya@example.com"},
        {"type": "anyone", "role": "writer"}
      ],
      "content": {
        "timeZone": "America/New_York",
        "sheets": [
          {
            "id": 0,
            "title": "Sheet1",
            "columns": [{}, {}, {"format": "0.00"}, {}],
            "rows": [
              ["Expense", "Paid by", "Amount", "Split between"],
              ["Hotel room for two", "Maya", 100, "Maya, Jonah"],
              ["Concert tickets (Theo brought a friend)", "Jonah", 90, "Jonah, Theo x2"]
            ]
          }
        ]
      }
    },
    {
      "id": "1TripNotes",
      "name": "Trip notes",
      "mimeType": "application/vnd.google-apps.document",
      "parents": ["0AMayaRoot"],
      "createdTime": "{{-9d}}T15:10:00Z",
      "modifiedTime": "{{-9d}}T15:12:00Z",
      "permissions": [
        {"type": "user", "role": "owner", "emailAddress": "maya@example.com"}
      ],
      "content": {
        "tabs": [
          {
            "title": "Tab 1",
            "body": [
              {"style": "HEADING_1", "text": "How we split"},
              "Everyone logs what they paid in the sheet."
            ]
          }
        ]
      }
    }
  ]
}
```

Indent the file: `rundate.render` refuses a leftover `}}`.

`check_state()` should refuse: an object as `content` of anything but a Doc or Sheet, two tabs with the same id or title, a row longer than its `columns`, a date column holding anything else than a date, an unknown time zone, a formula with a function the app lacks, a merge or named range outside its tab, a comment by someone not in `people`, and a structured Doc or Sheet in a case that does not also list that app.

## 4. One file in three apps (proposal)

**The rule: the file is stored once.** The case gives each app the same path, and the apps then share one object in memory:

```json
"apps": {
  "google-drive": "use-cases/apps/001.json",
  "google-sheets": "use-cases/apps/001.json"
}
```

Name, sharing, trash, dates and content each exist in one place:

| Fact | Kept in | Who works it out for the others |
|---|---|---|
| Title | the file's `name` | renaming through any app changes it for all |
| Who may read or edit | the file's `permissions` | Docs and Sheets ask the case's Drive app |
| Last change | `modifiedTime`, `version`, `lastModifyingUser` | whichever app made the change, by one Drive method |
| Content | the file's `content` | Drive asks the Docs app for the text, or the Sheets app for the first tab as CSV |

**Changes to the shared part**
1. `UseCase.app_data` reads and renders each *path* once, so two apps with one path get the same object.
2. Each app is given the case's other apps, so Sheets can ask Drive for a role and Drive can ask Sheets for a CSV. `apps.load` takes one app at a time today.
3. `Connectors.call` puts back the state after a failed call by swapping in the copy it took before. It must do so for every app on that data, and run `check_state()` on all of them after each call. Otherwise Drive would keep an old index after Docs changes something.

`state.json` is then written once an app, with equal contents. A verifier can read any of them.

**Changes to Drive's `app.py`**
- One method gives a file's text. It is used wherever `content` is read now: the size, `get_drive_file_content`, append and prepend, and full-text search.
- Writing content to a Doc or Sheet through Drive replaces the text and keeps the comments, as the connector's description says. The editor app reads a text as plain paragraphs, or as a one-tab CSV.
- `copy_drive_file` must deep-copy `content`. Today it copies the reference, which is harmless for text, but two files would then share one object.

**What I ruled out**
- *Two data files, checked for equality at the start.* They drift apart at the first edit.
- *Storing the text and the structure side by side.* It is the same fact twice, and each writer must fix both.
- *Docs and Sheets as part of the Drive app.* Drive's connector does not have these tools.

No new files, no new syntax in the case, and a task's hash already covers every app it lists.

## 5. What the seven benchmarks do that the connector cannot

Only four of the seven have rows here: DTap (Docs 30 tools, Sheets 36), ClawsBench (Docs), Toolathlon (Sheets, on the live service) and Claw-Eval (its Notes service, which our table joins to Docs). "Drive" is our Drive app as it is on `app-core`.

| Operation | In | With Docs or Sheets | With Drive |
|---|---|---|---|
| Create a Doc or Sheet | DTap, ClawsBench, Toolathlon | no | our app does it through `create_drive_file` with Google's type; unsure in the real connector (decision 3) |
| List, search, rename, star, move, copy | DTap, ClawsBench, Toolathlon | rename only, for Sheets | yes |
| Trash and take back | DTap | no | yes |
| Share, change or remove access, link sharing | DTap, ClawsBench, Toolathlon, Claw-Eval | no | yes |
| Folders | DTap, Toolathlon | no | yes, but not a folder's colour |
| Read formulas | Toolathlon | yes: `get_spreadsheet` with grid data | |
| Find a cell by its text | Toolathlon | no search tool; the agent reads and looks | |
| Delete a comment | DTap, ClawsBench | Sheets yes. **Docs: the API has it, the tool's list does not** | no |
| Insert an image from data | DTap | no: only from a public web address | no |
| **Name, list and restore versions** | DTap, both apps | no | **no** |
| **Delete for good** | DTap, both apps | no | **no.** Google blocks it for outside agents [ELIC] |
| Filter notes by tag; participants; length | Claw-Eval | no such fields; write them in the document | by date only |

**So two things are out of reach: versions and permanent deletion.** Google's own Drive server lists revisions, but does not name or restore them. Proposal: accept both gaps and say so in the table. Adding tools the real connector lacks would break our first rule.

Not checked: the 12 calls ClawsBench counts for Docs are not public in its repository. I used the 16 of env0, the later version of the same service: 3 for documents, 9 for comments and replies, 4 for permissions.

## 6. The 60 done tasks

Nine, all from the audit (`feedback/done-simulated-apps.md` on `done-audit`). For each, a Drive app is already planned; this says what a Sheet or Doc adds.

| Task | Becomes | Worth it? |
|---|---|---|
| baseball-elimination-proof (optional) | one Sheet, tabs `Teams` and `Schedule` | **Needs Sheets**: Drive gives only the first tab |
| expense-settler (001 to 004, 006, 007, 009, 010) | a one-tab Sheet | Drive is enough; Sheets is what a person would connect. **Best first try**: small, and no dates |
| tonylexfi-budget-portfolio (002, 004, 006, 007, 009) | a one-tab Sheet | Drive is enough |
| debt-payoff-plan (001, 009; optional) | a one-tab Sheet. Money and percent formats matter: `$4,218.77`, `24.49%` | Drive is enough |
| sz-fefo-allocation | a one-tab Sheet with date columns | Drive is enough |
| logical-expression-grading | the key as a Doc, the answers as a Sheet | Drive is enough; the one task for both apps |
| invoice-reconciliation | the payments as a Sheet, beside QuickBooks | Drive is enough. Numbers such as `000412` must be written as text, or the zeros go |
| aiib-delegation-entitlement | HR's staff directory and units list as Sheets | Drive is enough |
| access-control-policy-evaluator | the "Lab groups" list as a Sheet | Drive is enough |

- **No task becomes trivial.** The connector sorts and filters, but settles no debts and picks no lots. An agent could write a formula into the sheet instead of computing. That is real use.
- **One small new trap:** `get_values` leaves out empty cells at the end of a row. That touches 305 rows of baseball-elimination-proof, 15 of tonylexfi-budget-portfolio and 3 of debt-payoff-plan, whose last cell is empty today.
- None of the nine changes a file, so decision 2 does not hold them up.

## 7. Not documented, with proposals

No case's answer should depend on a row marked ⚠.

| Not documented | Proposal |
|---|---|
| What `read_doc` returns. Its description says a JSON representation with structure; its output schema calls it "the verbalized text content" | The API's `Document`, in its form with `tabs`: comments require that form [GETD], and `update_doc` needs the positions |
| ⚠ How much of the styling `read_doc` gives | Every field set in the document, and none of the default named styles |
| Whether `update_values` and `append_values` read `"=A1"` or `"10/5/2026"` as typed or as plain text | ⚠ Plain text. The separate `update_formulas` points that way |
| Whether `get_values` gives shown values | Yes, the API's default [GET] |
| What `status` holds in Sheets' answers | ⚠ `"SUCCESS"` |
| Where a caller gets a Sheet's revision id: neither the API's `Spreadsheet` nor its answer to a write has such a field | ⚠ Give it nowhere, as documented. Any id but the current one gives the 400 error |
| Form of a revision id: "an opaque string" [DOC] | A hash of the content |
| Whether `update_doc` takes the seven kinds the API has and its list lacks. Its input says any valid API request | ⚠ Take `deleteComment` and `deleteCommentReply`; refuse the five dropdown ones by name |
| Whether an unknown field in a request fails | Yes, a 400 error naming it |
| Which functions to support, out of the 516 rows in Google's list [FN] | About 70: arithmetic, `SUM` to `SUMIFS`, `COUNT` to `COUNTIFS`, averages, rounding, `IF` family, lookups, `INDEX`, `MATCH`, text, dates, `FILTER`, `SORT`, `UNIQUE`, `SUMPRODUCT`. A case with another is refused at load. An agent that writes another gets an error saying the simulation lacks it, never a wrong value |
| "Now", when only the run's date is known | Midnight at the start of the run's date. `NOW()` equals `TODAY()` |
| `RAND` and similar; `randomizeRange` | `RAND` is refused as above. ⚠ `randomizeRange` uses a fixed shuffle |
| Ids of new tabs, comments and ranges: Google's are random | From the app's counter |
| Regular expressions: Sheets follows Java's rules [REQ-S] | ⚠ Python's. Refuse a pattern Python cannot read |
| How a number looks with no format | ⚠ Up to 10 digits, no thousands comma |
| Plain-text export of a table in a Doc | ⚠ One line a cell |
| Which tabs a CSV written through Drive replaces | ⚠ All: the file becomes one tab |
| Whether a commenter may add comments and suggestions here | Yes, as in Drive's roles |
| Editing a protected range one may not edit | An error; nothing changes |
| Reading a trashed file | Works, as in our Drive app |
| Calling Docs with a Sheet's id, or with a PDF's or .xlsx's | ⚠ A 400 error saying the operation is not supported for this file |
| Wording of errors: Sheets documents only "400 Bad Request" [ERR] | `isError: true` with the API's status and a plain sentence: 404 for an unknown id, 403 for no access, 400 for a bad range |
| Images: the real server fetches them | Fail: this app has no network |
| Size limits | None checked. The real ones are 1.02 million characters and 20 million cells [LIM] |

One signed-in session with a throwaway account would settle most of these. Try: `read_doc` on a document with a table and a suggestion; `update_values` with `=1+1` and a date; `append_values` once; one bad range; one unknown id.

**For the builder**
- The input schemas use only keywords that `apps.py` already knows. The requests inside are open objects, so the app must check them itself, against the API schemas file.
- Text positions: count with `len(text.encode("utf-16-le")) // 2`.
- The formula engine is the largest and riskiest piece. Give it its own review.

## Sources

Read on 24 December 2026. `B` is https://developers.google.com/workspace

- [T:name] the tool's description on the live server, saved beside this file; its page is `B/docs/api/reference/mcp/tools_list/<name>` or `B/sheets/api/reference/mcp/tools_list/<name>`
- [REL-D] B/docs/release-notes, [REL-S] B/sheets/release-notes (24 and 26 November 2026)
- [ELIC] B/guides/mcp-elicitation
- [STR] B/docs/api/concepts/structure
- [SUG] B/docs/api/how-tos/suggestions
- [DOC] B/docs/api/reference/rest/v1/documents, [GETD] .../documents/get, [REQ-D] .../documents/request, [RES-D] .../documents/response
- [CON-S] B/sheets/api/guides/concepts
- [REQ-S] B/sheets/api/reference/rest/v4/spreadsheets/request, [BAT-S] B/sheets/api/reference/rest/v4/spreadsheets/batchUpdate
- [VAL] B/sheets/api/reference/rest/v4/spreadsheets.values, [GET] .../spreadsheets.values/get, [CLR] .../spreadsheets.values/batchClear
- [APP] B/sheets/api/guides/values#append_values
- [RENDER] B/sheets/api/reference/rest/v4/ValueRenderOption
- [MASK] B/sheets/api/guides/field-masks
- [FMT] B/sheets/api/guides/formats
- [ERR] B/sheets/api/troubleshoot-api-errors
- [EXP] B/drive/api/guides/ref-export-formats
- [FN] https://support.google.com/docs/table/25273
- [LIM] https://support.google.com/drive/answer/37603
- API descriptions: https://docs.googleapis.com/$discovery/rest?version=v1 and https://sheets.googleapis.com/$discovery/rest?version=v4
- Benchmarks' code: the clones in `repos/`, read only: DTap `dt_arena/mcp_server/googledocs` and `googlesheets`, env0 `mock-gdoc`, Toolathlon's `mcp-google-sheets`, Claw-Eval `mock_services/notes`
- Our code: `app-core` at 893bfe060
