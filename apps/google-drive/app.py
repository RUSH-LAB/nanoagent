"""Google Drive, through the connector google_workspace_mcp.

The tools, their schemas (connector.json, its tools/list), the text they return and their errors are those of
https://github.com/taylorwilsdon/google_workspace_mcp at v2.11.0 (gdrive/drive_tools.py, gdrive/drive_helpers.py,
core/utils.py; MIT, see LICENSE), run for one configured account (USER_GOOGLE_EMAIL). Left out are the tools that need a
browser, a disk or a conversion: start_google_auth, get_drive_file_download_url and import_to_google_doc, _sheets and
_slides; a file given as a URL, a path or base64 is refused.

What Drive itself does follows Google's documentation, under https://developers.google.com/workspace/drive/api/guides/:

  * ref-roles: what each role may do; only the owner trashes a My Drive file, a fileOrganizer or organizer a shared drive's;
  * manage-sharing: an item has its parents' permissions besides its own, one a person, whose role is the highest; an
    inherited one is changed or removed only where it was given; who may share; expiration dates;
  * limited-expansive-access: a folder with inheritedPermissionsDisabled is opened only by those with a permission of its
    own and the drive's organizers; whoever has its parent sees that it is there, with the role reader in the view
    ``metadata``, which the connector prints as any reader, since it does not ask Drive for the view;
  * manage-shareddrives and the reference of drives: a shared drive's restrictions (RESTRICTIONS);
  * shared-drives-diffs, folder: a shared drive owns its items; an item has one parent;
  * ref-search-terms, search-files: the query language. ``and`` and ``or`` are taken left to right;
  * handle-errors: the errors. Its reasons are used where it lists one.

Undocumented, so our choice: ``fullText`` finds a file with any of the words, whatever their case, accents and plural; the files with most of the words come first, then those with most of them in the name,
then the latest changed. The words Google and form fit every form, document and doc every Doc, and so on (FILE_TYPES).
A query has at most MOST_JOINED of ``and``, ``or``, ``not`` and opening parentheses.

The data file: ``user``, the account's email; ``root``, the id of its My Drive; ``people`` {email: name}; ``groups``
{email: [member emails, groups too]}; ``drives``, the shared drives (id, name, createdTime, permissions, maybe hidden and
restrictions, {name: true or false}); and ``files``, folders too, each with the fields of the API's file resource in FILE. ``permissions`` holds
only those given on the item itself, never the inherited ones: {type, role} with emailAddress or domain, maybe
expirationTime and allowFileDiscovery. A file shared from someone else's My Drive has no ``parents``. ``content`` is the
text a reader gets: a Doc's text, a Sheet's first sheet as CSV (what Drive exports), a PDF's text; a file with none is
binary, its ``size`` in bytes. A Doc's or a Sheet's may instead be an object, and a form's is one, in the form the app
google-docs, google-sheets or google-forms tells, which must then share this data; Drive asks that app for its text and
for the content of a copy. ``approved``, which only the first two read, are the tools of theirs the person allowed for good.
"""

import base64
import copy
import functools
import hashlib
import re
from datetime import UTC, datetime, timedelta

from apps import App, ToolError, hits, problem, terms

GOOGLE = "application/vnd.google-apps."
FORM = GOOGLE + "form"
FOLDER, SHORTCUT = GOOGLE + "folder", GOOGLE + "shortcut"
# The Google types whose content exports as text, and the editor their links open.
EDITORS = {GOOGLE + "document": "document", GOOGLE + "spreadsheet": "spreadsheets", GOOGLE + "presentation": "presentation"}
# The apps that read and write the content of a Google type.
EDITOR_APPS = {GOOGLE + "document": "google-docs", GOOGLE + "spreadsheet": "google-sheets", FORM: "google-forms"}
RANK = {role: rank for rank, role in enumerate(("reader", "commenter", "writer", "fileOrganizer", "organizer", "owner"))}
# The restrictions of a shared drive that hold here: people of the account's domain only; the drive's members only; no
# copy or download for readers and commenters; folders shared by organizers only. adminManagedRestrictions is about changing
# them, which no tool does. downloadRestriction is not modelled, so it is refused.
RESTRICTIONS = {"domainUsersOnly", "driveMembersOnly", "copyRequiresWriterPermission", "sharingFoldersRequiresOrganizerPermission", "adminManagedRestrictions"}
FILE = {
    "id", "name", "mimeType", "parents", "createdTime", "modifiedTime", "permissions", "content", "size", "description", "starred", "trashed", "version",
    "lastModifyingUser", "sharingUser", "sharedWithMeTime", "viewedByMeTime", "writersCanShare", "copyRequiresWriterPermission", "inheritedPermissionsDisabled",
    "properties", "shortcutDetails",
}
# drive_helpers.FILE_TYPE_MIME_MAP
FILE_TYPES = {
    name: mime for mime, names in {
        FOLDER: "folder folders", GOOGLE + "document": "document doc documents docs", GOOGLE + "spreadsheet": "spreadsheet sheet spreadsheets sheets",
        GOOGLE + "presentation": "presentation presentations slide slides", FORM: "form forms", GOOGLE + "drawing": "drawing drawings",
        "application/pdf": "pdf pdfs", SHORTCUT: "shortcut shortcuts", GOOGLE + "script": "script scripts", GOOGLE + "site": "site sites",
        GOOGLE + "jam": "jam jamboard jamboards",
    }.items() for name in names.split()
}
MOST_JOINED = 200
ORDER_KEYS = {
    "createdTime", "folder", "modifiedByMeTime", "modifiedTime", "name", "name_natural", "quotaBytesUsed", "recency", "sharedWithMeTime", "starred", "viewedByMeTime",
}
# The characters of a file's text one read returns (core/file_limits.py).
PAGE_CHARS = 40_000
# drive_helpers.DRIVE_QUERY_PATTERNS: what makes a search a query rather than words to look for.
LITERAL = r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\""
QUERY = [re.compile(pattern, re.I) for pattern in (
    r"\b\w+\s*(=|!=|[<>]=?)\s*['\"].*?['\"]", r"\b\w+\s*(=|!=|>|<)\s*\d+", r"\bcontains\b", r"\bin\s+parents\b", r"\bhas\s*\{", r"\btrashed\s*!?=\s*(true|false)\b",
    r"\bstarred\s*=\s*(true|false)\b", rf"(?:^|\(|\b(?:and|or|not)\s)\s*(?:{LITERAL})\s+in\s+(?:owners|writers|readers)\s*(?:$|\)|\b(?:and|or)\b)",
    r"\bname\s*(=|contains)\b", r"\bmimeType\s*(=|!=)\b",
)]
# drive_helpers.DRIVE_V2_TO_V3_QUERY_FIELD_MAP
V2_FIELDS = {"title": "name", "createddate": "createdTime", "modifieddate": "modifiedTime", "lastviewedbymedate": "viewedByMeTime"}

# What Google's own connectors answer when a client cannot ask the person (mcp-elicitation, "Error handling and parameter binding").
UNAPPROVED = "Action could not be completed. This action requires user confirmation, which this client does not support. Use a client that supports form elicitation to perform this action."


class HttpError(Exception):
    """An error of the Drive API, as googleapiclient words it."""

    def __init__(self, status: int, reason: str, message: str, path: str = "files", location: str | None = None) -> None:
        detail = {"message": message, "domain": "global", "reason": reason, **({"location": location, "locationType": "parameter"} if location else {})}
        super().__init__(f'<HttpError {status} when requesting https://www.googleapis.com/drive/v3/{path}?supportsAllDrives=true&alt=json returned "{message}". Details: "{[detail]}">')
        self.status = status
        # Whether an earlier request of the same tool went through, and stays.
        self.keeps = False


class Refused(Exception):
    """An argument the connector itself refuses."""


def tool(function):
    """A tool, failing as the connector's own wrapper has it fail (core/utils.handle_http_errors)."""
    name = function.__name__

    @functools.wraps(function)
    def answered(self, user_google_email, **arguments):
        if user_google_email != self.state["user"]:
            raise ToolError(f"Error calling tool '{name}': **ACTION REQUIRED: Google Authentication Needed for Google Drive for '{user_google_email}'**")
        try:
            return function(self, user_google_email, **arguments)
        except HttpError as error:
            hint = f". You might need to re-authenticate for user '{user_google_email}'. LLM: Try 'start_google_auth' with the user's email and the appropriate service_name."
            raise ToolError(f"API error in {name}: {error}{hint if error.status in (401, 403) else ''}", keeps=error.keeps) from error
        except Refused as error:
            raise ToolError(f"Error calling tool '{name}': An unexpected error occurred in {name}: {error}") from error

    return answered


def instant(text: str) -> datetime:
    """An RFC 3339 date-time, UTC when it names no offset."""
    at = datetime.fromisoformat(text)
    return at if at.tzinfo else at.replace(tzinfo=UTC)


def grantee(permission: dict) -> str:
    """The id of a permission: the same for one person, group or domain on every item."""
    if permission["type"] == "anyone":
        return "anyoneWithLink"
    named = permission["domain"] if permission["type"] == "domain" else permission["emailAddress"]
    digits = str(int(hashlib.sha256(named.lower().encode()).hexdigest(), 16))[:20]
    return digits + "k" if permission["type"] == "domain" else digits


def shown(permission: dict) -> str:
    """drive_helpers.format_permission_info"""
    kind = permission["type"]
    who = "Anyone with the link" if kind == "anyone" else f"Domain: {permission['domain']}" if kind == "domain" else f"{kind.capitalize()}: {permission['emailAddress']}"
    extras = [f"expires: {permission['expirationTime']}"] if "expirationTime" in permission else []
    extras += [f"inherited from: {place}" for place in permission["inheritedFrom"][:1]]
    return f"{who} ({permission['role']}) [id: {permission['id']}]" + (f" | {', '.join(extras)}" if extras else "")


def words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.lower())


def link(file: dict) -> str:
    if file["mimeType"] == FOLDER:
        return f"https://drive.google.com/drive/folders/{file['id']}"
    if file["mimeType"] in EDITORS:
        return f"https://docs.google.com/{EDITORS[file['mimeType']]}/d/{file['id']}/edit?usp=drivesdk"
    if file["mimeType"] == FORM:
        return f"https://docs.google.com/forms/d/{file['id']}/edit?usp=drivesdk"
    return f"https://drive.google.com/file/d/{file['id']}/view?usp=drivesdk"


class Drive(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The connector takes null for an argument it can do without, and camelCase for its names (core/portable_schema_middleware.py,
        core/camel_case_middleware.py), but not two spellings of one."""
        known, needed = tool["inputSchema"]["properties"], tool["inputSchema"].get("required", [])
        names = {key: key if key in known else re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", key).lower() for key in arguments}
        spelled = {key: name if name in known and list(names.values()).count(name) == 1 else key for key, name in names.items()}
        return {
            spelled[key]: value for key, value in arguments.items()
            if not (value is None and spelled[key] in known and spelled[key] not in needed and "default" not in known[spelled[key]])
        }

    def check_state(self) -> None:
        state = self.state
        if set(state) - {"approved"} != {"user", "root", "people", "groups", "drives", "files"}:
            raise ValueError(f"the data must hold exactly user, root, people, groups, drives and files, and maybe approved, not {sorted(state)}")
        if unknown := set(state.get("approved", [])) - {known["name"] for app in self.apps.values() if app is not self for known in app.connector["tools"]}:
            raise ValueError(f"approved names {sorted(unknown)}, no tools of the apps that share this data")
        texts = {"type": "array", "items": {"type": "string"}}
        if found := problem({"properties": {"user": {"type": "string"}, "people": {"type": "object", "additionalProperties": {"type": "string"}}, "groups": {"type": "object", "additionalProperties": texts}}}, state, "the data", {}):
            raise ValueError(found)
        self.groups = {email.lower(): members for email, members in state["groups"].items()}
        # Every item by its id: the files, and the folders they are in at the top, My Drive's root and each shared
        # drive, whose permissions are its members.
        mine = {"id": state["root"], "name": "My Drive", "mimeType": FOLDER, "permissions": [{"type": "user", "role": "owner", "emailAddress": state["user"]}]}
        self.drives = {drive["id"]: {"id": drive["id"], "name": drive["name"], "mimeType": FOLDER, "createdTime": drive["createdTime"], "permissions": drive["permissions"]} for drive in state["drives"]}
        self.items = {state["root"]: mine} | self.drives | {file["id"]: file for file in state["files"]}
        if len(self.items) != 1 + len(state["drives"]) + len(state["files"]):
            raise ValueError("two items have the same id")
        for drive in state["drives"]:
            if extra := set(drive) - {"id", "name", "createdTime", "permissions", "hidden", "restrictions"}:
                raise ValueError(f"shared drive {drive['id']} has unknown fields: {sorted(extra)}")
            limits = drive.get("restrictions", {})
            if (extra := set(limits) - RESTRICTIONS) or not all(isinstance(on, bool) for on in limits.values()):
                raise ValueError(f"shared drive {drive['id']} has restrictions that are not modelled: {sorted(extra) or limits}")
        for file in state["files"]:
            if (extra := set(file) - FILE) or (missing := {"id", "name", "mimeType", "createdTime", "modifiedTime", "permissions"} - set(file)):
                raise ValueError(f"file {file.get('id')} has unknown fields {sorted(extra)}" if extra else f"file {file.get('id')} has no {sorted(missing)}")
            parents = file.get("parents", [])
            if len(parents) > 1 or any(self.items.get(parent, {}).get("mimeType") != FOLDER for parent in parents):
                raise ValueError(f"file {file['id']} must have at most one parent, a folder of the data: {parents}")
            if file["mimeType"] == SHORTCUT and file["shortcutDetails"]["targetId"] not in self.items:
                raise ValueError(f"shortcut {file['id']} points at no item of the data")
            if "inheritedPermissionsDisabled" in file and file["mimeType"] != FOLDER:
                raise ValueError(f"file {file['id']} is no folder, which alone has limited access")
            if file["mimeType"] in (FOLDER, SHORTCUT) and {"content", "size"} & set(file):
                raise ValueError(f"file {file['id']} is a folder or a shortcut, which has no content")
            if not isinstance(file.get("content", ""), str) and EDITOR_APPS.get(file["mimeType"]) not in self.apps:
                raise ValueError(f"file {file['id']} has a content that is no text, which only a Doc, a Sheet or a form may have, and only with its app sharing this data")
            for time in ("createdTime", "modifiedTime", "sharedWithMeTime", "viewedByMeTime"):
                instant(file.get(time, file["createdTime"]))
        for item in self.items.values():
            path = self.path(item)
            for permission in item["permissions"]:
                self.check_permission(item, permission, path[-1]["id"] in self.drives)
                if self.barred(item, permission):
                    raise ValueError(f"item {item['id']} gives {permission} against its shared drive's restrictions")
            given = [grantee(permission) for permission in item["permissions"]]
            if len(set(given)) != len(given):
                raise ValueError(f"item {item['id']} gives someone two permissions")
            if path[-1]["id"] not in self.drives and [permission["role"] for permission in item["permissions"]].count("owner") != 1:
                raise ValueError(f"item {item['id']} is in no shared drive, so it must have exactly one owner")

    def check_permission(self, item: dict, permission: dict, shared: bool) -> None:
        kind, role = permission["type"], permission["role"]
        named = {"user": {"emailAddress"}, "group": {"emailAddress"}, "domain": {"domain"}, "anyone": set()}[kind]
        roles = ["reader", "commenter", "writer"] + (["fileOrganizer"] if item["mimeType"] == FOLDER else []) + (["organizer"] if item["id"] in self.drives else []) if shared else ["reader", "commenter", "writer", "owner"]
        if not {"type", "role"} | named <= set(permission) <= {"type", "role"} | named | {"expirationTime" if "emailAddress" in named else "allowFileDiscovery"}:
            raise ValueError(f"item {item['id']} has a {kind} permission with the fields {sorted(permission)}")
        if role not in roles:
            raise ValueError(f"item {item['id']} gives the role {role}; it may give {', '.join(roles)}")
        if kind in ("user", "group") and (kind == "group") != (permission["emailAddress"].lower() in self.groups):
            raise ValueError(f"item {item['id']} names {permission['emailAddress']} a {kind}, which groups contradicts")
        if "expirationTime" in permission:
            instant(permission["expirationTime"])

    def text(self, file: dict) -> str:
        """The text of a file's content."""
        content, editor = file.get("content", ""), self.apps.get(EDITOR_APPS.get(file["mimeType"]))
        return editor.text(content) if editor else content

    def size(self, file: dict) -> int | None:
        """A file's bytes; None for what has none, a folder or a shortcut."""
        return None if file["mimeType"] in (FOLDER, SHORTCUT) else file.get("size", len(self.text(file).encode()))

    @property
    def now(self) -> str:
        """The start of the run's date: the time of every change."""
        return f"{self.today}T00:00:00.000Z"

    def path(self, item: dict) -> list[dict]:
        """The item, its folder, and so on up to My Drive's root, a shared drive or the last folder there is."""
        path = [item]
        while parents := path[-1].get("parents"):
            path.append(self.items[parents[0]])
            if len(path) > len(self.items):
                raise ValueError(f"item {item['id']} is inside itself")
        return path

    def drive(self, item: dict) -> str | None:
        """The id of the shared drive the item is in, or is."""
        top = self.path(item)[-1]["id"]
        return top if top in self.drives else None

    def trashed(self, file: dict) -> bool:
        """Whether it, or a folder it is in, was put in the trash."""
        return any(place.get("trashed", False) for place in self.path(file))

    # ------------------------------------------------------------------------------------------------
    # Who may do what.

    def permissions(self, item: dict) -> list[dict]:
        """Everyone's permission on the item as Drive lists it: its own and the inherited ones, one a grantee, with the
        highest role. ``direct`` is the one given here, ``inherited`` the highest role from above, and
        ``inheritedFrom`` the items it comes from (shown only in a shared drive, as Drive does). On a folder with limited
        access, the inherited ones but the organizers' are ``view`` metadata: they see the folder and don't open it."""
        found: dict[str, dict] = {}
        # What limited access leaves of the permissions from above: on the folder itself the view, inside it nothing.
        limit, shared = None, self.drive(item)
        for place in self.path(item):
            for given in place["permissions"]:
                if "expirationTime" in given and instant(given["expirationTime"]) <= instant(self.now):
                    continue
                if limit and given["role"] != "organizer":
                    if limit == "metadata":
                        found.setdefault(grantee(given), {**given, "role": "reader", "view": "metadata", "id": grantee(given), "direct": None, "inherited": None, "inheritedFrom": [place["id"]] if shared else []})
                    continue
                here = found.setdefault(grantee(given), {**given, "id": grantee(given), "direct": None, "inherited": None, "inheritedFrom": []})
                if place is item:
                    here["direct"] = given
                    continue
                # A folder's owner edits what others own in it.
                role = "writer" if given["role"] == "owner" else given["role"]
                here["inherited"] = max(here["inherited"] or role, role, key=RANK.get)
                if shared:
                    here["inheritedFrom"].append(place["id"])
                if here["direct"] is None and here["role"] == "owner" or RANK[role] > RANK[here["role"]]:
                    here["role"] = role
                    here.pop("expirationTime", None)
                    here.pop("view", None)
                    here.update({key: given[key] for key in ("expirationTime",) if key in given})
            if place.get("inheritedPermissionsDisabled", False):
                limit = "metadata" if place is item else "nothing"
        return list(found.values())

    def reaches(self, permission: dict) -> bool:
        """Whether the permission gives the account access."""
        user = self.state["user"].lower()
        if permission["type"] == "domain":
            return user.endswith("@" + permission["domain"].lower())
        return permission["type"] == "anyone" or user in self.members(permission["emailAddress"], set())

    def members(self, email: str, seen: set[str]) -> set[str]:
        """The email itself, and for a group its members and theirs."""
        if email not in seen:
            seen.add(email)
            for member in self.groups.get(email.lower(), []):
                self.members(member, seen)
        return {member.lower() for member in seen}

    def role(self, item: dict) -> str | None:
        """The account's highest role on the item; None without access to its content."""
        return max((given["role"] for given in self.permissions(item) if "view" not in given and self.reaches(given)), key=RANK.get, default=None)

    def sees(self, item: dict) -> bool:
        """Whether the item is there for the account, opened or not."""
        return any(self.reaches(given) for given in self.permissions(item))

    def may(self, item: dict, role: str) -> bool:
        return RANK.get(self.role(item), -1) >= RANK[role]

    def may_share(self, item: dict) -> bool:
        if self.drive(item):
            managed = item["id"] in self.drives or self.restricted(item, "sharingFoldersRequiresOrganizerPermission")
            return self.may(item, "writer" if item["mimeType"] != FOLDER else "organizer" if managed else "fileOrganizer")
        return self.may(item, "writer" if item.get("writersCanShare", True) else "owner")

    def restricted(self, item: dict, restriction: str) -> bool:
        """Whether the item's shared drive has the restriction."""
        return any(drive["id"] == self.drive(item) and drive.get("restrictions", {}).get(restriction, False) for drive in self.state["drives"])

    def barred(self, item: dict, given: dict) -> bool:
        """Whether the shared drive's restrictions forbid the permission on the item. Its domain is the account's, which
        could not be in it otherwise; its members are those of its own permissions."""
        named = given["domain"] if given["type"] == "domain" else given.get("emailAddress", "").rpartition("@")[2]
        if self.restricted(item, "domainUsersOnly") and named.lower() != self.state["user"].rpartition("@")[2].lower():
            return True
        if item["id"] in self.drives or not self.restricted(item, "driveMembersOnly"):
            return False
        members = {member for own in self.drives[self.drive(item)]["permissions"] for member in self.members(own["emailAddress"], set())}
        return given.get("emailAddress", "").lower() not in members

    def bar(self, drive: str) -> None:
        """Takes from the shared drive's items the permissions its restrictions forbid, after an item or a membership changed.
        Google's API guides say that a restricted drive's items are open to no one else, not what becomes of the permission itself
        (undocumented)."""
        for file in self.state["files"]:
            if self.drive(file) == drive:
                file["permissions"] = [given for given in file["permissions"] if not self.barred(file, given)]

    def locked(self, file: dict) -> bool:
        """Whether the account may not copy or download the file, by its setting or its shared drive's."""
        return (file.get("copyRequiresWriterPermission", False) or self.restricted(file, "copyRequiresWriterPermission")) and not self.may(file, "writer")

    def visible_permissions(self, item: dict) -> list[dict] | None:
        """drive_helpers.visible_permissions: None when Drive hides them from the account."""
        return self.permissions(item) if (self.may(item, "writer") if self.drive(item) else self.may_share(item)) else None

    def need(self, allowed: bool, item: dict) -> None:
        if not allowed:
            raise HttpError(403, "insufficientFilePermissions", f"The user does not have sufficient permissions for file {item['id']}.", f"files/{item['id']}")

    # ------------------------------------------------------------------------------------------------
    # The API's methods the tools call.

    def get(self, file_id: str) -> dict:
        """files.get"""
        item = self.items.get(self.state["root"] if file_id == "root" else file_id)
        if item is None or not self.sees(item):
            raise HttpError(404, "notFound", f"File not found: {file_id}.", f"files/{file_id}", "fileId")
        return item

    def resolve(self, file_id: str) -> dict:
        """drive_helpers.resolve_drive_item: a shortcut's target."""
        item = self.get(file_id)
        for _ in range(5):
            if item["mimeType"] != SHORTCUT:
                return item
            item = self.get(item["shortcutDetails"]["targetId"])
        raise Refused(f"Shortcut resolution exceeded 5 hops starting from '{file_id}'.")

    def folder(self, folder_id: str) -> dict:
        """drive_helpers.resolve_folder_id"""
        item = self.resolve(folder_id)
        if item["mimeType"] != FOLDER:
            raise Refused(f"Resolved ID '{item['id']}' (from '{folder_id}') is not a folder; mimeType={item['mimeType']}.")
        return item

    def owner(self, item: dict) -> str | None:
        return next((permission["emailAddress"] for permission in item["permissions"] if permission["role"] == "owner"), None)

    def listed(self, query: str, page_size: int, page_token: str | None, drive_id: str | None, all_drives: bool, corpora: str | None, order_by: str | None) -> tuple[list[dict], str | None]:
        """files.list with drive_helpers.build_drive_list_params: a page of the files the query finds, and the next one's token."""
        corpora = corpora or ("drive" if drive_id else "allDrives" if all_drives else "user")
        if corpora not in ("user", "domain", "drive", "allDrives"):
            raise HttpError(400, "invalid", "Invalid Value", location="corpora")
        if (corpora == "drive") != bool(drive_id) or corpora in ("drive", "allDrives") and not all_drives:
            raise HttpError(400, "invalid", "The specified corpora, driveId and includeItemsFromAllDrives do not go together.", location="corpora")
        if drive_id and (drive_id not in self.drives or self.role(self.drives[drive_id]) is None):
            raise HttpError(404, "notFound", f"Shared drive not found: {drive_id}", location="driveId")
        asked = Query(query, self)
        keys = [key.split() for key in (order_by or "").split(",") if key.strip()]
        if any(key[0] not in ORDER_KEYS or key[1:] not in ([], ["desc"]) for key in keys):
            raise HttpError(400, "invalid", "Invalid Value", location="orderBy")
        if keys and re.search(r"\bfullText\b", re.sub(LITERAL, "", query)):
            raise HttpError(400, "badRequest", "Sorting is not supported for queries with fullText terms. Results are always in descending relevance order.", location="orderBy")

        def held(file: dict) -> bool:
            # A file open to anyone with the link, or a domain with it, is found only when it says so.
            if not any(self.reaches(given) and ("emailAddress" in given or given.get("allowFileDiscovery")) for given in self.permissions(file)):
                return False
            if corpora == "domain":
                return any(given["type"] == "domain" for given in self.permissions(file))
            return corpora == "allDrives" or self.drive(file) == drive_id

        found = [file for file in self.state["files"] if held(file) and asked.matches(file)]
        # With no order asked for, Drive promises none: the latest changed first.
        for key, *desc in reversed(keys or [["modifiedTime", "desc"]]):
            found.sort(key=functools.partial(self.sort_key, key), reverse=bool(desc))
        if asked.sought:
            found.sort(key=asked.score, reverse=True)
        return self.page(found, page_size, page_token, f"{query}|{corpora}|{drive_id}|{order_by}", 1000)

    def sort_key(self, key: str, file: dict):
        if key in ("name", "name_natural"):
            return [(0, int(part), "") if part.isdigit() else (1, 0, part) for part in re.split(r"(\d+)", file["name"].lower())] if key == "name_natural" else file["name"].lower()
        if key == "folder":
            return file["mimeType"] != FOLDER
        if key == "starred":
            return not file.get("starred", False)
        if key == "quotaBytesUsed":
            return self.size(file) or 0
        time = {"recency": "modifiedTime", "modifiedByMeTime": "modifiedTime"}.get(key, key)
        return instant(file[time]) if time in file and (key != "modifiedByMeTime" or file.get("lastModifyingUser") == self.state["user"]) else datetime.min.replace(tzinfo=UTC)

    def page(self, found: list[dict], page_size: int, page_token: str | None, asked: str, most: int) -> tuple[list[dict], str | None]:
        """A page of ``found``; a token is good only for the request it came from."""
        if page_size < 1:
            raise HttpError(400, "invalidParameter", f"Invalid value '{page_size}'. Values must be within the range: [1, {most}]", location="pageSize")

        def token(start: int) -> str:
            return "~!!~" + base64.urlsafe_b64encode(hashlib.sha256(f"{start}|{asked}".encode()).digest() + str(start).encode()).decode()

        start = 0
        if page_token:
            start = next((at for at in range(1, len(found)) if token(at) == page_token), None)
            if start is None:
                raise HttpError(400, "invalid", "Invalid Value", location="pageToken")
        end = start + min(page_size, most)
        return found[start:end], token(end) if end < len(found) else None

    def create(self, name: str, mime_type: str, folder: dict, **fields) -> dict:
        """files.create"""
        if not self.may(folder, "writer"):
            raise HttpError(403, "insufficientParentPermissions", "Insufficient permissions for the specified parent.")
        while (made := "1" + base64.urlsafe_b64encode(hashlib.sha256(f"file {self.new_number()}".encode()).digest()).decode()[:32]) in self.items:
            pass
        file = {
            "id": made, "name": name, "mimeType": mime_type, "parents": [folder["id"]],
            "createdTime": self.now, "modifiedTime": self.now, "lastModifyingUser": self.state["user"],
            "permissions": [] if self.drive(folder) else [{"type": "user", "role": "owner", "emailAddress": self.state["user"]}], **fields,
        }
        self.state["files"].append(file)
        self.items[file["id"]] = file
        return file

    def move(self, file: dict, add: list[str], remove: list[str]) -> None:
        """files.update's addParents and removeParents."""
        current = file.get("parents", [])
        if set(remove) - set(current):
            raise HttpError(404, "notFound", f"File not found: {sorted(set(remove) - set(current))[0]}.", f"files/{file['id']}", "removeParents")
        after = [parent for parent in current if parent not in remove] + [parent for parent in add if parent not in current]
        if len(after) > 1:
            raise HttpError(403, "cannotAddParent", "Increasing the number of parents is not allowed", f"files/{file['id']}")
        if after == current:
            return
        old = self.drive(file)
        if not after:
            if old:
                raise HttpError(403, "teamDrivesParentLimit", "A shared drive item must have exactly one parent.", f"files/{file['id']}")
            after = [self.state["root"]]
        target = self.items[after[0]]
        new = self.drive(target)
        if file in self.path(target):
            raise HttpError(403, "cannotMoveIntoDescendant", "A folder cannot be moved into itself or a folder inside it.", f"files/{file['id']}")
        # ref-roles: within a shared drive a fileOrganizer or organizer moves items, out of one only an organizer, by a role
        # on a folder the item is in, not on the item.
        self.need(self.may(self.items[current[0]], "fileOrganizer" if old == new else "organizer") if old else self.may(file, "writer"), file)
        if not self.may(target, "fileOrganizer" if old and old == new else "writer"):
            raise HttpError(403, "insufficientParentPermissions", "Insufficient permissions for the specified parent.", f"files/{file['id']}")
        if new and old != new and file["mimeType"] == FOLDER:
            raise HttpError(403, "teamDrivesFolderMoveInNotSupported", "Moving folders into shared drives is not supported.", f"files/{file['id']}")
        if old and not new:
            # Whoever moves it owns it, and all that is in it. My Drive has no fileOrganizer: an editor there (undocumented).
            owner = {"type": "user", "role": "owner", "emailAddress": self.state["user"]}
            for moved in [inside for inside in self.state["files"] if file in self.path(inside)]:
                others = [{**given, "role": "writer"} if given["role"] == "fileOrganizer" else given for given in moved["permissions"] if grantee(given) != grantee(owner)]
                moved["permissions"] = [*others, owner]
        if new and not old:
            # The drive owns it now.
            file["permissions"] = [given for given in file["permissions"] if given["role"] != "owner"]
        file["parents"] = after
        if new:
            self.bar(new)

    def permission(self, item: dict, permission_id: str) -> dict:
        """permissions.get"""
        found = next((given for given in self.permissions(item) if given["id"] == permission_id), None)
        if found is None:
            raise HttpError(404, "notFound", f"Permission not found: {permission_id}.", f"files/{item['id']}/permissions/{permission_id}", "permissionId")
        return found

    def set_direct(self, item: dict, wanted: dict) -> dict:
        """The item's own permission for a grantee made ``wanted``; the permission it then has."""
        kept = [given for given in item["permissions"] if grantee(given) != grantee(wanted)]
        item["permissions"][:] = [*kept, wanted]
        self.bump(item)
        return self.permission(item, grantee(wanted))

    def bump(self, item: dict) -> None:
        if item["id"] not in self.drives and item["id"] != self.state["root"]:
            item["version"] = item.get("version", 1) + 1

    def stamp(self, file: dict) -> None:
        file |= {"modifiedTime": self.now, "lastModifyingUser": self.state["user"]}

    def opened(self, file_id: str, mime_type: str, role: str) -> dict:
        """The file for the app that edits its type, which needs ``role`` on it. Undocumented: the errors' words."""
        file = self.items.get(file_id)
        if file is None:
            raise ToolError("NOT_FOUND: Requested entity was not found.")
        if not self.may(file, role):
            raise ToolError("PERMISSION_DENIED: The caller does not have permission")
        if file["mimeType"] != mime_type:
            raise ToolError("FAILED_PRECONDITION: This operation is not supported for this document")
        return file

    def edited(self, file: dict, tool: str) -> None:
        """Notes a change by ``tool``, of another app, to the file's content or name. A change to a file others can open needs the person's
        approval (developers.google.com/workspace/guides/mcp-elicitation), which no agent can ask for here."""
        if self.shared(file) and tool not in self.state.get("approved", []):
            raise ToolError(UNAPPROVED)
        self.stamp(file)
        self.bump(file)

    def check_expiration(self, item: dict, given: dict) -> None:
        """manage-sharing, "Set an expiration date to limit file access"."""
        if "expirationTime" not in given:
            return
        at, now = instant(given["expirationTime"]), instant(self.now)
        problem = (
            "Expiration dates can only be set on user and group permissions." if "emailAddress" not in given
            else "The expiration date must be in the future." if at <= now
            else "The expiration date cannot be more than one year in the future." if at > now + timedelta(days=366)
            else "On folders, expiration dates can only be set on the reader role." if item["mimeType"] == FOLDER and given["role"] != "reader"
            else None
        )
        if problem:
            raise HttpError(403, "cannotSetExpiration", problem, f"files/{item['id']}/permissions")

    def grant(self, item: dict, kind: str, role: str, to: str | None, expiration: str | None = None, discovery: bool | None = None) -> dict:
        """permissions.create. For someone with a permission here already, the higher role stays."""
        self.need(self.may_share(item) and item["id"] != self.state["root"], item)
        given = {"type": kind, "role": role}
        if kind != "anyone":
            field, form = ("domain", r"[^@\s]+\.[^@\s]+") if kind == "domain" else ("emailAddress", r"[^@\s]+@[^@\s]+\.[^@\s]+")
            if not isinstance(to, str) or not re.fullmatch(form, to):
                raise HttpError(400, "invalid", f"The specified {field} is invalid or not applicable for the given permission type.", f"files/{item['id']}/permissions", f"permission.{field}")
            # Drive knows whether an address is a group's.
            given |= {field: to} if kind == "domain" else {"type": "group" if to.lower() in self.groups else "user", field: to}
        if item["id"] in self.drives and kind in ("domain", "anyone") or self.barred(item, given):
            raise HttpError(400, "invalidSharingRequest", 'Bad Request. User message: "ACL change not allowed."', f"files/{item['id']}/permissions")
        given |= {} if expiration is None else {"expirationTime": expiration}
        given |= {"allowFileDiscovery": True} if discovery and kind in ("domain", "anyone") else {}
        self.check_expiration(item, given)
        before = next((own for own in item["permissions"] if grantee(own) == grantee(given)), None)
        if before and RANK[before["role"]] > RANK[role]:
            given["role"] = before["role"]
        return self.set_direct(item, given)

    def update_permission(self, item: dict, permission_id: str, role: str, expiration: str | None = None, discovery: bool | None = None) -> dict:
        """permissions.update"""
        self.need(self.may_share(item), item)
        held = self.permission(item, permission_id)
        self.need(held["role"] != "owner", item)
        if held["inherited"] and (RANK[role] < RANK[held["inherited"]] or held["direct"] is None and (RANK[role] == RANK[held["inherited"]])):
            self.inherited(item, permission_id)
        fields = {key: value for key, value in (held["direct"] or held).items() if key in ("type", "emailAddress", "domain", "expirationTime", "allowFileDiscovery")}
        given = fields | {"role": role} | ({} if expiration is None else {"expirationTime": expiration})
        if discovery is False:
            given.pop("allowFileDiscovery", None)
        self.check_expiration(item, given)
        return self.set_direct(item, given)

    def delete_permission(self, item: dict, permission_id: str) -> None:
        """permissions.delete"""
        held = self.permission(item, permission_id)
        self.need(held["role"] != "owner" and (self.may_share(item) or held.get("emailAddress") == self.state["user"]), item)
        if held["direct"] is None:
            self.inherited(item, permission_id)
        item["permissions"].remove(held["direct"])
        if item["id"] in self.drives:
            self.bar(item["id"])
        self.bump(item)

    def inherited(self, item: dict, permission_id: str) -> None:
        """Refuses a change to an inherited permission, in the words handle-errors gives for a shared drive's."""
        shared = bool(self.drive(item))
        raise HttpError(
            403, "cannotModifyInheritedTeamDrivePermission" if shared else "cannotModifyInheritedPermission",
            f"Cannot update or delete an inherited permission{' on a shared drive item' if shared else ''}.", f"files/{item['id']}/permissions/{permission_id}",
        )

    # ------------------------------------------------------------------------------------------------
    # The tools, in the order and the words of drive_tools.py.

    def person(self, email: str) -> str:
        return self.state["people"].get(email, "")

    def line(self, file: dict, extra: str) -> str:
        """A file in a detailed list."""
        editor = file.get("lastModifyingUser")
        named = f"{self.person(editor)} <{editor}>" if editor and self.person(editor) else editor
        return (
            f'- Name: "{file["name"]}" (ID: {file["id"]}, Type: {file["mimeType"]}' + (f", Size: {self.size(file)}" if self.size(file) is not None else "")
            + f", Created: {file['createdTime']}, Modified: {file['modifiedTime']}" + (f", Last Edited By: {named}" if named else "") + f"{extra}) Link: {link(file)}"
        )

    @tool
    def search_drive_files(self, user_google_email, query, page_size, include_items_from_all_drives, detailed, include_trashed, page_token=None, drive_id=None, corpora=None, file_type=None, order_by=None):
        if any(pattern.search(query) for pattern in QUERY):
            final = re.sub(rf"({LITERAL})|\b({'|'.join(V2_FIELDS)})\b", lambda found: found[1] or V2_FIELDS[found[2].lower()], query, flags=re.I)
        else:
            escaped = query.replace("\\", "\\\\").replace("'", "\\'")
            final = f"fullText contains '{escaped}'"
        if not include_trashed and not re.search(r"\btrashed\s*!?=\s*(true|false)\b", re.sub(LITERAL, "''", final), re.I):
            final = f"({final}) and trashed=false"
        if file_type is not None:
            final = f"({final}) and mimeType = '{self.mime(file_type)}'"
        files, token = self.listed(final, page_size, page_token, drive_id, include_items_from_all_drives, corpora, order_by)
        if not files and not token:
            return f"No files found for '{query}'."

        def anyone(file: dict) -> str:
            # files.list gives a file's permissions as files.get does: not for a shared drive's.
            given = [] if self.drive(file) else self.visible_permissions(file) or []
            return next((f", Anyone with link: {permission['role']}" for permission in given if permission["type"] == "anyone"), "")

        lines = [self.line(file, anyone(file)) if detailed else f'- Name: "{file["name"]}" (ID: {file["id"]}, Type: {file["mimeType"]})' for file in files]
        return "\n".join([f"Found {len(files)} files for {user_google_email} matching '{query}':", *lines, *([f"nextPageToken: {token}"] if token else [])])

    def mime(self, file_type: str) -> str:
        """drive_helpers.resolve_file_type_mime"""
        kind = file_type.strip().lower()
        if not kind:
            raise Refused("file_type cannot be empty.")
        if "/" in kind:
            if not re.fullmatch(r"[a-z0-9!#$&^_.+-]+/[a-z0-9!#$&^_.+-]+", kind):
                raise Refused(f"Invalid MIME type '{file_type}'. Expected format like 'application/pdf'.")
            return kind
        if kind not in FILE_TYPES:
            raise Refused(f"Unknown file_type '{file_type}'. Pass a MIME type directly (e.g. 'application/pdf') or use one of the friendly names: {', '.join(sorted(FILE_TYPES))}")
        return FILE_TYPES[kind]

    @tool
    def get_drive_file_content(self, user_google_email, file_id, offset, full_content):
        if offset < 0:
            raise ToolError(f"Error calling tool 'get_drive_file_content': offset must be >= 0, got {offset}.")
        file = self.resolve(file_id)
        mime = file["mimeType"]
        if mime.startswith(GOOGLE) and mime not in EDITORS:
            raise HttpError(403, "fileNotDownloadable", "Only files with binary content can be downloaded. Use Export with Docs Editors files.", f"files/{file['id']}", "alt")
        if self.locked(file):
            raise HttpError(403, "cannotDownloadFile", "This file cannot be downloaded by the user.", f"files/{file['id']}")
        if "content" in file:
            text = self.text(file)
        elif mime == "application/pdf":
            text = f"[Could not extract text from PDF ({self.size(file)} bytes) - the file may be scanned/image-only. Use get_drive_file_download_url to get a direct download link instead.]"
        else:
            text = f"[Binary or unsupported text encoding for mimeType '{mime}' - {self.size(file)} bytes]"
        return (
            f'File: "{file["name"]}" (ID: {file["id"]}, Type: {mime}, Version: {file.get("version", 1)})\nLink: {link(file)}\n\n--- CONTENT ---\n'
            + self.content_page(text, offset, None if full_content else PAGE_CHARS)
        )

    def content_page(self, text: str, offset: int, most: int | None) -> str:
        """core/file_limits.page_content_text"""
        total = len(text)
        if offset > total:
            return f"[offset={offset:,} is past the end of the content ({total:,} characters).]"
        if most is None or total - offset <= most:
            return text[offset:]
        page = text[offset:offset + most]
        if (line_end := page.rfind("\n") + 1) >= most / 2:
            page = page[:line_end]
        end = offset + len(page)
        return (
            f"{page}\n\n[Truncated: showing characters {offset:,} to {end:,} of {total:,}; {total - end:,} more follow (default page size {most:,}, set by "
            f"WORKSPACE_MCP_MAX_CONTENT_CHARS). Call again with offset={end} to read on, or pass full_content=True for the whole file.]"
        )

    @tool
    def list_drive_items(
        self, user_google_email, folder_id, page_size, include_items_from_all_drives, detailed, resource_type, include_organizers, page_token=None, drive_id=None, corpora=None, file_type=None, order_by=None, query=None,
    ):
        kind = resource_type.lower().strip()
        if kind == "shared_drives":
            return self.list_shared_drives(user_google_email, page_size, page_token, query, include_organizers)
        if kind != "items":
            raise Refused("resource_type must be either 'items' or 'shared_drives'")
        final = f"'{self.folder(folder_id)['id']}' in parents and trashed=false"
        if file_type is not None:
            final = f"({final}) and mimeType = '{self.mime(file_type)}'"
        files, token = self.listed(final, page_size, page_token, drive_id, include_items_from_all_drives, corpora, order_by)
        if not files and not token:
            return f"No items found in folder '{folder_id}'."
        lines = [
            self.line(file, f", Drive ID: {self.drive(file)}" if self.drive(file) else "") if detailed else f'- Name: "{file["name"]}" (ID: {file["id"]}, Type: {file["mimeType"]})'
            for file in files
        ]
        return "\n".join([f"Found {len(files)} items in folder '{folder_id}' for {user_google_email}:", *lines, *([f"nextPageToken: {token}"] if token else [])])

    def list_shared_drives(self, email: str, page_size: int, page_token: str | None, query: str | None, include_organizers: bool) -> str:
        """drive_helpers._list_shared_drives_impl"""
        matches = Query(query, self, shared_drives=True).matches if query else lambda drive: True
        found = sorted((drive for drive in self.state["drives"] if self.role(self.drives[drive["id"]]) and matches(drive)), key=lambda drive: drive["name"].lower())
        drives, token = self.page(found, min(max(page_size, 1), 100), page_token, f"drives|{query}", 100)
        if not drives:
            return f"No shared drives found for {email}."
        parts = [f"Found {len(drives)} shared drives for {email}:"]
        for drive in drives:
            item = self.drives[drive["id"]]
            may = [name for name, role in (("canManageMembers", "organizer"), ("canEdit", "writer")) if self.may(item, role)]
            limits = [name for name, on in drive.get("restrictions", {}).items() if on]
            parts.append(
                f'- Name: "{drive["name"]}" (ID: {drive["id"]}, Created: {drive["createdTime"]}){" [hidden]" if drive.get("hidden") else ""} '
                f"Capabilities: {', '.join(may) or 'none'}; Restrictions: {', '.join(limits) or 'none'}"
            )
            if include_organizers:
                people = [given for given in self.permissions(item) if given["role"] == "organizer"] if self.may(item, "writer") else None
                if people is None:
                    parts.append("  Organizers: <error: 403: The user does not have sufficient permissions for this file.>")
                elif not people:
                    parts.append("  Organizers: <none returned>")
                for given in people or []:
                    name = self.person(given["emailAddress"])
                    parts.append(f"  Organizer ({given['type']}): {given['emailAddress']}" + (f' ("{name}")' if name else ""))
        return "\n".join([*parts, *([f"nextPageToken: {token}"] if token else [])])

    @tool
    def create_drive_folder(self, user_google_email, folder_name, parent_folder_id):
        return self.new_folder(user_google_email, folder_name, parent_folder_id)

    def new_folder(self, email: str, name: str, parent: str) -> str:
        folder = self.create(name, FOLDER, self.folder(parent))
        return f"Successfully created folder '{name}' (ID: {folder['id']}) in folder '{parent}' for {email}. Link: {link(folder)}"

    @tool
    def create_drive_file(
        self, user_google_email, file_name, folder_id, content=None, mime_type=None, fileUrl=None, base64_content=None, content_mime_type=None, base64_sha256=None, shortcut_target_id=None,
    ):
        mime = mime_type.strip().lower() if mime_type is not None else None
        given = [name for name, value in (("content", content), ("fileUrl", fileUrl), ("base64_content", base64_content), ("content_mime_type", content_mime_type), ("base64_sha256", base64_sha256)) if value is not None]
        if shortcut_target_id is not None:
            if given:
                raise Refused(f"A shortcut has no content of its own; do not pass {', '.join(map(repr, given))} with shortcut_target_id.")
            if mime not in (None, SHORTCUT):
                raise Refused(f"shortcut_target_id creates a '{SHORTCUT}' file; omit mime_type or set it to that value, not '{mime}'.")
            target = self.get(shortcut_target_id.strip())
            file = self.create(file_name, SHORTCUT, self.folder(folder_id), shortcutDetails={"targetId": target["id"]})
            return f"Successfully created shortcut '{file_name}' (ID: {file['id']}) to '{target['id']}' ({target['mimeType']}) in folder '{folder_id}' for {user_google_email}. Link: {link(file)}"
        mime = mime or "text/plain"
        if mime == SHORTCUT:
            raise Refused("Creating a shortcut requires shortcut_target_id: the ID of the file or folder the shortcut points to.")
        if mime == FOLDER:
            if given:
                raise Refused("Folders cannot contain file content. Remove 'content', 'base64_content', and 'fileUrl' when creating a folder, or use a different mime_type.")
            return self.new_folder(user_google_email, file_name, folder_id)
        for name, value in (("content_mime_type", content_mime_type), ("base64_sha256", base64_sha256)):
            if value is not None and base64_content is None and (content is not None or fileUrl):
                raise Refused(f"'{name}' can only be used with 'base64_content'.")
        self.no_transfer(fileUrl=fileUrl, base64_content=base64_content)
        if content is None:
            raise Refused("You must provide one of 'content', 'fileUrl', or 'base64_content'.")
        if mime.startswith(GOOGLE) and mime not in EDITORS:
            raise HttpError(400, "invalid", f"Text cannot be converted into {mime}. {'create_form makes a form' if mime == FORM and 'google-forms' in self.apps else 'Choose another type'}.", location="mimeType")
        file = self.create(file_name, mime, self.folder(folder_id), content=content)
        return f"Successfully created file '{file_name}' (ID: {file['id']}) in folder '{folder_id}' for {user_google_email}. Link: {link(file)}"

    def no_transfer(self, **sources: str | None) -> None:
        if given := [name for name, value in sources.items() if value is not None]:
            raise Refused(f"{' and '.join(given)}: this server has no network or local file access and takes no binary content. Provide the text as 'content'.")

    @tool
    def get_drive_file_permissions(self, user_google_email, file_id):
        file = self.resolve(file_id)
        permissions, owner, parents = self.visible_permissions(file), self.owner(file), self.shown_parents(file)
        parts = [
            f"File: {file['name']}", f"ID: {file['id']}", f"Type: {file['mimeType']}", f"Parents: {', '.join(parents) or 'None (root or orphaned)'}",
            f"Owners: {f'{self.person(owner) or owner} ({owner})' if owner else 'None available'}", f"Size: {'N/A' if self.size(file) is None else self.size(file)} bytes",
            f"Created: {file.get('createdTime', 'N/A')}", f"Modified: {file.get('modifiedTime', 'N/A')}", f"Trashed: {self.trashed(file)}",
            *([f"Shared Drive ID: {self.drive(file)}"] if self.drive(file) else []), "", "Sharing Status:", f"  Shared: {self.shared(file)}",
        ]
        if sharer := file.get("sharingUser"):
            parts.append(f"  Shared by: {self.person(sharer) or 'Unknown'} ({sharer})")
        if permissions is None:
            parts.append("  Permissions hidden (only users who can share this file can see them)")
        elif permissions:
            parts += [f"  Number of permissions: {len(permissions)}", "  Permissions:", *(f"    - {shown(given)}" for given in permissions)]
        else:
            parts.append("  No additional permissions (private file)")
        parts += ["", "URLs:", f"  View Link: {link(file)}", *([f"  Direct Download Link: {self.download(file)}"] if self.download(file) else []), ""]
        if permissions is None:
            parts.append("❔ Unknown whether this file is shared with 'Anyone with the link' - someone who can share it can check in Drive → Share")
        elif any(given["type"] == "anyone" for given in permissions):
            parts.append("✅ This file is shared with 'Anyone with the link' - it can be inserted into Google Docs")
        else:
            parts += [
                "❌ This file is NOT shared with 'Anyone with the link' - it cannot be inserted into Google Docs",
                "   To fix: Right-click the file in Google Drive → Share → Anyone with the link → Viewer",
            ]
        return "\n".join(parts)

    def shown_parents(self, file: dict) -> list[str]:
        """Its folder, when the account can see that."""
        return [parent for parent in file.get("parents", []) if self.role(self.items[parent])]

    def shared(self, file: dict) -> bool:
        return self.drive(file) is not None or len(self.permissions(file)) > 1

    def download(self, file: dict) -> str | None:
        return None if file["mimeType"].startswith(GOOGLE) else f"https://drive.google.com/uc?id={file['id']}&export=download"

    @tool
    def check_drive_file_public_access(self, user_google_email, file_name, drive_id=None):
        escaped = file_name.replace("\\", "\\\\").replace("'", "\\'")
        files, _ = self.listed(f"name = '{escaped}' and trashed=false", 10, None, drive_id, True, None if drive_id else "user", None)
        if not files:
            return f"No file found with name '{file_name}'"
        parts = []
        if len(files) > 1:
            parts = [f"Found {len(files)} files with name '{file_name}':", *(f"  - {file['name']} (ID: {file['id']})" for file in files), "\nChecking the first file...", ""]
        file = self.resolve(files[0]["id"])
        permissions = self.visible_permissions(file)
        parts += [f"File: {file['name']}", f"ID: {file['id']}", f"Type: {file['mimeType']}", f"Shared: {self.shared(file)}", ""]
        if permissions is None:
            parts += ["❔ PUBLIC ACCESS UNKNOWN - You can't see this file's permissions", "Ask someone who can share it to check Drive → Share → 'Anyone with the link'"]
        elif any(given["type"] == "anyone" for given in permissions):
            parts += ["✅ PUBLIC ACCESS ENABLED - This file can be inserted into Google Docs", f"Use with insert_doc_image_url: https://drive.google.com/uc?export=view&id={file['id']}"]
        else:
            parts += ["❌ NO PUBLIC ACCESS - Cannot insert into Google Docs", "Fix: Drive → Share → 'Anyone with the link' → 'Viewer'"]
        return "\n".join(parts)

    @tool
    def update_drive_file(
        self, user_google_email, file_id, mode, name=None, description=None, mime_type=None, add_parents=None, remove_parents=None, starred=None, trashed=None,
        writers_can_share=None, copy_requires_writer_permission=None, properties=None, content=None, file_path=None, file_url=None, source_format=None,
    ):
        if mode not in ("replace", "append", "prepend"):
            raise Refused(f"Unsupported mode: '{mode}'. Supported: replace, append, prepend.")
        if mode != "replace" and mime_type is not None:
            raise Refused(f"mime_type cannot be set when mode='{mode}'.")
        if mode != "replace" and content is None:
            raise Refused(f"mode='{mode}' requires 'content' (the text to add); other content sources are only supported with mode='replace'.")
        self.no_transfer(file_path=file_path, file_url=file_url)
        file = self.get(file_id)
        fields = {
            "name": name, "description": description, "starred": starred, "trashed": trashed, "writersCanShare": writers_can_share,
            "copyRequiresWriterPermission": copy_requires_writer_permission, "properties": properties,
        }
        moves = [[self.folder(parent.strip())["id"] for parent in (asked or "").split(",") if parent.strip()] for asked in (add_parents, remove_parents)]
        if file["mimeType"] == SHORTCUT:
            local = [key for key, asked in (
                ("name", name is not None), ("description", description is not None), ("add_parents", add_parents), ("remove_parents", remove_parents), ("starred", starred is not None),
                ("trashed", trashed is not None), ("writers_can_share", writers_can_share is not None), ("copy_requires_writer_permission", copy_requires_writer_permission is not None),
                ("properties", properties is not None),
            ) if asked]
            if content is not None and local:
                raise Refused(f"Content and shortcut-local metadata cannot be updated in one call ({', '.join(local)}). Update the shortcut metadata and target content in separate calls.")
            fixed = [key for key in ("writers_can_share", "copy_requires_writer_permission") if key in local]
            if fixed := (["mime_type"] if mime_type is not None and content is None else []) + fixed:
                raise Refused(f"These fields cannot be updated on a Drive shortcut: {', '.join(fixed)}. Pass the target file ID to change target MIME or permission controls.")
            if content is not None:
                file = self.resolve(file_id)
        if file["id"] in self.drives or file["id"] == self.state["root"]:
            self.need(False, file)
        # Starring is the account's own; trashing the owner's (ref-roles); the rest an editor's.
        self.need(trashed is None or self.may(file, "fileOrganizer"), file)
        self.need(all(value is None for key, value in fields.items() if key not in ("starred", "trashed")) and content is None and mime_type is None or self.may(file, "writer"), file)
        self.need(writers_can_share is None or self.may(file, "owner"), file)
        before, kind = copy.deepcopy(file), mime_type or file["mimeType"]
        google = [mime for mime in (kind, file["mimeType"]) if mime.startswith(GOOGLE)]
        if kind != file["mimeType"] and google and not (content is not None and kind in EDITORS and set(google) <= set(EDITORS)):
            # A Google Doc, Sheet or presentation is made by importing content, never by renaming the type.
            raise HttpError(400, "invalid", "Invalid Value", f"files/{file['id']}", "mimeType")
        if content is not None:
            if kind.startswith(GOOGLE) and kind not in EDITORS:
                raise Refused(f"Content replacement is not supported for this Google Apps type ({kind}). Editable Google types: {', '.join(EDITORS)}.")
            if mode != "replace":
                if kind in EDITORS:
                    raise Refused(
                        f"mode='{mode}' is only supported for non-Google files, because a native {kind} would have to be exported and re-imported to splice text in. "
                        "Use insert_doc_elements, modify_doc_text, or find_and_replace_doc to edit a Google Doc in place."
                    )
                if "content" not in file:
                    raise Refused(f"mode='{mode}' requires a UTF-8 text file, but '{file['name']}' ({kind}) could not be decoded as text.")
                head, tail = (file["content"], content) if mode == "append" else (content, file["content"])
                spliced = head + ("\n" if head and not head.endswith("\n") and not tail.startswith("\n") else "") + tail
        if any(moves):
            self.move(file, *moves)
        if properties is not None:
            fields["properties"] = file.get("properties", {}) | properties
        file.update({key: value for key, value in fields.items() if value is not None})
        file["mimeType"] = kind
        if content is not None:
            held = file.get("content", "")
            # A Doc's or a Sheet's comments stay.
            keeps = not isinstance(held, str) and kind == before["mimeType"]
            file["content"] = spliced if mode != "replace" else self.apps[EDITOR_APPS[kind]].replaced(held, content) if keeps else content
            file.pop("size", None)
        if content is not None or name is not None or description is not None or mime_type is not None or properties is not None:
            self.stamp(file)
        if file != before:
            self.bump(file)

        changes = []
        if name is not None and name != before["name"]:
            changes.append(f"Name: '{before['name']}' → '{name}'")
        if description is not None and before.get("description", "") != description:
            changes.append(f"Description: {before.get('description') or '(empty)'} → {description or '(empty)'}")
        if add_parents:
            changes.append(f"Added to folder(s): {add_parents}")
        if remove_parents:
            changes.append(f"Removed from folder(s): {remove_parents}")
        if starred is not None and starred != before.get("starred", False):
            changes.append(f"File {'starred' if starred else 'unstarred'}")
        if trashed is not None and trashed != before.get("trashed", False):
            changes.append(f"File {'moved to trash' if trashed else 'restored from trash'}")
        if writers_can_share is not None and writers_can_share != before.get("writersCanShare", True):
            changes.append(f"Writers {'can' if writers_can_share else 'cannot'} share the file")
        if copy_requires_writer_permission is not None and copy_requires_writer_permission != before.get("copyRequiresWriterPermission", False):
            changes.append(f"Copying {"requires" if copy_requires_writer_permission else "doesn't require"} writer permission")
        if properties:
            changes.append(f"Updated custom properties: {properties}")
        if content is not None:
            done = {"replace": "Replaced content from content", "append": "Appended text", "prepend": "Prepended text"}[mode]
            changes.append(f"{done} ({'converted to' if kind in EDITORS else 'written as'} {kind})")
        said = ["", "Changes applied:", *(f"   • {change}" for change in changes)] if changes else ["   (No changes were made)"]
        return "\n".join([f"✅ Successfully updated file: {file['name']}", f"   File ID: {file['id']}", *said, "", f"View file: {link(file)}"])

    @tool
    def get_drive_shareable_link(self, user_google_email, file_id):
        file = self.resolve(file_id)
        permissions = self.visible_permissions(file)
        return "\n".join([
            f"File: {file['name']}", f"ID: {file['id']}", f"Type: {file['mimeType']}", f"Shared: {self.shared(file)}", "", "Links:", f"  View: {link(file)}",
            *([f"  Download: {self.download(file)}"] if self.download(file) else []), *(["", "Current permissions:", *(f"  - {shown(given)}" for given in permissions)] if permissions else []),
        ])

    @tool
    def manage_drive_access(
        self, user_google_email, file_id, action, share_type, send_notification, move_to_new_owners_root, share_with=None, role=None, permission_id=None, recipients=None,
        email_message=None, expiration_time=None, allow_file_discovery=None, new_owner_email=None,
    ):
        actions = ("grant", "grant_batch", "update", "revoke", "transfer_owner")
        if action not in actions:
            raise Refused(f"Invalid action '{action}'. Must be one of: {', '.join(actions)}")
        if action == "grant":
            self.check_share(role or "reader", share_type)
            if share_type in ("user", "group") and not share_with:
                raise Refused(f"share_with is required for share_type '{share_type}'")
            if share_type == "domain" and not share_with:
                raise Refused("share_with (domain name) is required for share_type 'domain'")
            file = self.resolve(file_id)
            self.check_time(expiration_time)
            given = self.grant(file, share_type, role or "reader", share_with, expiration_time or None, allow_file_discovery)
            return "\n".join([f"Successfully shared '{file['name']}'", "", "Permission created:", f"  - {shown(given | {'inheritedFrom': []})}", "", f"View link: {link(file)}"])
        if action == "grant_batch":
            return self.grant_batch(file_id, recipients)
        if action == "transfer_owner":
            return self.transfer(file_id, new_owner_email, move_to_new_owners_root)
        if not permission_id:
            raise Refused(f"permission_id is required for '{action}' action")
        if action == "revoke":
            file = self.resolve(file_id)
            self.delete_permission(file, permission_id)
            return "\n".join([f"Successfully removed permission from '{file['name']}'", "", f"Permission ID '{permission_id}' has been revoked."])
        if not role and not expiration_time:
            raise Refused("Must provide at least one of: role, expiration_time for 'update' action")
        if role:
            self.check_share(role)
        self.check_time(expiration_time)
        file = self.resolve(file_id)
        given = self.update_permission(file, permission_id, role or self.permission(file, permission_id)["role"], expiration_time or None)
        return "\n".join([f"Successfully updated permission on '{file['name']}'", "", "Updated permission:", f"  - {shown(given | {'inheritedFrom': []})}"])

    def check_share(self, role: str, kind: str = "user") -> None:
        """drive_helpers.validate_share_role and validate_share_type"""
        for name, value, valid in (("role", role, ("commenter", "reader", "writer")), ("share_type", kind, ("anyone", "domain", "group", "user"))):
            if value not in valid:
                raise Refused(f"Invalid {name} '{value}'. Must be one of: {', '.join(valid)}")

    def check_time(self, at: str | None) -> None:
        """drive_helpers.validate_expiration_time, and that it is a date there is."""
        if not at:
            return
        try:
            valid = isinstance(at, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})", at) and instant(at)
        except ValueError:
            valid = None
        if not valid:
            raise Refused(f"Invalid expiration_time '{at}'. Must be RFC 3339 format (e.g., '2025-01-15T00:00:00Z')")

    def grant_batch(self, file_id: str, recipients: list[dict] | None) -> str:
        if not recipients:
            raise Refused("recipients list is required for 'grant_batch' action")
        file, results, shares = self.resolve(file_id), [], 0
        for recipient in recipients:
            kind = recipient.get("share_type", "user")
            to = recipient.get("domain" if kind == "domain" else "email")
            if not to:
                results.append(f"  - Skipped: missing {'domain for domain share' if kind == 'domain' else 'email address'}")
                continue
            try:
                self.check_share(recipient.get("role", "reader"), kind)
                self.check_time(recipient.get("expiration_time"))
                given = self.grant(file, kind, recipient.get("role", "reader"), to, recipient.get("expiration_time") or None)
            except (Refused, HttpError) as error:
                results.append(f"  - {to}: Failed - {error}")
                continue
            results.append(f"  - {shown(given | {'inheritedFrom': []})}")
            shares += 1
        return "\n".join([f"Batch share results for '{file['name']}'", "", f"Summary: {shares} succeeded, {len(results) - shares} failed", "", "Results:", *results, "", f"View link: {link(file)}"])

    def transfer(self, file_id: str, to: str | None, to_root: bool) -> str:
        if not to:
            raise Refused("new_owner_email is required for 'transfer_owner' action")
        file = self.resolve(file_id)
        self.need(self.owner(file) == self.state["user"] and file["id"] != self.state["root"], file)
        if to.lower() in self.groups or to not in self.state["people"]:
            raise HttpError(400, "invalidSharingRequest", 'Bad Request. User message: "ACL change not allowed."', f"files/{file['id']}/permissions")
        previous = self.state["user"]
        if to != previous:
            self.set_direct(file, {"type": "user", "role": "writer", "emailAddress": previous})
            self.set_direct(file, {"type": "user", "role": "owner", "emailAddress": to})
            if to_root:
                file.pop("parents", None)
        moved = [f"File moved to {to}'s My Drive root."] if to_root else []
        return "\n".join([f"Successfully transferred ownership of '{file['name']}'", "", f"New owner: {to}", f"Previous owner(s): {previous}", *moved, "", "Note: Previous owner now has editor access."])

    @tool
    def copy_drive_file(self, user_google_email, file_id, parent_folder_id, copy_comments, new_name=None):
        file, folder = self.resolve(file_id), self.folder(parent_folder_id)
        if file["mimeType"] == FOLDER or self.locked(file):
            raise HttpError(403, "cannotCopyFile", "This file cannot be copied by the user.", f"files/{file['id']}/copy")
        fields = copy.deepcopy({key: file[key] for key in ("content", "size", "description", "properties") if key in file})
        if not isinstance(fields.get("content", ""), str):
            fields["content"] = self.apps[EDITOR_APPS[file["mimeType"]]].copied(fields["content"], copy_comments)
        made = self.create(new_name or f"Copy of {file['name']}", file["mimeType"], folder, **fields)
        return "\n".join([
            f"Successfully copied '{file['name']}'", "", f"Original file ID: {file['id']}", f"New file ID: {made['id']}", f"New file name: {made['name']}", f"File type: {made['mimeType']}",
            f"Location: {parent_folder_id}", "", f"View copied file: {link(made)}",
        ])

    @tool
    def set_drive_file_permissions(self, user_google_email, file_id, link_sharing=None, writers_can_share=None, copy_requires_writer_permission=None):
        if link_sharing is None and writers_can_share is None and copy_requires_writer_permission is None:
            raise Refused("Must provide at least one of: link_sharing, writers_can_share, copy_requires_writer_permission")
        if link_sharing not in (None, "off", "reader", "commenter", "writer"):
            raise Refused(f"Invalid link_sharing '{link_sharing}'. Must be one of: commenter, off, reader, writer")
        file, changes = self.resolve(file_id), []
        # My Drive's root and a shared drive have no such settings.
        plain = file["id"] != self.state["root"] and file["id"] not in self.drives
        self.need(writers_can_share is None or plain and self.may(file, "owner"), file)
        self.need(copy_requires_writer_permission is None or plain and self.may(file, "writer"), file)
        if writers_can_share is not None:
            file["writersCanShare"] = writers_can_share
            changes.append(f"  - Editors sharing: {'allowed' if writers_can_share else 'restricted to owner'}")
        if copy_requires_writer_permission is not None:
            file["copyRequiresWriterPermission"] = copy_requires_writer_permission
            changes.append(f"  - Viewers copy/print/download: {'restricted' if copy_requires_writer_permission else 'allowed'}")
        if link_sharing is not None:
            try:
                changes.append(f"  - Link sharing: {self.share_link(file, link_sharing)}")
            except HttpError as error:
                # The connector's second request: the settings above are saved.
                error.keeps = True
                raise
        return "\n".join([f"Permission settings updated for '{file['name']}'", "", "Changes:", *changes, "", f"View link: {link(file)}"])

    def share_link(self, file: dict, role: str) -> str:
        """The file opened to anyone with the link in the role, or closed with "off"; what that changed."""
        permissions = self.visible_permissions(file)
        self.need(permissions is not None, file)
        anyone = next((given for given in permissions if given["type"] == "anyone"), None)
        if role == "off":
            if anyone:
                self.delete_permission(file, anyone["id"])
            return "disabled (restricted to specific people)" if anyone else "already off (no change)"
        if anyone:
            self.update_permission(file, anyone["id"], role, discovery=False)
            return f"updated to '{role}'"
        self.grant(file, "anyone", role, None)
        return f"enabled as '{role}'"


class Query:
    """A search query of files.list, or of drives.list (guides/ref-search-terms), read into ``matches(file)``."""

    TOKEN = re.compile(rf"\s*({LITERAL}|!=|<=|>=|[=<>(){{}}]|[\w.]+)")
    TIMES = ("modifiedTime", "viewedByMeTime", "createdTime")

    def __init__(self, text: str, drive: Drive, shared_drives: bool = False) -> None:
        self.drive, self.shared_drives, self.tokens, at = drive, shared_drives, [], 0
        # What each fullText looks for.
        self.sought: list[str] = []
        while at < len(text.rstrip()):
            if (found := self.TOKEN.match(text, at)) is None:
                self.wrong()
            self.tokens.append(found[1])
            at = found.end()
        if sum(token.lower() in ("and", "or", "not", "(") for token in self.tokens) > MOST_JOINED:
            raise HttpError(400, "invalid", "The query is too complex. Use fewer terms", "drives" if shared_drives else "files", "q")
        self.matches = self.expression()
        if self.tokens:
            self.wrong()

    def wrong(self):
        raise HttpError(400, "invalid", "Invalid Value", "drives" if self.shared_drives else "files", "q")

    def next(self, *wanted: str) -> str:
        if not self.tokens or wanted and self.tokens[0] not in wanted:
            self.wrong()
        return self.tokens.pop(0)

    def expression(self):
        left = self.term()
        while self.tokens and self.tokens[0].lower() in ("and", "or"):
            joined, one, other = self.next().lower(), left, self.term()
            left = (lambda file, one=one, other=other: one(file) and other(file)) if joined == "and" else (lambda file, one=one, other=other: one(file) or other(file))
        return left

    def term(self):
        token = self.next()
        if token.lower() == "not":
            inner = self.term()
            return lambda file: not inner(file)
        if token == "(":
            inner = self.expression()
            self.next(")")
            return inner
        if token[0] in "'\"":
            self.next("in")
            return self.among(self.text(token), self.next("parents", "owners", "writers", "readers"))
        return self.compared(token)

    def text(self, token: str) -> str:
        if token[0] not in "'\"":
            self.wrong()
        return re.sub(r"\\(.)", r"\1", token[1:-1])

    def among(self, value: str, field: str):
        if self.shared_drives:
            self.wrong()
        if field == "parents":
            folder = self.drive.state["root"] if value == "root" else value
            return lambda file: folder in self.drive.shown_parents(file)
        email = (self.drive.state["user"] if value == "me" else value).lower()
        least = {"owners": "owner", "writers": "writer", "readers": "reader"}[field]
        return lambda file: any("view" not in given and given.get("emailAddress", "").lower() == email and RANK[given["role"]] >= RANK[least] for given in self.drive.permissions(file))

    def compared(self, field: str):
        if self.shared_drives and field not in ("name", "createdTime", "hidden"):
            self.wrong()
        flags = {
            "trashed": self.drive.trashed, "starred": lambda file: file.get("starred", False), "hidden": lambda drive: drive.get("hidden", False),
            "sharedWithMe": lambda file: self.drive.drive(file) is None and self.drive.owner(file) != self.drive.state["user"],
        }
        if field in flags and (field != "hidden" or self.shared_drives):
            if field == "sharedWithMe" and (not self.tokens or self.tokens[0] not in ("=", "!=")):
                return flags[field]
            same, value = self.next("=", "!=") == "=", self.next("true", "false") == "true"
            return lambda file: (flags[field](file) == value) == same
        if field == "properties":
            self.next("has"), self.next("{"), self.next("key"), self.next("=")
            key = self.text(self.next())
            if self.next("and", "}") == "}":
                return lambda file: key in file.get("properties", {})
            self.next("value"), self.next("=")
            value = self.text(self.next())
            self.next("}")
            return lambda file: file.get("properties", {}).get(key) == value
        if field in self.TIMES:
            sign = self.next("<", "<=", "=", "!=", ">", ">=")
            try:
                at = instant(self.text(self.next()))
            except ValueError:
                self.wrong()
            tests = {"<": lambda t: t < at, "<=": lambda t: t <= at, "=": lambda t: t == at, "!=": lambda t: t != at, ">": lambda t: t > at, ">=": lambda t: t >= at}
            return lambda file: field in file and tests[sign](instant(file[field]))
        if field == "fullText":
            self.next("contains")
            return self.full_text(self.text(self.next()))
        if field == "visibility":
            same, value = self.next("=", "!=") == "=", self.text(self.next())
            if value not in ("anyoneCanFind", "anyoneWithLink", "domainCanFind", "domainWithLink", "limited"):
                self.wrong()
            return lambda file: (self.visibility(file) == value) == same
        values = {"name": lambda file: file["name"], "mimeType": lambda file: file["mimeType"], "shortcutDetails.targetId": lambda file: file.get("shortcutDetails", {}).get("targetId")}
        if field not in values:
            self.wrong()
        sign = self.next("=", "!=", *(["contains"] if field != "shortcutDetails.targetId" else []))
        value = self.text(self.next())
        if sign == "contains" and field == "name":
            # Only the start of a word matches: 'Hello', not 'World', finds HelloWorld.
            return lambda file: all(any(word.startswith(start) for word in words(file["name"])) for start in words(value))
        if sign == "contains":
            return lambda file: value in file["mimeType"]
        # Names compare without case, as Drive's search does.
        return lambda file: ((values[field](file) or "").lower() == value.lower()) == (sign == "=")

    def full_text(self, value: str):
        """Any of the whole words, or of the phrases in "double quotes", in the name, the description, the content or the type."""
        self.sought.append(value)
        return lambda file: not terms(value) or hits(value, *self.texts(file)) > 0

    def texts(self, file: dict) -> list[str]:
        kinds = [name for name, mime in FILE_TYPES.items() if mime == file["mimeType"]]
        return [file["name"], file.get("description", ""), self.drive.text(file), *kinds, *(["Google"] if file["mimeType"].startswith(GOOGLE) else [])]

    def score(self, file: dict) -> tuple[int, int]:
        """How many of the words looked for the file has, and how many its name."""
        texts = self.texts(file)
        return sum(hits(value, *texts) for value in self.sought), sum(hits(value, file["name"]) for value in self.sought)

    def visibility(self, file: dict) -> str:
        """The widest the file is open."""
        for kind in ("anyone", "domain"):
            if given := [permission for permission in self.drive.permissions(file) if permission["type"] == kind and "view" not in permission]:
                return kind + ("CanFind" if given[0].get("allowFileDiscovery") else "WithLink")
        return "limited"
