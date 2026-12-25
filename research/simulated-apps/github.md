# GitHub app: specification

Written 24 December 2026 from the source of GitHub's own MCP server and GitHub's documentation, whose pages were read again for the review of the same day. Nobody signed in, nothing from the clone was run, and no answer from a real account was seen. Rules marked **choice** are not documented; the app's docstring repeats each one.

**Copy the tools of `github/github-mcp-server` v2.4.2** (commit `8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f`, 22 December 2026, MIT, Copyright (c) 2025 GitHub). It is GitHub's own server, and its tool list is in the repository as JSON (`pkg/github/__toolsnaps__/`), so no account is needed to read it. The order of fields in whole REST objects is that of the library it uses, `google/go-github` v92.0.0 (commit `5149b4d`).

`connector.json` holds name, description, input schema and annotations. The server gives output schemas and structured content only from protocol 2026-07-28 on, and our shared part speaks up to 2025-11-25, so neither is there. Icons (base64 pictures) and the `_meta.ui` of its forms are left out.

## 1. The tools: 31

| Group | Tools |
|---|---|
| The account | `get_me` |
| Repositories | `search_repositories`, `create_repository`, `fork_repository`, `list_repository_collaborators` |
| Files, commits | `get_file_contents`, `search_code`, `create_or_update_file`, `push_files`, `delete_file`, `list_commits`, `get_commit`, `list_branches`, `create_branch` |
| Issues, labels | `issue_read`, `issue_write`, `list_issues`, `search_issues`, `add_issue_comment`, `get_label`, `list_label`, `label_write` |
| Pull requests | `pull_request_read`, `list_pull_requests`, `search_pull_requests`, `create_pull_request`, `update_pull_request`, `merge_pull_request`, `pull_request_review_write`, `add_comment_to_pending_review`, `add_reply_to_pull_request_comment` |

Left out: the tools for releases and tags, notifications, stars, teams, searching commits, people and organizations, sub-issues (an issue can still be made below another), the repository tree, updating a pull request's branch or an issue comment, and listing issue types; Actions, security alerts, Copilot, projects, discussions, gists, rulesets, custom properties, dependencies, blame, issue fields and planning statuses as things of their own, `delete_repository` (it needs a form a person confirms), and the one-purpose variants of tools above. The server has no tool that deletes a branch, makes a release, tag or milestone, or manages collaborators, so an agent cannot.

## 2. Rules

**From the server's source**: every message and error, the order of fields, compact JSON with `& < >` as `\u0026 \u003c \u003e`, titles without HTML tags, texts without invisible characters, pages (`page` from 1, `perPage` 30), `fields`, numbers given as text, `main` falling back to the default branch with a note, up to 3 paths that end alike when a path is not found, `sha` needed to update a file and refused when stale, `push_files` making a missing branch and a first commit in an empty repository.

**From GitHub's documentation (docs.github.com)**
- Roles: read, triage, write, maintain, admin; triage gives labels and closes, but makes no label and edits no one else's title. Anyone reads a public repository; a private one is 404 to those without access. An organization's owners administer its repositories; its members read them.
- Someone without the right to push who opens an issue has their labels, assignees, milestone and type dropped. The server then says the labels were not applied, and the issue stays.
- Real git: a file, folder, commit or tag has the SHA git gives it. A pull request's diff is from the common ancestor (three dots).
- Merging: merge, squash, rebase; refused on conflicts, drafts, missing approvals or checks of a protected branch, or a stale expected SHA. Administrators pass a protected branch's rules unless the case sets `enforce_admins` ("Do not allow bypassing the above settings"). `Closes #5` in a pull request into the default branch, or in a commit that reaches it, closes the issue or pull request; elsewhere it does nothing.
- Assignees: those with a role in the repository, those who commented on the issue, and the account itself.
- A locked conversation takes comments from collaborators and writers only, and reactions from nobody.
- Reviews: pending ones are seen by their author only, one at a time; nobody approves their own pull request; a submitted review ends the request to its author and to their teams.
- Sub-issues: one parent, no circles, at most 100 to a parent and 8 levels.
- Search: qualifiers, quotes, `-`, ranges, `@me`; AND, OR and parentheses for issues and pull requests; code only on the default branch, files under 384 KB; no archived repository; forks only when asked, and in code only with more stars than their parent; `head:` by the beginning of the name; several `involves:` mean any of them; a commit SHA of 7 or more characters finds its pull requests; at most 1,000 results. A qualifier the app does not know is refused by name.

## 3. The data a case supplies

Ids are whole numbers, each used once in the file. Times are UTC, not after the start of the run's date. Commits are one list, parents first, shared by all repositories as in a network of forks; a commit gives only the files it changes (`null` deletes one).

```json
{
  "user": "mona",
  "users": [{"id": 101, "login": "mona", "name": "Mona Diaz", "email": "mona@example.org", "created": "2019-03-02T10:00:00Z"},
            {"id": 102, "login": "kofi", "created": "2020-01-05T08:00:00Z"}],
  "orgs": [{"id": 201, "login": "tidelab", "members": {"mona": "member", "kofi": "admin"},
            "teams": [{"slug": "core", "members": ["mona"]}]}],
  "commits": [{"id": "start", "parents": [], "author": "kofi", "at": "2026-11-02T09:00:00Z", "message": "Start", "files": {"README.md": "# Tides\n"}},
              {"id": "typo", "parents": ["start"], "author": "mona", "at": "2026-12-20T09:00:00Z", "message": "Say what it does", "files": {"README.md": "# Tides\n\nTide tables.\n"}}],
  "repositories": [{"id": 301, "owner": "tidelab", "name": "tides", "private": false, "created": "2026-11-02T08:59:00Z",
                    "default_branch": "main", "branches": {"main": "start", "readme": "typo"}, "collaborators": {"mona": "write"},
                    "labels": [{"id": 401, "name": "bug", "color": "d73a4a"}],
                    "issues": [{"id": 501, "number": 1, "title": "README says nothing", "body": "", "user": "kofi", "at": "2026-12-01T10:00:00Z", "labels": ["bug"]},
                               {"id": 502, "number": 2, "title": "Say what it does", "body": "Closes #1", "user": "mona", "at": "2026-12-20T09:05:00Z",
                                "pull": {"head": "readme", "base": "main"}}]}]
}
```

The other fields (tags, milestones, protected branches, statuses and check runs, comments, reviews, threads, sub-issues, reactions) are in the docstring of `app.py`. What calls leave is in the same form, and loads again.

## 4. Not documented, and my choice

| Point | Choice |
|---|---|
| "Now" | the start of the run's date, UTC |
| Semantic search (`search_issues`) | an issue is found when it has at least one of the words, small words aside; those with more of them come first |
| Other searches | whole words, whatever their case and accents; `1,234` is `1234`; `-word` leaves a word out, as `NOT` does; words of names may be cut short |
| Best match | most stars for repositories, newest for the rest |
| Unknown label on an issue | made, in grey, by those with the write role or higher; refused to triage |
| A file with bytes | the server's message and its embedded resource are one text; bytes as base64 |
| Diffs | a smallest one; a file moved unchanged is renamed, a file moved and changed is removed and added |
| Planning statuses, issue fields | no repository has any, so the server's own words for that |
| A pull request an administrator can merge past the rules | its `mergeable_state` still says `blocked` |
| Assigning a reader from outside the organization | allowed: the page on roles says so, the page on assignees does not name them |
| Reopening a pull request | as the roles say of issues: by triage and up, or by who closed it |
| Node ids, cursors, avatars | made from the ids |

## 5. For the manager

- `checks_arguments = False` stays: the server takes numbers given as text, null and `page: 0`, which its schemas do not.
- The server's instructions and `issue_write` still name `list_issue_types`, copied as they are; the real server says the same when it is started without that tool.
- The shared part has no embedded resource, which the real `get_file_contents` returns.
