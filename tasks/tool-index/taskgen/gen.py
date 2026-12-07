"""Writes tool-index's five tool lists (tools.json, as a server's tool listing exports them), written after real MCP
servers' listings: a filesystem server with a few in-house tools, a notes plugin, a wiki and an issue tracker
merged (one snake_case, one PascalCase), two servers that both expose search and fetch, and a smart-home server's
intents and scripts. Run from the repo root; then run mistakes.py from tasks/tool-index/verifiers."""

import json
from pathlib import Path

ROOT = Path.cwd()


def tool(tool_name, description, **params):
    found = {"name": tool_name, "description": description,
             "inputSchema": {"type": "object", "properties": {key: {"type": kind} for key, kind in params.items()},
                             "required": list(params)[:1]}}
    if description is None:
        del found["description"]
    return found


SETS = {
    "001": [  # a filesystem server, with in-house tools written as Python docstrings
        tool("read_text_file", "Read the complete contents of a file from the file system as text. Handles various "
             "text encodings and provides detailed error messages if the file cannot be read. Only works within "
             "allowed directories.", path="string"),
        tool("read_multiple_files", "Read the contents of multiple files simultaneously. This is more efficient than "
             "reading files one by one when you need to analyze or compare multiple files. Each file's content is "
             "returned with its path as a reference.", paths="array"),
        tool("write_file", "Create a new file or completely overwrite an existing file with new content. Use with "
             "caution as it will overwrite existing files without warning.", path="string", content="string"),
        tool("edit_file", "Make line-based edits to a text file. Each edit replaces exact line sequences with new "
             "content. Returns a git-style diff showing the changes made.", path="string", edits="array"),
        tool("list_directory", "Get a detailed listing of all files and directories in a specified path. Results "
             "clearly distinguish between files and directories with [FILE] and [DIR] prefixes.", path="string"),
        tool("search_files", "Recursively search for files and directories matching a glob pattern, e.g. *.py or "
             "**/test_*.py, starting from the given path. Returns full paths to all matching items.", path="string",
             pattern="string"),
        tool("get_file_info", "Retrieve detailed metadata about a file or directory. Returns size, creation time, "
             "last modified time, permissions, and type.", path="string"),
        tool("grep_files", "Search file contents for a regular expression across the allowed\n        directories "
             "and return each matching line with its path and line number.\n\n        Binary files are skipped.\n"
             "        ", pattern="string"),
        tool("tail_log", "Return the last lines of a log file under the allowed directories, following rotated "
             "files such as app.log.1 when the current file is shorter than requested. Defaults to 100 lines.",
             path="string", lines="integer"),
        tool("archive_directory", "Compress a directory to a zip file next to it, keeping the folder structure "
             "and file timestamps, and skipping any files listed in the .gitignore at its root. The original "
             "directory is not changed.", path="string"),
        tool("get_server_version", None),
    ],
    "002": [  # a notes plugin
        tool("create_note", "Creates a note in the given notebook. The title is taken from the first line when none "
             "is given.", notebook="string", body="string"),
        tool("get_note", "Returns a note's title, body, tags and last edited time.", note_id="string"),
        tool("append_to_note", "Adds text to the end of an existing note, on a new line.", note_id="string",
             text="string"),
        tool("search_notes", "Can't remember which notebook a note is in? Searches every notebook by title and body "
             "text. Returns up to 20 matches, newest first.", query="string"),
        tool("list_notebooks", "Lists your notebooks with the number of notes in each.", ),
        tool("daily_note", "Opens today's daily note, creating it from the daily note template if it doesn't exist "
             "yet."),
        tool("tag_note", "", note_id="string", tags="array"),
        tool("export_notebook", "Exports a whole notebook as a zip of Markdown files with front matter for tags and "
             "dates, and puts each note's attachments in a folder beside it. Large notebooks can take a minute.",
             notebook="string"),
        tool("delete_note", "Moves a note to the trash. Notes stay in the trash for 30 days before they are deleted "
             "for good.", note_id="string"),
    ],
    "003": [  # the wiki server's tools, then the issue tracker's
        tool("search", "Search wiki pages by keyword. Results include the page title, space and a short excerpt.",
             query="string"),
        tool("get_page", "Get a wiki page's content as Markdown, by page id or by space and title.", page_id="string"),
        tool("create_page", "Create a page in a space, optionally under a parent page. The body is Markdown and is "
             "converted to the wiki's storage format.", space="string", title="string", body="string"),
        tool("list_spaces", "List the spaces the API token can read."),
        tool("Search", "Search issues with a query in the tracker's query language, e.g. project = OPS AND status = "
             "Open. Returns issue keys and summaries.", query="string"),
        tool("GetIssue", "Get an issue by key, with its status, assignee, description and the last 20 comments.",
             key="string"),
        tool("CreateIssue", "Create an issue in a project. Summary and issue type are required.", project="string",
             summary="string"),
        tool("AddComment", "Add a comment to an issue. Mentions like @name notify that user.", key="string",
             body="string"),
        tool("TransitionIssue", "Move an issue to another status, such as from In Progress to Done, if the "
             "project's workflow allows that transition from the issue's current status.", key="string",
             status="string"),
    ],
    "004": [  # the docs server's listing, then the web server's
        tool("search", "Search the product documentation. Returns matching pages with their ids and titles.",
             query="string"),
        tool("fetch", "Fetch a documentation page by id and return its full text.", id="string"),
        tool("list_versions", "List the documentation versions that can be searched."),
        tool("search", "Search the web and return the top results with titles, URLs and snippets.", query="string"),
        tool("fetch", "Fetch a URL and return the page as Markdown. Scripts and styles are removed.", url="string"),
        tool("summarize_url", "Fetch a URL and summarize the page in a few sentences.", url="string"),
    ],
    "005": [  # a smart-home server: the hub's built-in intents and the household's own scripts
        tool("HassTurnOn", "Turns on/opens/presses a device or entity. For locks, this performs a 'lock' action. Use "
             "for requests such as 'turn on', 'activate', 'enable', or 'lock'.", name="string", area="string"),
        tool("HassTurnOff", "Turns off/closes a device or entity. For locks, this performs an 'unlock' action. Use "
             "for requests such as 'turn off', 'deactivate', 'disable', or 'unlock'.", name="string", area="string"),
        tool("HassLightSet", "Sets the brightness percentage or color of a light", name="string",
             brightness="integer"),
        tool("HassClimateSetTemperature", "Sets the target temperature of a climate device or entity",
             temperature="number"),
        tool("HassMediaPause", "Pauses a media player", name="string"),
        tool("GetLiveContext", "Provides real-time information about the CURRENT state, value, or mode of devices, "
             "sensors, entities, or areas. Use this tool for questions like 'is the front door locked?' or 'what is "
             "the temperature in the kitchen?'."),
        tool("good_night", "Turns off every light except the hallway night light, locks the front and back doors and "
             "sets the thermostat to 18 degrees."),
        tool("leaving_home", "Run when everyone has left: lights off, doors locked, robot vacuum started."),
        tool("movie_time", ""),
    ],
}
for case, tools in SETS.items():
    folder = ROOT / "tasks/tool-index/use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "tools.json").write_text(json.dumps(tools, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
