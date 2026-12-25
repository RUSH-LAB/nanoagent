# Specification: the simulated Google Forms app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-google-forms`, `apps/google-forms/`, on top of `app-google-docs-sheets`: a form is a file in the data of `apps/google-drive`, so a case gives both apps the same data file.

## Connector

**google_workspace_mcp** v2.11.0, https://github.com/taylorwilsdon/google_workspace_mcp at `a8259998` (MIT, LICENSE kept): the connector and commit `apps/google-drive` already uses.

| Candidate | Licence | Why not |
|---|---|---|
| Google's own | | none: `docsmcp.googleapis.com` has no Forms counterpart (`formsmcp` answers 404) |
| matteoantoci/google-forms-mcp `96f7fa1f` (Toolathlon) | GPL-3.0 | cannot be copied here; no way to change or delete a question |
| DTap's `google_form/main.py` `09416d38` | Apache-2.0 | one form only, whose whole schema is replaced at once; not Google's shape |

`connector.json` is made from the signatures and docstrings, read and not run. The same script reproduces 8 of the Drive app's 12 tools exactly; the other 4 have types or docstrings it does not read, and none of the Forms tools has them.

## Tools: 6

`create_form, get_form, set_publish_settings, get_form_response, list_form_responses, batch_update_form`: all the connector's Forms tools. A form is found by name with `search_drive_files` of `apps/google-drive`, and renamed, copied, shared and trashed there.

DTap's `submit` and `clear_submissions` have no counterpart: the Forms API neither sends nor deletes responses. There is no summary tool: the agent reads the responses and counts.

## Rules and sources

Under https://developers.google.com/workspace/forms/api/ unless said otherwise.

| Rule | Source |
|---|---|
| Requests of a batch run in order, all or none; an index is of the form as it then is | guides/update-form-quiz; reference forms/batchUpdate |
| updateMask: only what it names changes; an ID cleared by it is made anew | reference forms/batchUpdate, UpdateItemRequest |
| Fields, enums, which question kinds and options go where; images aside | reference/rest/v1/forms |
| **A form the API creates after 30 June 2026 is unpublished** until set_publish_settings; before, published | guides/api-changes-to-google-forms |
| Unpublished and accepting responses is an error; a legacy form has no publish settings | reference/rest/v1/forms |
| New forms collect verified emails for Workspace accounts, none for others | reference/rest/v1/forms, EmailCollectionType |
| documentTitle (the name in Drive) can be set only on creation | reference/rest/v1/forms, Info |
| Which questions have correct answers and which feedback; turning the quiz off deletes the grading | guides/setup-grading; QuizSettings |
| How answers are written; a page of 0 is up to 5000 | reference/rest/v1/forms.responses |
| Scale from 0 or 1 to 3 to 10; rating 3 to 10 | developers.google.com/apps-script/reference/forms: ScaleItem, RatingItem |

support.google.com refused automated reading, so nothing rests on the Help Center.

## Data a case supplies

One of the `files` of Drive's data:

```json
{"id": "1RSVPform", "name": "RSVP: Q4 launch", "mimeType": "application/vnd.google-apps.form", "parents": ["<root>"],
 "createdTime": "2026-02-20T15:00:00Z", "modifiedTime": "2026-02-21T09:30:00Z",
 "permissions": [{"type": "user", "role": "owner", "emailAddress": "tom@acme.ai"}],
 "content": {
  "responderUri": "https://docs.google.com/forms/d/e/1FAIpRSVP/viewform", "info": {"title": "Q4 Launch Review RSVP"},
  "settings": {"emailCollectionType": "RESPONDER_INPUT"}, "publishState": {"isPublished": true, "isAcceptingResponses": true},
  "items": [{"itemId": "i2", "title": "Will you attend?", "questionItem": {"question": {"questionId": "q2", "required": true,
             "choiceQuestion": {"type": "RADIO", "options": [{"value": "Yes"}, {"value": "No"}]}}}}],
  "responses": [{"responseId": "r1", "createTime": "2026-02-22T10:00:00Z", "lastSubmittedTime": "2026-02-22T10:00:00Z",
                 "respondentEmail": "alice@acme.ai", "answers": {"q2": ["Yes"]}}]}}
```

A quiz's responses also have `grades` {questionId: {score, maybe correct and feedback}}; the total is worked out, and `correct` is refused on an answer that is not the same as the key. Give a form a `modifiedTime` before its first response: a response sent after it must fit the questions, while an earlier one may answer questions that were changed since.

## Not documented, and our choice

- Whether a new form is published: the guide says no after 30 June 2026, while reference forms/create still says it is when `unpublished` is unset. We follow the guide.
- A form made without document_title is called "Untitled form" in Drive.
- Refused: line breaks in titles, options and labels; two equal options; a correct answer that is no option once the whole batch is made; grading outside a quiz; deleting a section an option goes to.
- An item moves to its new index as counted without it.
- Answers stay when their question is changed or deleted, and are not graded again.
- Responses are listed oldest first. Publishing does not change modifiedTime; other changes do.
- Reading a form or its responses needs the right to edit it. One in the trash is still read and changed. Who may answer a published form is not in the data.
- A copy made in Drive has the questions and settings, no responses, its own address, and is published or not as any new form.
- Refused by name: images, videos, links in feedback, question groups without a grid, grading of a grid, file upload questions (the API makes none either).
