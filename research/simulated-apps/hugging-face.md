# Hugging Face (apps/hugging-face)

**Connector**: huggingface/hf-mcp-server 0.5.9, commit bd80e180 (MIT, LICENSE kept), the maker's own. hf_whoami, hub_repo_details and hf_fs are copied from what https://huggingface.co/mcp lists to anyone, without an account; create_repo and hf_fs_write, listed only when signed in, are taken from the source by a script.

**Tools (5)**: hf_whoami, create_repo, hub_repo_details, hf_fs (ls, cat, stat, find, search), hf_fs_write (put, rm).

**Left out**: hf_jobs, hf_sandbox, hf_sandbox_exec, hf_sandbox_fs, dynamic_space: they run code. **Cut from the copied descriptions, and refused**: papers, buckets, collections, documentation, pictures (attach), branches but main and pull requests', older commits, hardware, protected Spaces, sorts by size, name and 30-day likes.

| Rule | Source |
|---|---|
| Commands, options, addresses, limits, what each answer has | the connector's source, packages/mcp/src |
| Private repositories are not found by others | docs/hub/repositories-settings |
| read sees an organization's repositories; write and admin change and create | docs/hub/organizations-security |
| A pull request is refs/pr/N in the repository itself | docs/hub/repositories-pull-requests-discussions |
| Tags come from the card in README.md, arxiv:ID from a link in it | docs/hub/model-cards, datasets-cards |
| A gated repository's files need access | docs/hub/models-gated |
| The splits of a dataset come from the names of its .jsonl files | docs/hub/datasets-file-names-and-splits |
| The sdk of a Space comes from its card | docs/hub/spaces-config-reference |

Pages of huggingface.co read on 2026-12-25.

**Data a case supplies** (smallest example):

```json
{"user": "ana", "orgs": {"riverlab": "write"},
 "models": {}, "spaces": {},
 "datasets": {"ana/quakes": {"created": "2025-01-05T08:00:00Z", "modified": "2026-02-02T10:14:09Z", "downloads": 120,
   "files": {"README.md": "---\nlicense: mit\n---\n# Quakes\n", "train.jsonl": "{\"place\": \"Lima\", \"mag\": 5.1}\n"}}}}
```

License, language, task, library, datasets and base_model are never given beside the card: they are read from README.md. A file that is no text is {"size": 4200}. The other optional fields are in the docstring of app.py.

**Not documented, our choice**: listed in the docstring of app.py under "Where they document nothing".

`viewer`, {config: {split: a .jsonl file}}, is only for splits the files' names do not say.
