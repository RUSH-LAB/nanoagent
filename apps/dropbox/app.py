"""Dropbox, through the connector dropbox-mcp-server.

The tools (connector.json, 14 of its 16) and what they return are those of https://github.com/ngs/dropbox-mcp-server at
2ec6fb7e, version 0.1.0 (main.go, internal/handlers/handlers.go, internal/dropbox/client.go; MIT, see LICENSE). Left out are
dropbox_auth and dropbox_check_auth: the server is signed in. Dropbox's own server, mcp.dropbox.com/mcp, shows its tools only
after a sign-in.

What Dropbox does follows its own pages, read on 2026-12-25: its API's specification (github.com/dropbox/dropbox-api-spec at
c6becae0, MIT: files.stone, sharing.stone), whose words for each error are used here, and these:

  * WriteMode: an upload with ``add`` that finds other contents at its path gets another name, "document (2).txt", and with
    either mode the same contents write nothing and a folder in the way is a conflict; the connector always asks for the new name;
  * WriteConflictError: the parent folders a path needs are made, unless a file is in their place;
  * move:2, copy:2, RelocationError: a folder goes with all in it; nothing is replaced, no name changes its case only, and no
    folder goes into itself. delete:2: a folder goes with all in it;
  * list_revisions, restore: the versions of a file by its path, deleted ones too, at most 100; any of them can be written
    back. developers.dropbox.com/dbx-file-access-guide: ``rev:`` and a version's rev is a path to read it by;
  * help.dropbox.com/delete-restore/version-history-overview: a version that was replaced or deleted is kept for the days in KEPT;
  * list_shared_links: the links of a path are its own and those of the folders it is in; without a path, all;
  * help.dropbox.com/share/set-link-permissions: a password or an end for a link needs one of the plans in LINK_PLANS, and a
    link past its end does not work. SharedLinkSettingsError: an end in the past is refused;
  * help.dropbox.com/view-edit/search: a search looks at names, and, with any plan but Basic, at contents. SearchV2Arg: a query has at most 1,000 characters;
  * dropbox.com/developers/reference/content-hash.

Where Dropbox documents nothing, or the connector would mislead, the choice made here is this:

  * a file that is moved or copied has a new rev. A move keeps ``modified``; a copy is modified now. A link follows what it is
    to, and ends when that is deleted, as Dropbox's staff say in its forum, not its help. The versions of a moved file stay at
    the path they had;
  * folders are listed first, then files, by name. A search finds what has any of its words, the best match first, then names
    before contents, then the newest. The operators of dropbox.com's search (type:, AND) are refused;
  * the connector gives an existing link back also when other settings are asked for, and drops settings it cannot read: both
    are refused here, and so is an existing link that has expired;
  * the connector decodes as base64 any text that could be it, such as Done. Here a text is kept as it was sent, and base64 of
    200 characters or more is refused;
  * a file the data gives no contents but only a size cannot be downloaded. A path has at most 1,000 characters;
  * an error is marked as one, where the connector sends it in a form MCP does not know;
  * a folder's id is made from its path. No shared folders and no limit of space.

The data file: ``user``, the account's email; ``plan``, one of those in KEPT; ``folders``, the path of every folder; ``files``, each
with ``path``, ``rev`` (9 or more hexadecimal digits), ``modified`` (UTC, 2026-02-02T10:14:09Z, not after now) and either
``content``, its text, or ``size`` in bytes and maybe ``content_hash``; maybe ``history``, the versions that are no longer
current, those of files deleted or moved away too, in the same form and with ``replaced``, when each ceased to be, the first to go first; and maybe ``shared_links``, each with
``url``, ``path`` and maybe ``expires`` and ``password``. A path is written as /Taxes/2025, its folders as they are in ``folders``.
"""

import base64
import hashlib
import json
import re
import unicodedata
from datetime import UTC, datetime
from urllib.parse import quote

from apps import App, ToolError, hits, problem, terms

LINK_PLANS = ("professional", "essentials", "standard", "business", "business plus", "advanced", "enterprise")
# How many days a version is kept after it was replaced, by plan.
KEPT = dict.fromkeys(("basic", "plus", "family"), 30) | dict.fromkeys(LINK_PLANS[:4], 180) | dict.fromkeys(LINK_PLANS[4:], 365)
MOST_PATH = 1000
BLOCK = 4 * 1024 * 1024  # content-hash
TEXT, TIME = {"type": "string"}, {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


FILE = {"path": TEXT, "rev": TEXT | {"pattern": "^[0-9a-f]{9,}$"}, "modified": TIME}
CONTENTS = {"content": TEXT, "size": {"type": "integer", "minimum": 0}, "content_hash": TEXT | {"pattern": "^[0-9a-f]{64}$"}}
DATA = shape(
    {"user": TEXT, "plan": TEXT | {"enum": list(KEPT)}, "folders": {"type": "array", "items": TEXT}, "files": {"type": "array", "items": shape(FILE, CONTENTS)}},
    {"history": {"type": "array", "items": shape(FILE | {"replaced": TIME}, CONTENTS)}, "shared_links": {"type": "array", "items": shape({"url": TEXT | {"pattern": "^https://"}, "path": TEXT}, {"expires": TIME, "password": TEXT | {"minLength": 1}})}},
)
# The API's error summaries, by their last parts, and what its specification says of each; after a semicolon, our advice.
ERRORS = {
    "shared_link_not_found": "The shared link wasn't found; dropbox_list_shared_links gives the links' urls",
    "malformed_path": "The given path does not satisfy the required path format; write it as /Folder/file.txt",
    "not_found": "There is nothing at the given path; dropbox_list and dropbox_search show the paths there are",
    "not_file": "We were expecting a file, but the given path refers to something that isn't a file",
    "not_folder": "We were expecting a folder, but the given path refers to something that isn't a folder",
    "conflict/file": "There's a file in the way; choose another path",
    "conflict/folder": "There's a folder in the way; choose another path",
    "conflict/file_ancestor": "There's a file at an ancestor path, so we couldn't create the required parent folders",
    "cant_move_folder_into_itself": "You cannot move a folder into itself",
    "duplicated_or_nested_paths": "There are duplicated/nested paths among from_path and to_path",
    "invalid_revision": "The revision is invalid. It may not exist or may point to a deleted file; dropbox_get_revisions lists a file's revisions",
    "settings_error/invalid_settings": "The given settings are invalid",
    "settings_error/not_authorized": "User is not allowed to modify the settings of this link; the account's plan has no passwords and expiration times for links, and a link without them is open to anyone who has it",
    "shared_link_already_exists": "The shared link already exists",
}


def failure(tool: str, summary: str, more: str = "") -> ToolError:
    """The API's error ``summary`` as the connector gives it, after its own words for the tool."""
    known = next(text for end, text in ERRORS.items() if summary.endswith(end))
    return ToolError(f"{tool}{summary}/: {known}{f'. {more}' if more else ''}")


def key(path: str) -> str:
    """What paths are compared by: Dropbox keeps their case and does not tell them apart by it."""
    return unicodedata.normalize("NFC", path).lower()


def legal(path: str) -> bool:
    return path[:1] == "/" and len(path) <= MOST_PATH and "\\" not in path and not {"", ".", ".."} & set(path[1:].split("/"))


def parent(path: str) -> str:
    return path.rpartition("/")[0]


def name(path: str) -> str:
    return path.rpartition("/")[2]


def body(file: dict) -> dict:
    return {field: file[field] for field in ("content", "size", "content_hash") if field in file}


def size(file: dict) -> int:
    return len(file["content"].encode()) if "content" in file else file["size"]


def content_hash(file: dict) -> str | None:
    if "content" not in file:
        return file.get("content_hash")
    data = file["content"].encode()
    return hashlib.sha256(b"".join(hashlib.sha256(data[at:at + BLOCK]).digest() for at in range(0, len(data), BLOCK))).hexdigest()


def folder_id(path: str) -> str:
    return "id:" + base64.urlsafe_b64encode(hashlib.sha256(key(path).encode()).digest())[:22].decode()


def encoded(content: str) -> bool:
    """Whether an upload is so long a run of base64 that it is no text."""
    try:
        return len(content) >= 200 and bool(base64.b64decode(content, validate=True))
    except ValueError:
        return False


def shown(value: dict | list) -> str:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False)


class Dropbox(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today}T00:00:00Z"
        self.folders = {key(path): path for path in self.state["folders"]}
        self.files = {key(file["path"]): file for file in self.state["files"]}
        paths = [*self.state["folders"], *(file["path"] for file in self.state["files"])]
        if len(self.folders | self.files) != len(paths):
            raise ValueError("folders, files: two have the same path")
        for path in paths:
            if not legal(path) or parent(path) and self.folders.get(key(parent(path))) != parent(path):
                raise ValueError(f"{path}: is no path, or folders does not have {parent(path)}, written so")
        versions = [*self.state["files"], *self.state.get("history", [])]
        for file in versions:
            if not legal(file["path"]) or ("content" in file) == ("size" in file) or "content" in file and "content_hash" in file:
                raise ValueError(f"{file['path']}: is no path, or does not have either content or size, with maybe its content_hash")
            if datetime.fromisoformat(file["modified"]) > datetime.fromisoformat(self.now):
                raise ValueError(f"{file['path']}: modified after the start of the run's date")
        self.versions = {file["rev"]: file for file in versions}
        if len(self.versions) != len(versions):
            raise ValueError("files, history: two have the same rev")
        gone = {}
        for file in self.state.get("history", []):
            replaced = datetime.fromisoformat(file["replaced"])
            if not max(gone.get(key(file["path"]), file["modified"]), file["modified"]) <= file["replaced"] <= self.now:
                raise ValueError(f"history: {file['path']} of {file['modified']} was replaced before that or before the version above it, or after the start of the run's date")
            if (datetime.fromisoformat(self.now) - replaced).days > KEPT[self.state["plan"]]:
                raise ValueError(f"history: {file['path']} was replaced on {file['replaced']}, and the plan {self.state['plan']} keeps versions for {KEPT[self.state['plan']]} days")
            gone[key(file["path"])] = file["replaced"]
        links = self.state.get("shared_links", [])
        if len({link["url"] for link in links}) != len(links) or len({link["path"] for link in links}) != len(links):
            raise ValueError("shared_links: two have the same url or path")
        for link in links:
            if link["path"] not in (self.folders.get(key(link["path"])), self.files.get(key(link["path"]), {}).get("path")):
                raise ValueError(f"shared_links: there is no {link['path']}")
            datetime.fromisoformat(link.get("expires", self.now))
            if {"expires", "password"} & set(link) and self.state["plan"] not in LINK_PLANS:
                raise ValueError(f"shared_links: the plan {self.state['plan']} has no links that expire or have a password")

    # Paths.

    def folder(self, path: str, tool: str) -> str:
        """The folder at ``path``, as it is written; the root is the empty text."""
        if path == "/":
            raise failure(tool, "path/malformed_path", "The root folder is the empty string")
        found = self.find(path, tool) if path else ""
        if isinstance(found, dict):
            raise failure(tool, "path/not_folder")
        return found

    def file(self, path: str, tool: str) -> dict:
        found = self.versions.get(path[4:]) if path.startswith("rev:") else self.find(path, tool)
        if found is None:
            raise failure(tool, "path/not_found")
        if isinstance(found, str):
            raise failure(tool, "path/not_file")
        return found

    def find(self, path: str, tool: str, lookup: str = "path") -> dict | str:
        """The file, or the folder's path, at ``path`` or, for a folder, of that id."""
        if not path:
            raise ToolError("path parameter is required")
        if path.startswith("id:"):
            found = next((folder for folder in self.state["folders"] if folder_id(folder) == path), None)
        elif not legal(path := self.trimmed(path)):
            raise failure(tool, f"{lookup}/malformed_path")
        else:
            found = self.files.get(key(path), self.folders.get(key(path)))
        if found is None:
            raise failure(tool, f"{lookup}/not_found")
        return found

    @staticmethod
    def trimmed(path: str) -> str:
        """A folder may be written with a slash at its end."""
        return path[:-1] if len(path) > 1 and path.endswith("/") else path

    def way(self, path: str) -> str | None:
        """What is in the way at ``path``."""
        return "file" if key(path) in self.files else "folder" if key(path) in self.folders else None

    def place(self, path: str, tool: str, target: str) -> str:
        """``path`` for something new, its folders written as they are, and made when they are not there."""
        if not legal(path):
            raise failure(tool, f"{target}/malformed_path")
        above = ""
        for part in path[1:].split("/")[:-1]:
            above += f"/{part}"
            if key(above) in self.files:
                raise failure(tool, f"{target}/conflict/file_ancestor", f"The file is {above}")
            above = self.make_folder(above)
        if not legal(path := f"{above}/{name(path)}"):
            raise failure(tool, f"{target}/malformed_path", f"A path has at most {MOST_PATH} characters")
        return path

    def make_folder(self, path: str) -> str:
        if key(path) not in self.folders:
            self.state["folders"].append(path)
            self.folders[key(path)] = path
        return self.folders[key(path)]

    # Writing.

    def new(self, path: str, contents: dict, modified: str) -> dict:
        """A file, or a file's new version, at ``path``, where no file is."""
        while (rev := f"{0x15A000000000 + self.new_number():x}") in self.versions:
            pass
        file = {"path": path, "rev": rev, "modified": modified, **contents}
        self.state["files"].append(file)
        self.files[key(path)] = self.versions[rev] = file
        return file

    def retire(self, file: dict) -> None:
        """The file is not at its path any more; its versions stay."""
        self.state["files"].remove(file)
        file["replaced"] = self.now
        self.state.setdefault("history", []).append(file)
        del self.files[key(file["path"])]

    def under(self, path: str) -> tuple[list[str], list[dict]]:
        """The folder at ``path`` with those in it, and their files; or the one file there."""
        inside = key(path) + "/"
        folders = [folder for folder in self.state["folders"] if key(folder) == key(path) or key(folder).startswith(inside)]
        return folders, [file for file in self.state["files"] if key(file["path"]) == key(path) or key(file["path"]).startswith(inside)]

    def relocate(self, from_path: str, to_path: str, tool: str, moves: bool) -> str:
        if not from_path or not to_path:
            raise ToolError("from_path and to_path parameters are required")
        found = self.find(from_path, tool, "from_lookup")
        source, target = found if isinstance(found, str) else found["path"], self.trimmed(to_path)
        if key(target).startswith(key(source) + "/") and isinstance(found, str):
            raise failure(tool, "cant_move_folder_into_itself" if moves else "duplicated_or_nested_paths")
        if key(source) == key(target) and moves:
            raise failure(tool, f"to/conflict/{self.way(target)}", "A name's case alone cannot be changed: move it to another name first, then to the one you want")
        if blocked := self.way(target):
            raise failure(tool, f"to/conflict/{blocked}")
        folders, files = self.under(source)
        target = self.place(target, tool, "to")
        if any(not legal(target + path[len(source):]) for path in (*folders, *(file["path"] for file in files))):
            raise failure(tool, "to/malformed_path", f"A path has at most {MOST_PATH} characters")
        for folder in folders:
            self.make_folder(target + folder[len(source):])
        for file in files:
            if moves:
                self.retire(file)
            self.new(target + file["path"][len(source):], body(file), file["modified"] if moves else self.now)
        if moves:
            self.state["folders"][:] = [folder for folder in self.state["folders"] if folder not in folders]
            self.folders = {key(folder): folder for folder in self.state["folders"]}
            for link in self.state.get("shared_links", []):
                if link["path"] == source or link["path"].startswith(source + "/"):
                    link["path"] = target + link["path"][len(source):]
        return shown(self.entry(self.files.get(key(target), target)))

    @staticmethod
    def entry(item: dict | str, *more: str) -> dict:
        """A file or a folder as the connector shows it, with a file's fields ``more``."""
        if isinstance(item, str):
            return {"name": name(item), "path": item, "type": "folder"}
        found = {"name": name(item["path"]), "path": item["path"], "type": "file", "size": size(item), "modified": item["modified"], "rev": item["rev"], "content_hash": content_hash(item)}
        return {field: value for field, value in found.items() if field in ("name", "path", "type", "size", "modified", *more) and value is not None}

    # The tools.

    def dropbox_list(self, path: str) -> str:
        folder = self.folder(path, "failed to list folder: ")
        folders = [item for item in self.state["folders"] if key(parent(item)) == key(folder)]
        files = [item for item in self.state["files"] if key(parent(item["path"])) == key(folder)]
        return shown([self.entry(item, "rev") for item in (*sorted(folders, key=key), *sorted(files, key=lambda file: key(file["path"])))])

    def dropbox_search(self, query: str, path: str = "") -> str:
        if not query:
            raise ToolError("query parameter is required")
        if len(query) > 1000:
            raise ToolError("search failed: invalid_argument/: the query has more than 1,000 characters. Search for a few words")
        if re.search(r"\b(?:before|after|type|title):", query) or query != query.upper() and re.search(r"\b(?:AND|OR|NOT)\b", query):
            raise ToolError("search failed: invalid_argument/: search operators such as type:, before: and AND are not supported. Search for words, or list a folder with dropbox_list")
        if not terms(query):
            raise ToolError("search failed: invalid_argument/: the query has no word to search for")
        folders, files = self.under(folder) if (folder := self.folder(path, "search failed: ")) else (self.state["folders"], self.state["files"])
        found = []
        for item in (*(inside for inside in folders if inside != folder), *files):
            title, contents = (name(item), []) if isinstance(item, str) else (name(item["path"]), [item["content"]] if "content" in item and self.state["plan"] != "basic" else [])
            named = hits(query, title, start=True)
            if best := max(named, hits(query, title, *contents)):
                found.append((best, named, "" if isinstance(item, str) else item["modified"], item))
        return shown([self.entry(item) for *_, item in sorted(found, key=lambda match: match[:3], reverse=True)[:100]])

    def dropbox_get_metadata(self, path: str) -> str:
        item = self.file(path, "") if path.startswith("rev:") else self.find(path, "")
        return shown(self.entry(item, "rev", "content_hash") | ({"id": folder_id(item)} if isinstance(item, str) else {}))

    def dropbox_download(self, path: str) -> str:
        file = self.file(path, "download failed: ")
        if "content" not in file:
            raise ToolError(f"download failed: the contents of {file['path']} are not available here. dropbox_get_metadata tells its size and dates")
        return shown({"content": file["content"], "type": "text"})

    def dropbox_upload(self, path: str, content: str, mode: str) -> str:
        if not path or not content:
            raise ToolError(f"{'content' if path else 'path'} parameter is required")
        if encoded(content):
            raise ToolError("upload failed: the content is base64. Send the text itself; only text files can be uploaded here")
        return self.write(path, {"content": content}, "upload failed: ", "path", mode == "overwrite", True)

    def write(self, path: str, contents: dict, tool: str, target: str, replaces: bool, renames: bool) -> str:
        """A file's contents written to ``path``. The same contents there write nothing; for others, ``replaces``, or ``renames`` it."""
        path = self.place(path, tool, target)
        there = self.files.get(key(path))
        if there and body(there) == contents and set(contents) & {"content", "content_hash"}:
            return self.written(there)
        if self.way(path) and not (there and replaces):
            if not renames:
                raise failure(tool, f"{target}/conflict/{self.way(path)}")
            stem, dot, ending = path.rpartition(".") if "." in name(path)[1:] else (path, "", "")
            number = 2
            while self.way(path := f"{stem} ({number}){dot}{ending}"):
                number += 1
            if not legal(path):
                raise failure(tool, f"{target}/malformed_path", f"A path has at most {MOST_PATH} characters")
        elif there:
            path = there["path"]
            self.retire(there)
        return self.written(self.new(path, contents, self.now))

    def written(self, file: dict) -> str:
        item = self.entry(file, "rev")
        del item["type"]
        return shown(item)

    def dropbox_create_folder(self, path: str) -> str:
        if not path:
            raise ToolError("path parameter is required")
        tool, path = "failed to create folder: ", self.trimmed(path)
        if legal(path) and (blocked := self.way(path)):
            raise failure(tool, f"path/conflict/{blocked}")
        path = self.make_folder(self.place(path, tool, "path"))
        return shown({"name": name(path), "path": path, "id": folder_id(path)})

    def dropbox_move(self, from_path: str, to_path: str) -> str:
        return self.relocate(from_path, to_path, "move failed: ", True)

    def dropbox_copy(self, from_path: str, to_path: str) -> str:
        return self.relocate(from_path, to_path, "copy failed: ", False)

    def dropbox_delete(self, path: str) -> str:
        found = self.find(path, "delete failed: ", "path_lookup")
        folders, files = self.under(found if isinstance(found, str) else found["path"])
        for file in files:
            self.retire(file)
        self.state["folders"][:] = [folder for folder in self.state["folders"] if folder not in folders]
        if "shared_links" in self.state:
            gone = {*folders, *(file["path"] for file in files)}
            self.state["shared_links"][:] = [link for link in self.state["shared_links"] if link["path"] not in gone]
        return shown({"status": "success", "message": f"Successfully deleted {path}"})

    def dropbox_create_shared_link(self, path: str, settings: dict | None = None) -> str:
        tool = "failed to create shared link: "
        found = self.find(path, tool)
        shared, link = found if isinstance(found, str) else found["path"], {}
        if unknown := set(settings or {}) - {"expires", "password"}:
            raise failure(tool, "settings_error/invalid_settings", f"There are only expires and password, not {', '.join(sorted(unknown))}")
        settings = {field: value for field, value in (settings or {}).items() if value != ""}
        if settings and self.state["plan"] not in LINK_PLANS:
            raise failure(tool, "settings_error/not_authorized")
        if "expires" in settings:
            link["expires"] = self.end(settings["expires"], tool)
        if "password" in settings:
            link["password"] = settings["password"]
        if there := next((known for known in self.state.get("shared_links", []) if known["path"] == shared), None):
            if link or there.get("expires", self.now) < self.now:
                raise failure(tool, "shared_link_already_exists", f"It is {there['url']}{', which has expired' if not link else ''}. To replace it, revoke it with dropbox_revoke_shared_link, after which it stops working for everyone who has it, then create the new one")
            return shown({"url": there["url"], "path": path})
        while (url := self.url(shared)) in {known["url"] for known in self.state.get("shared_links", [])}:
            pass
        self.state.setdefault("shared_links", []).append({"url": url, "path": shared, **link})
        return shown({"url": url, "path": path})

    def url(self, path: str) -> str:
        made = base64.b32encode(hashlib.sha256(f"link {self.new_number()}".encode()).digest()).decode().lower()
        return f"https://www.dropbox.com/scl/{'fi' if key(path) in self.files else 'fo'}/{made[:21]}/{quote(name(path))}?rlkey={made[21:46]}&dl=0"

    def end(self, expires: str, tool: str) -> str:
        """When a link is to end, in UTC."""
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})", expires):
                raise ValueError
            at = datetime.fromisoformat(expires).astimezone(UTC).replace(microsecond=0, tzinfo=None).isoformat() + "Z"
        except (ValueError, OverflowError) as error:
            raise failure(tool, "settings_error/invalid_settings", "expires must be a date and time with its zone, such as 2027-01-31T23:59:00Z") from error
        if at <= self.now:
            raise failure(tool, "settings_error/invalid_settings", f"expires is set to the past: it is {self.now} now")
        return at

    def dropbox_list_shared_links(self, path: str = "") -> str:
        links = self.state.get("shared_links", [])
        if path:
            found = self.find(path, "failed to list shared links: ")
            inside = (found if isinstance(found, str) else found["path"]) + "/"
            links = sorted((link for link in links if inside.startswith(link["path"] + "/")), key=lambda link: -len(link["path"]))
        return shown([{"url": link["url"], "name": name(link["path"]), "path": link["path"].lower(), **({"expires": link["expires"]} if "expires" in link else {})} for link in links])

    def dropbox_revoke_shared_link(self, url: str) -> str:
        if not url:
            raise ToolError("url parameter is required")
        links = self.state.get("shared_links", [])
        if (found := next((link for link in links if link["url"] == url), None)) is None:
            raise failure("failed to revoke shared link: ", "shared_link_not_found")
        links.remove(found)
        return shown({"status": "success", "message": "Shared link revoked successfully"})

    def dropbox_get_revisions(self, path: str) -> str:
        tool = "failed to get revisions: "
        if not path:
            raise ToolError("path parameter is required")
        if not legal(path := self.trimmed(path)):
            raise failure(tool, "path/malformed_path")
        old = [file for file in reversed(self.state.get("history", [])) if key(file["path"]) == key(path)]
        versions = [self.files[key(path)], *old] if key(path) in self.files else old
        if not versions or self.way(path) == "folder":
            raise failure(tool, "path/not_file" if self.way(path) else "path/not_found")
        return shown([{"rev": file["rev"], "size": size(file), "modified": file["modified"]} for file in versions[:100]])

    def dropbox_restore_file(self, path: str, rev: str) -> str:
        if not path or not rev:
            raise ToolError("path and rev parameters are required")
        if rev not in self.versions:
            raise failure("", "invalid_revision")
        return self.write(path, body(self.versions[rev]), "", "path_write", True, False)
