# Specification: the simulated Obsidian app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-notes`, `apps/obsidian/`.

## Connector

**MarkusPfundstein/mcp-obsidian** 0.2.2 at `5ee0b84f` (MIT, LICENSE kept): 4,589 stars, the most used, and the one MCP-Persona copied. Obsidian has none of its own. It talks to the plugin obsidian-local-rest-api; the app follows the plugin's **3.6.2** (`5d5fdb2`, MIT), the last version that answers the calls this connector makes.

## Tools: 14 of 15

`obsidian_list_files_in_dir, obsidian_list_files_in_vault, obsidian_get_file_contents, obsidian_simple_search, obsidian_patch_content, obsidian_append_content, obsidian_put_content, obsidian_delete_file, obsidian_search_by_tag, obsidian_get_frontmatter, obsidian_batch_get_file_contents, obsidian_get_periodic_note, obsidian_get_recent_periodic_notes, obsidian_get_recent_changes`

Left out: `obsidian_complex_search`, which runs formulas and regular expressions the agent writes. All 10 tools MCP-Persona simulates are here.

## Rules and sources

| Rule | Source |
|---|---|
| Append adds a line break first when the note does not end in one, and makes a missing note | plugin, `_vaultPost` |
| Patch: a section ends at the next heading of its level or higher; text it already has is refused; a missing target is refused | plugin, `_vaultPatchV3`; markdown-patch 0.4.5 |
| A bare heading name works when only one heading has it | connector, `patch_content` |
| Delete is for files and for good | plugin, `_vaultDelete`; obsidian-api, `DataAdapter.remove` |
| Empty folders are not listed | plugin, `_vaultGet` |
| Tags: the list `tags` and `#tag` in the text, not a number alone, any case | help.obsidian.md/tags |
| Properties: YAML, each name once, no nested ones | help.obsidian.md/properties |
| Periodic notes' names: 2026-03-01, 2026-W09, 2026-03, 2026-Q1, 2026 | obsidian-daily-notes-interface, `constants.ts` |

## Data a case supplies

```json
{"vault": "Personal",
 "periodic": {"daily": "Journal"},
 "files": [{"path": "Recipes/Lentil soup.md", "modified": "2026-02-10T18:20:00Z", "content": "---\ntags:\n  - dinner\nserves: 4\n---\n## Ingredients\n- lentils\n"},
           {"path": "Recipes/soup.jpg", "modified": "2026-02-10T18:21:00Z", "size": 81233}]}
```

`periodic` names the folder of each kind of periodic note that is on.

## Not documented, and our choice

- Search gives the notes with any of the query's words but the smallest, those with the most first (a word in the name counts twice), then the newest. Obsidian's help asks for all words; its ranking is not public.
- `obsidian_get_recent_periodic_notes` cannot work in reality: no version of the plugin has the route. Here it works as described.
- Patch of a section keeps new text on lines of its own; the library can glue it to the next heading. Text added to a block joins it, as in the library.
- Properties are read by a small YAML reader: texts, numbers, true and false, lists. A note with others is refused when written, and in the data.
- A file needs an extension, in the data too, and no two names or folders differ only in case.
- Changing a property always writes a text, as the connector does: a list of tags becomes one text, which is no tag.
- Two headings with the same path, or two blocks with the same id, are refused as a target; the library takes the last.
- Weeks begin on Sunday, as with Obsidian in American English. Times are in UTC.
- Only lines that begin with # are headings, not underlined ones.
