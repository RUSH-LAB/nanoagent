# GitLab (apps/gitlab)

**Connector**: GitLab's own MCP server, part of GitLab (`app/services/mcp/`), v19.7.0-ee, commit e550935b1397, MIT Expat part only. Definitions copied by a script from its source; icons and `_meta` left out.

**Tools (26)**: get_user, get_project, list_projects, list_project_members, search, search_labels, list_milestones, get_work_item, list_work_items, save_work_item, save_note, get_merge_request, list_merge_requests, save_merge_request, save_merge_request_review, accept_merge_request, list_branches, add_branch, list_repository_tree, get_repository_file, list_commits, get_commit, add_commit, list_pipelines, get_pipeline, get_job.

**Cut from the copied descriptions, and refused**: epics and other work items of a group, forks, to-dos, wikis, snippets, auto-merge, submit_review, post_duo_review, conflicts facet, artifacts, search in notes and groups, notes of a commit, base64, file modes, last_commit_id, line_byte_offset, running a pipeline, rare sorts. Groups are only the first part of a project's path.

| Rule | Source (docs.gitlab.com, read 2026-12-25) |
|---|---|
| Roles, confidential items, internal notes, locked discussions | user/permissions, user/project/issues/confidential_issues, user/discussions |
| Default branch protected, Maintainers push and merge | user/project/repository/branches/protected |
| Closing words, only on reaching the default branch | user/project/issues/managing_issues |
| Merge status, drafts, default merge message, branch deletion | user/project/merge_requests, api/merge_requests |
| Author cannot approve; a new commit removes approvals | user/project/merge_requests/approvals/settings |
| Scoped labels exclusive; unknown label on a merge request is made | user/project/labels, api/merge_requests |

**Data a case supplies** (smallest example):

```json
{"user": "ana", "users": {"ana": {"id": 1, "name": "Ana Ruiz"}},
 "projects": {"acme/shop": {"id": 1, "name": "Shop", "default_branch": "main", "members": {"ana": "maintainer"},
  "commits": [{"sha": "<40 hex>", "parents": [], "author": "ana", "at": "2026-02-01T10:00:00Z", "message": "Start", "files": {"README.md": "# Shop\n"}}],
  "branches": {"main": "<that sha>"},
  "work_items": [{"id": 11, "iid": 1, "type": "Issue", "title": "Login fails", "state": "opened", "author": "ana", "created_at": "2026-02-02T10:00:00Z", "updated_at": "2026-02-02T10:00:00Z"}]}}}
```

Optional: labels, milestones, tags, protected, approvals_required, pipeline_must_succeed, threads_must_be_resolved, merge_requests, pipelines with jobs and logs, discussions. The form of each is in the docstring of app.py.

**Not documented, our choice**: listed in the docstring of app.py under "Where neither settles anything".
