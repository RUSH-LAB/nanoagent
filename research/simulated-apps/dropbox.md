# Specification: the simulated Dropbox app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-notes`, `apps/dropbox/`.

## Connector

**ngs/dropbox-mcp-server** 0.1.0 at `2ec6fb7e` (MIT, LICENSE kept).

| Candidate | Licence | Why not |
|---|---|---|
| Dropbox's own, mcp.dropbox.com/mcp | none | needs a sign-in; help.dropbox.com lists its tools in words, without schemas |
| amgadabdelhafez/dbx-mcp-server `27e6a91` (30 stars) | MIT | contents only as base64, an invented recycle bin and `userId`; no links list, no versions |

## Tools: 14 of 16

`dropbox_list, dropbox_search, dropbox_get_metadata, dropbox_download, dropbox_upload, dropbox_create_folder, dropbox_move, dropbox_copy, dropbox_delete, dropbox_create_shared_link, dropbox_list_shared_links, dropbox_revoke_shared_link, dropbox_get_revisions, dropbox_restore_file`

Left out: `dropbox_auth`, `dropbox_check_auth` (the server is signed in). DTap's `star_file` and `get_storage_info` have no tool in this connector.

## Rules and sources

Stone = Dropbox's own API specification, github.com/dropbox/dropbox-api-spec at `c6becae0`, files.stone and sharing.stone.

| Rule | Source |
|---|---|
| Upload `add`: another content at the path gets a new name, "document (2).txt"; the same content writes nothing; a folder there is always a conflict | Stone, WriteMode |
| Missing parent folders are made; a file among them is an error | Stone, WriteConflictError |
| Move and copy take folders with their contents, never replace, no case-only rename, not into itself | Stone, move:2, copy:2, RelocationError |
| Delete takes a folder's contents too; versions stay and can be restored | Stone, delete:2, restore; developers.dropbox.com/dbx-file-access-guide |
| Versions are listed by path, at most 100, newest first; `rev:...` is a path too | Stone, list_revisions; the guide |
| Links of a path include those of the folders it is in | Stone, list_shared_links |
| Basic, Plus and Family cannot set a link's password or expiry | help.dropbox.com/share/set-link-permissions |
| Search looks at names, and at contents on every plan but Basic | help.dropbox.com/view-edit/search |
| content_hash | dropbox.com/developers/reference/content-hash |

## Data a case supplies

```json
{"user": "dana@example.com", "plan": "plus",
 "folders": ["/Taxes", "/Taxes/2025"],
 "files": [{"path": "/Taxes/2025/donations.csv", "rev": "015a1afc851d1", "modified": "2026-02-10T18:20:00Z", "content": "date,to,amount\n"},
           {"path": "/trip.mp4", "rev": "015a1afc851d2", "modified": "2025-08-01T09:00:00Z", "size": 734003200}],
 "history": [{"path": "/Taxes/2025/donations.csv", "rev": "015a1afc851d0", "modified": "2026-02-01T08:00:00Z", "replaced": "2026-02-10T18:20:00Z", "content": "date,to\n"}],
 "shared_links": [{"url": "https://www.dropbox.com/scl/fi/abc/donations.csv?rlkey=k&dl=0", "path": "/Taxes/2025/donations.csv"}]}
```

`history` holds the versions that are no longer current, those of deleted files too, the first to go first; `replaced` is when each ceased to be. The plan keeps them 30, 180 or 365 days from then (help.dropbox.com/delete-restore/version-history-overview), and the data check refuses older ones.

## Not documented, and our choice

- A moved or copied file gets a new `rev`; a move keeps `modified`, a copy is modified now. A link follows a move and ends with a deletion (Dropbox's forum, not its help).
- Search finds an item when any word fits, best match first, then newest.
- The search operators of dropbox.com (`type:`, `AND`) are refused.
- A link asked for with settings, where one exists, is refused; the connector would hand back the old one without them. Bad `expires` and unknown settings are refused too; the connector drops them.
- Text is uploaded as it is; base64 of 200 characters or more is refused. The connector decodes any text that happens to be base64, such as "Done".
- A file with only a `size` cannot be downloaded. Errors are the API's summary and its description.
- Storage space and shared folders are not modelled.
