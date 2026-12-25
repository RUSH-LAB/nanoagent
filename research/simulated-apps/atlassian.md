# Spec: a simulated Atlassian site (`apps/atlassian/`)

Jira and Confluence of one Cloud site behind one connector. Covers the rows Atlassian, Confluence alone and SprintBoard.

## Connector

- Built: **sooperset/mcp-atlassian v0.24.11**, commit `3a264665cbe7c9a4a1dedf67ddb5e7f9b3340567`, MIT (its licence is kept beside the app). It serves both products, Jira tools as `jira_*` and Confluence tools as `confluence_*`.
- Not Atlassian's own (Rovo MCP, https://support.atlassian.com/atlassian-rovo-mcp-server/docs/supported-tools/): the page gives names only, the schemas need a sign-in, and the public repository (atlassian/atlassian-mcp-server) holds none.
- `connector.json` is read out of the connector's source by a throwaway script that parses it and runs nothing (`servers/jira.py`, `servers/confluence.py`, `servers/main.py`): names, descriptions, annotations, tags, schemas, and what `_sanitize_schema_for_compatibility` does to them. There is no published `tools/list` answer to compare with.
- Behaviour followed: the connector in **Cloud** mode with an API token (Jira REST v2/v3, Confluence v2 adapter).

## Tools: 50 of 98

- Jira (33): get_user_profile, search_assignable_users, get_issue, search, search_fields, get_transitions, get_worklog, get_agile_boards, get_board_issues, get_sprints_from_board, get_sprint_issues, get_link_types, create_issue, update_issue, assign_issue, delete_issue, add_comment, edit_comment, add_worklog, link_to_epic, create_issue_link, create_remote_issue_link, remove_issue_link, transition_issue, create_sprint, update_sprint, add_issues_to_sprint, move_issues_to_backlog, get_project_issue_types, get_create_fields, get_project_versions, get_project_components, get_all_projects.
- Confluence (17): search, get_page, get_page_children, get_space_page_tree, get_comments, get_labels, add_label, create_page, update_page, delete_page, move_page, add_comment, reply_to_comment, get_inline_comments, add_inline_comment, search_user, get_page_history.
- Left out: attachments and images, watchers, changelogs, batch and duplicate tools, version and component creation, field options, service desk, forms, SLA, development information, page views, restrictions, templates, page diff, section and copy.
- Refused by name inside a built tool: attachments, content_file, wiki markup, comment visibility, `public`, `expand` of changelog/renderedFields, `include` of watchers/changelog, JQL's WAS/CHANGED, filters, votes, watchers and groups.

## Rules and where they are from

| Rule | Source |
|---|---|
| JQL: fields, operators, functions, precedence, dates, ORDER BY | support.atlassian.com/jira-software-cloud/docs/ jql-fields, jql-operators, jql-functions, jql-keywords |
| `!=`, `NOT IN` never match an empty field; `~` only for text; `IS` only EMPTY/NULL | jql-operators |
| Text search: phrases, `*`, AND/OR/NOT/+/-, stemming, stop words | search-for-issues-using-the-text-field |
| CQL: fields, operators, functions; read left to right without parentheses; no negative first clause | developer.atlassian.com/cloud/confluence/advanced-searching-using-cql, cql-fields, cql-functions |
| Every answer's form, messages, defaults, who is matched as an assignee, durations of worklogs | the connector's source |
| Markdown to storage format and back | to storage format as md2conf 0.6.1 (MIT) on Python-Markdown 3.11.3 (BSD) does, compared with the two on 3,600 random texts; back by the common part of markdownify |

## Data

One JSON object. Every time is ISO 8601 with its offset; people are named by account id.

```json
{"site": "https://acme.atlassian.net", "time_zone": "America/Chicago", "me": "712020:0a1b2c3d-0001", 
 "users": [{"id": "712020:0a1b2c3d-0001", "name": "Ana Ruiz", "email": "ana@acme.org"}],
 "issue_types": [{"id": "10001", "name": "Story", "level": 0}, {"id": "10000", "name": "Epic", "level": 1}, {"id": "10003", "name": "Subtask", "level": -1}],
 "statuses": [{"id": "1", "name": "To Do", "category": "To Do"}, {"id": "3", "name": "Done", "category": "Done"}],
 "priorities": [{"id": "2", "name": "High"}, {"id": "3", "name": "Medium"}], "default_priority": "Medium",
 "resolutions": [{"id": "10000", "name": "Done"}],
 "link_types": [{"id": "10000", "name": "Blocks", "inward": "is blocked by", "outward": "blocks"}],
 "fields": [{"id": "customfield_10016", "name": "Story Points", "type": "number"}],
 "projects": [{"id": "10000", "key": "APP", "name": "App", "lead": "712020:0a1b2c3d-0001", "issue_types": ["Story", "Epic", "Subtask"], "initial_status": "To Do",
   "transitions": [{"id": "31", "name": "Done", "to": "Done", "from": ["To Do"], "resolution": "Done"}],
   "components": [{"id": "10100", "name": "API"}], "versions": [{"id": "10200", "name": "1.0", "released": false}]}],
 "boards": [{"id": "1", "name": "APP board", "type": "scrum", "project": "APP"}],
 "sprints": [{"id": "5", "board": "1", "name": "Sprint 5", "state": "active", "start": "2026-03-02T09:00:00-06:00", "end": "2026-03-16T09:00:00-05:00"}],
 "issues": [{"id": "10010", "key": "APP-1", "type": "Story", "summary": "Log in", "status": "To Do", "priority": "High",
   "reporter": "712020:0a1b2c3d-0001", "created": "2026-03-01T10:00:00-06:00", "updated": "2026-03-01T10:00:00-06:00", "sprints": ["5"], "custom": {"customfield_10016": 3}}],
 "links": [],
 "spaces": [{"id": "900", "key": "ENG", "name": "Engineering", "homepage": "901"}],
 "pages": [{"id": "901", "space": "ENG", "title": "Home", "author": "712020:0a1b2c3d-0001", "created": "2026-01-05T10:00:00-06:00",
   "versions": [{"number": 1, "title": "Home", "body": "<p>Hello</p>", "author": "712020:0a1b2c3d-0001", "created": "2026-01-05T10:00:00-06:00"}]}]}
```

Statuses, types, priorities, components and versions are named by name, so that a verifier reads them plainly. The order of `issues` is the rank, the order of a parent's pages in `pages` is their order in the tree, the last of a page's `versions` is what it shows. Jira texts are Markdown; Confluence bodies are storage format (XHTML), as Confluence keeps them.

A transition may also have `screen` (the fields it takes) and `required` (those it asks for); a project may have `last_number`, so that the key of a deleted issue is not given again. A custom field is a text, paragraph, number, date, option, options, labels or user. An issue may be only in a status of its project's workflow.

`connector.json` is exact; `apps.problem` checks its patterns and bounds, and `normalize_arguments` takes what pydantic takes (`"10"` for 10, null for a null default).

## What nothing documents, and the choice

1. Without ORDER BY, JQL answers the newest issue first; Confluence search the pages whose title matches first, then the last changed.
2. Words of a text search are all required (Atlassian's page says both that and the opposite). Stemming is a small suffix rule; 1,250 and 1250 are one word; accents and case do not count.
3. AND binds tighter than OR in JQL.
4. A Jira text is given back as the Markdown it was written in (the real one passes through ADF and wiki markup).
5. `update_issue` with a status it cannot reach changes no field (the real one has written the other fields by then).
6. A field name that no field has is refused (the real one drops it and answers success).
7. `search_fields` finds the fields whose id or name holds the keyword (the real one ranks all by likeness).
8. Everyone may see and change everything; every active user is assignable.
9. The search excerpt is the first 300 characters of the text.
10. A worklog's `1d` is 24 hours, as the connector counts, and Jira then shows it as 3d; an estimate's is 8 hours.
11. No project is archived; a deleted page's children go to its parent; time logged comes off the remaining estimate.
12. The texts of HTTP errors: Jira's and Confluence's own words where the source or the docs quote them, else a plain sentence.
13. A subtask is in its parent's sprints, in JQL and in what is shown, as in a company-managed project (inferred from JRACLOUD-81069).
14. A sprint is not active before the day it starts: starting one early needs a new start date.
15. A worklog's "1.5h", "2h 30" and "1 hour" are refused, where the connector logs 5 hours, 2 hours and 1 minute.
16. Control characters but tab and line ends are refused in every text.
17. Footnotes, link references, admonitions, alerts, formulas and emoji names in Markdown stay text.
