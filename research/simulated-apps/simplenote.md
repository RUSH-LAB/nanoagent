# Specification: the simulated SimpleNote app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-notes`, `apps/simplenote/`.

## Connector

**Automattic/simplenote-mcp** 2.1.0 at `d3028c9` (MIT, LICENSE kept): Simplenote's maker's own. Its tools can be read from its source without an account.

## Tools: all 11, with writing turned on

`list_tags, list_notes, search_notes, get_note, create_note, update_note, trash_note, restore_note, get_note_version, get_note_history, revert_note`

## Rules and sources

| Rule | Source |
|---|---|
| The title is the first line; pinned notes first, then the last changed | connector, `normalize.ts`, `read.ts` |
| Every change makes a version; one that changes nothing makes none | connector, `simperium-api.ts` |
| An update never empties a note, cuts one over 500 characters by more than half, or changes one in the trash | connector, `updateNote` |
| Deleted notes go to the trash, can be restored and keep their versions | simplenote.com/help |
| A tag is the same in any case and has no space or comma | simplenote-electron at `c82488b5`, `tag-hash.ts`, `tag-input`, `tag-field` |

## Data a case supplies

```json
{"account": "ana@example.com", "tags": ["home", "work"],
 "notes": [{"id": "a1", "content": "Groceries\n- milk\n- eggs", "tags": ["home"], "pinned": true,
            "created": "2025-05-01T08:00:00Z", "modified": "2026-02-20T10:00:00Z", "version": 2,
            "history": [{"version": 1, "content": "Groceries\n- milk", "modified": "2026-01-02T00:00:00Z"}]}]}
```

## Not documented, and our choice

- Search gives the notes with any of the query's words but the smallest, those with the most first (a word in the title counts twice), then the last changed; the connector looks for the whole query as one text.
- A tag that is an email address shares the note with that person in the maker's app; here it is an ordinary tag, and a case can read it as sharing.
- A tag is found in any case; the connector compares its letters. A tag with a space or comma is refused.
- The connector pauses after 5 changes in 30 seconds. No time passes in the app, so it never does.
- A result is the connector's structured object; its text is that object too, not only what is inside it.
