"""The Hugging Face Hub, through the connector its maker offers, the Hugging Face MCP server.

The tools (connector.json) and what they return are those of https://github.com/huggingface/hf-mcp-server at bd80e180,
version 0.5.9 (packages/mcp/src; MIT, see LICENSE): those a signed-in user has, but the ones that run code (hf_jobs,
hf_sandbox, hf_sandbox_exec, hf_sandbox_fs, dynamic_space). The three that read are listed as https://huggingface.co/mcp
lists them. Its rules are kept: the commands and their options, hf:// addresses, the limits, what each command gives.

huggingface.co/docs/hub, read on 2026-12-25:

  * a private repository is not found by anyone else (repositories-settings); in an organization, read lets a member see it,
    and write or admin change it and create others (organizations-security);
  * a pull request is a branch of the repository itself, refs/pr/N, with no fork (repositories-pull-requests-discussions);
  * the tags come from the card, the part of README.md between two lines ---: license, language, task, library, datasets and
    base_model, and arxiv:ID for a paper it links to (model-cards, datasets-cards);
  * a dataset's splits come from the names of its files and folders: train, test, validation and words for them; with none, all is train
    (datasets-file-names-and-splits). The sdk of a Space comes from its card (spaces-config-reference);
  * the files of a gated repository are for those who were given access (models-gated).

What is not here is cut from the copied descriptions and arguments, which are otherwise word for word: papers, buckets, collections,
documentation, pictures (attach), hardware, protected Spaces, and the sorts by upvotes, size, name and 30-day likes. Their hf:// addresses,
branches but main and the pull requests' and older commits are refused by name.

Where they document nothing, or the connector would mislead, the choice made here is this:

  * a search gives the repositories whose name or title has any of the query's words but the smallest, those with the most
    first, then the most trending and the most downloaded; with --sort, only those that have as many as the best. Spaces are
    also searched by description and tags;
  * hf_fs gives the object the connector has as structuredContent, no Markdown, and does not shorten the answers of a call together;
  * the card of a gated repository can be read by all, as its page shows it;
  * the card is read line by line: texts and lists of texts at its first level, and nothing nested. A base_model is a finetune
    unless base_model_relation says otherwise, an adapter with the library peft, and a merge when there are several;
  * a dataset's columns have the types its rows show, and there is no Parquet export. Only .jsonl files are viewed. Private datasets are too;
  * a new repository is public and empty (the Hub adds a .gitattributes, and a README.md to a Space); a Space without an sdk is static;
  * writing what a file holds already makes no commit; a commit can be named as --parent-commit, but not read;
  * a file that is no text is kept as its size and SHA-256.

The data file: ``user``, the account's name; ``orgs``, the role (read, write, admin) in each organization of the user;
and ``models``, ``datasets`` and ``spaces``, each repository by its name, owner/name. A repository has
``files``, by path, each the text or {"size": 4200} for one that is no text, ``created`` and ``modified`` (UTC,
2026-02-02T10:14:09Z), and maybe ``private``, ``likes``, ``trending`` (a score), ``tags`` (those the card does not
give), ``commits`` (oldest first) and ``pull_requests``, each with the files and commits of its own; a model or dataset
``downloads`` (30 days), ``downloads_all_time``, ``gated`` (auto, manual) and ``access`` (the user was given it); a model
``parameters``; a Space ``sdk``, ``stage`` and ``hardware``; a dataset ``viewer``, by config and split the path of
the .jsonl file with its rows, where the files' names do not say it; then files added in the run are not viewed.
"""

import base64
import binascii
import copy
import fnmatch
import hashlib
import json
import re
import urllib.parse
from datetime import datetime

from apps import SMALL, App, ToolError, hits, problem, terms

TEXT, YES, COUNT = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 0}
TIME = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
OID = {"type": "string", "pattern": "^[0-9a-f]{40}$"}


def record(required: dict, **optional: dict) -> dict:
    return {"type": "object", "required": list(required), "additionalProperties": False, "properties": required | optional}


def by_name(value: dict) -> dict:
    return {"type": "object", "additionalProperties": value}


def listed(value: dict) -> dict:
    return {"type": "array", "items": value}


FILES = by_name({"anyOf": [TEXT, record({"size": COUNT}, sha256={"type": "string", "pattern": "^[0-9a-f]{64}$"})]})
COMMITS = listed(record({"oid": OID, "title": TEXT, "author": TEXT, "at": TIME}, description=TEXT))
REPO = {"private": YES, "likes": COUNT, "trending": COUNT, "tags": listed(TEXT), "commits": COMMITS,
        "pull_requests": listed(record({"number": {"type": "integer", "minimum": 1}, "title": TEXT, "author": TEXT, "created": TIME, "files": FILES}, description=TEXT, commits=COMMITS))}
COUNTED = {"downloads": COUNT, "downloads_all_time": COUNT, "gated": {"enum": ["auto", "manual"]}, "access": YES}
MADE = {"files": FILES, "created": TIME, "modified": TIME}
STAGE = {"enum": "NO_APP_FILE CONFIG_ERROR BUILDING BUILD_ERROR APP_STARTING RUNNING RUNNING_BUILDING RUNNING_APP_STARTING RUNTIME_ERROR SLEEPING PAUSED".split()}
SDK = {"enum": ["streamlit", "gradio", "docker", "static"]}
DATA = record({
    "user": TEXT, "orgs": by_name({"enum": ["read", "write", "admin"]}),
    "models": by_name(record(MADE, **REPO, **COUNTED, parameters=COUNT)),
    "datasets": by_name(record(MADE, **REPO, **COUNTED, viewer=by_name(by_name(TEXT)))),
    "spaces": by_name(record(MADE | {"sdk": SDK}, **REPO, stage=STAGE, hardware=TEXT)),
})
KINDS = {"models": "model", "datasets": "dataset", "spaces": "space"}
# The tags the card gives, which the data's own tags may not contradict.
CARD_TAGS = ("license:", "language:", "task_categories:", "arxiv:", "base_model:", "dataset:")
# How a tag of each kind looks, for a search that found nothing.
TAGGED = {
    "models": "a model's task and language are bare, as automatic-speech-recognition, text-classification or es, and others license:mit, dataset:OWNER/NAME or base_model:OWNER/NAME",
    "datasets": "a dataset's are task_categories:text-classification, language:es, license:mit or size_categories:1K<n<10K",
    "spaces": "a Space's are license:mit, its sdk, as gradio, and what its card lists",
}
SPLITS = {"train": {"train", "training"}, "validation": {"validation", "valid", "val", "dev"}, "test": {"test", "testing", "eval", "evaluation"}}
SORTS = {"trending": "trending", "trendingScore": "trending", "downloads": "downloads", "likes": "likes", "createdAt": "created", "lastModified": "modified"}
TYPES = {"file", "dir", "repo"}
ALIASES = {"f": "file", "d": "dir", "model": "repo", "dataset": "repo", "space": "repo"}
# The options of each command, by what they set; the ones in capitals take no value, the ones in WHOLE a whole number.
LIMIT, TYPE = {"-limit": "limit", "--limit": "limit"}, {"-type": "type", "--type": "type", "--entry-type": "type"}
RECURSIVE, WHOLE = dict.fromkeys(("-R", "-r", "--recursive"), "RECURSIVE"), {"limit", "offset", "max_bytes"}
OPTIONS = {
    "ls": {**RECURSIVE, "-lR": "RECURSIVE", "-laR": "RECURSIVE", **dict.fromkeys(("-l", "-a", "-la", "-al", "--long"), "LONG"), "--glob": "glob", "--sort": "sort", **TYPE, **LIMIT},
    "cat": {"-max-bytes": "max_bytes", "--max-bytes": "max_bytes", "-offset": "offset", "--offset": "offset"},
    "stat": {},
    "find": {**RECURSIVE, "-name": "name", "--name": "name", "--glob": "name", "-path": "path", "--path": "path", **TYPE, **LIMIT},
    "search": {"--query": "query", "--sort": "sort", "--tag": "tags", "--filter": "tags", "--kind": "kind", **TYPE, **LIMIT},
    "rm": {"-m": "message", "--message": "message", "--description": "description", "--branch": "branch", "--create-pr": "CREATE_PR", "--parent-commit": "parent"},
}
OPTIONS["put"] = OPTIONS["rm"] | {"--base64": "BASE64"}
RECOVERY = {
    "HF_FS_INVALID_ARGUMENT": "Correct the URI or flags using the operation grammar and route-specific option guidance.",
    "HF_FS_NOT_FOUND": "Use stat to verify the target or ls/find to discover a returned URI before retrying.",
    "HF_FS_NOT_A_DIRECTORY": "Use stat to inspect the target, then run ls or find only on a directory-like scope.",
    "HF_FS_NOT_A_FILE": "Use stat to confirm the target is a file, or ls/find to discover a returned file URI.",
    "HF_FS_UNSUPPORTED_OPERATION": "Follow the supported operation named in the error. Otherwise narrow the URI scope or remove the unsupported option.",
    "HF_FS_ACCESS_DENIED": "For gated repositories, the user must request access on the repository's page and accept its terms.",
    "HF_FS_TEXT_ONLY": "Use stat for metadata or ls on the parent directory. Do not use cat for binary or non-UTF-8 content.",
}
HELP = """# Hugging Face virtual filesystem

- `hf://models`, `hf://datasets`, `hf://spaces`: search them, or `ls hf://models/OWNER`, `ls hf://models/OWNER/NAME`, `cat hf://models/OWNER/NAME/README.md`. `hf://models/OWNER/NAME@REVISION/PATH` is a pull request (`refs/pr/1`).
- `ls hf://models/trending`, `hf://datasets/trending`, `hf://spaces/trending`: at most 20.

Limits: `ls` and `find` give 1,000 entries unless `--limit` says otherwise, at most 10,000; `search` 100, at most 1,000; `cat` 20,000 bytes, at most 80,000: go on with `--offset`.

`--tag` (repeatable, all must match) takes a model's `base_model:OWNER/NAME`, `base_model:finetune:OWNER/NAME`, `text-generation`, `license:mit`, `en`, `dataset:OWNER/NAME`, `arxiv:ID`; a dataset's `task_categories:...`, `language:en`, `license:mit`, `size_categories:...`.

`--glob` and `--path` match the whole path (`**/*.py`), `find --name` a file's name (`*.py`).

Papers, buckets, collections, documentation and pictures are not available here.
"""


class Refused(ToolError):
    """A failure of one operation, with the code hf_fs gives it."""

    def __init__(self, code: str, text: str) -> None:
        super().__init__(text)
        self.code = f"HF_FS_{code}"


def invalid(text: str) -> Refused:
    return Refused("INVALID_ARGUMENT", f"EINVAL: {text}")


def missing(text: str) -> Refused:
    return Refused("NOT_FOUND", f"ENOENT: {text}")


def unsupported(text: str) -> Refused:
    return Refused("UNSUPPORTED_OPERATION", f"ENOTSUP: {text}")


def options(cmd: str, args: list[str]) -> tuple[list[str], dict]:
    """The words of a command and its options."""
    args, words, given, at = args[1:] if args[:1] == [cmd] else args, [], {}, 0
    while at < len(args):
        token, at = args[at], at + 1
        name = OPTIONS[cmd].get(token)
        if name is None:
            if token.startswith("-"):
                raise invalid(f"unexpected argument for {cmd}: {token[:80]}")
            words.append(token)
            continue
        if name in given and name != "tags":
            raise invalid(f"duplicate option for {name.lower()}: {token}")
        if name.isupper():
            given[name] = True
            continue
        if at == len(args):
            raise invalid(f"{token} requires a value")
        value, at = args[at], at + 1
        if name in WHOLE and not re.fullmatch(r"-?[0-9]{1,15}", value):
            raise invalid(f"{token} requires an integer")
        if name in ("message", "description", "branch") and not value.strip():
            raise invalid(f"{token} requires a non-empty value")
        given[name] = int(value) if name in WHOLE else given.get(name, []) + value.split(",") if name == "tags" else value
    if not words:
        raise invalid(f"{cmd} requires an hf:// URI")
    return words, given


def address(uri: str) -> str:
    """The hf:// address that a path (models/OWNER/NAME) or a page of huggingface.co stands for."""
    if re.match(r"(models|datasets|spaces|buckets|collections|papers|docs)(/|\Z)", uri):
        return f"hf://{uri}"
    if not (page := re.match(r"https?://(?:www\.)?huggingface\.co/([^?#]*)\Z", uri, re.S | re.I)):
        return uri
    parts = [part for part in page[1].split("/") if part]
    kind = parts.pop(0) if parts and parts[0] in (*KINDS, "buckets", "collections", "papers", "docs") else "models"
    if len(parts) > 3 and kind in KINDS and parts[2] in ("blob", "resolve", "tree"):
        parts = [parts[0], parts[1] + ("" if parts[3] == "main" else f"@{parts[3]}"), *parts[4:]]
    return "/".join([f"hf://{kind}", *parts])


def split(uri: str) -> list[str]:
    """The parts of an hf:// address, without what % stands for undone."""
    if not uri.startswith("hf://"):
        raise invalid("URI must start with hf://")
    path = uri[5:].strip("/")
    if "//" in path or any(part in (".", "..") or "\\" in part for part in urllib.parse.unquote(path).split("/")):
        raise invalid("URI path must not have empty segments, '.', '..' or '\\'")
    parts = path.split("/") if path else []
    if parts and parts[0] in ("buckets", "collections", "docs", "papers"):
        raise unsupported(f"hf://{parts[0]} is not available here; hf://models, hf://datasets and hf://spaces are")
    if parts and parts[0] not in KINDS and parts != ["README.md"]:
        raise invalid(f"Invalid URI type '{parts[0][:80]}'. Must be one of models, datasets, spaces.")
    return parts


def matches(pattern: str, path: str) -> bool:
    """Whether a glob is a path's: * and ? stay in one folder, ** is any number of folders, {a,b} either."""
    if len(pattern) > 200 or pattern.count("{") > 3:
        raise invalid("a glob has at most 200 characters and three braces")
    if found := re.search(r"\{([^{}]*)\}", pattern):
        return any(matches(pattern[:found.start()] + one + pattern[found.end():], path) for one in dict.fromkeys(found[1].split(",")))
    wanted, parts = pattern.split("/"), path.split("/")
    reached = {0}  # how many of the path's parts the pattern's parts so far can cover
    for one in wanted:
        if one == "**":
            reached = set(range(min(reached), len(parts) + 1)) if reached else set()
        else:
            reached = {at + 1 for at in reached if at < len(parts) and fnmatch.fnmatchcase(parts[at], one)}
    return len(parts) in reached


def size(content: str | dict) -> int:
    return len(content.encode()) if isinstance(content, str) else content["size"]


def card(files: dict) -> dict:
    """What README.md says between its first two lines ---: each name's text or list of texts."""
    readme = files.get("README.md")
    lines = readme.removeprefix("\ufeff").replace("\r\n", "\n").split("\n") if isinstance(readme, str) else []
    ends = [at for at, line in enumerate(lines) if line.rstrip() == "---"][:2]
    if len(ends) < 2 or ends[0]:
        return {}
    found, name = {}, ""

    def plain(text: str) -> str:
        text = text.strip()
        if quoted := re.match(r"\"([^\"]*)\"|'([^']*)'", text):
            return quoted[1] if quoted[1] is not None else quoted[2]
        text = re.split(r"(?:\s|\A)#", text, maxsplit=1)[0].strip()
        return "" if text in ("null", "~") or text[:1] in ("|", ">", "{", "[") else text

    for line in lines[1:ends[1]]:
        if top := re.match(r"([\w-]+):(?:\s+(.*))?\Z", line):
            name, value = top[1], (top[2] or "").strip()
            inside = re.match(r"\[(.*)\]", value)
            found[name] = [one for part in inside[1].split(",") if (one := plain(part))] if inside else plain(value)
        elif (item := re.match(r"\s*-\s+(.*)\Z", line)) and name and not re.match(r"[\w-]+:\s", item[1]) and (value := plain(item[1])):
            found[name] = [*(found[name] if isinstance(found[name], list) else []), value]
    return found


def bad_title(title: str) -> bool:
    """Whether a repository cannot have this name."""
    return len(title) > 96 or bool(re.search(r"\A[-.]|[-.]\Z|--|\.\.|\.git\Z", title))


def viewed(repo: dict) -> dict[tuple[str, str], list[str]]:
    """The files of each config and split of a dataset: those the data names, or else the .jsonl files by the split their path
    has a word for, or, when none has, all as train."""
    if given := {(config, split): [path] for config, splits in repo.get("viewer", {}).items() for split, path in splits.items()}:
        return dict(sorted(given.items()))
    found: dict[tuple[str, str], list[str]] = {}
    paths = sorted(path for path in repo["files"] if path.endswith(".jsonl"))
    for path in paths:
        words = re.split(r"[\W\d_]+", path.lower())
        if split := next((split for split, names in SPLITS.items() if names & set(words)), None):
            found.setdefault(("default", split), []).append(path)
    return dict(sorted(found.items())) or ({("default", "train"): paths} if paths else {})


def many(value: str | list) -> list[str]:
    return value if isinstance(value, list) else [value] if value else []


def tags(kind: str, repo: dict) -> list[str]:
    """A repository's tags: the data's, and those its card gives."""
    says = card(repo["files"])
    found = [*many(says.get("tags", "")), *repo.get("tags", []), *(f"license:{one}" for one in many(says.get("license", "")))]
    if kind == "models":
        found += [*many(says.get("library_name", "")), *many(says.get("pipeline_tag", "")), *many(says.get("language", "")), *(f"dataset:{one}" for one in many(says.get("datasets", "")))]
        based = many(says.get("base_model", ""))
        relation = says.get("base_model_relation") or ("merge" if len(based) > 1 else "adapter" if says.get("library_name") == "peft" else "finetune")
        found += [tag for one in based for tag in (f"base_model:{one}", f"base_model:{relation}:{one}")]
    elif kind == "datasets":
        found += [f"{name}:{one}" for name in ("language", "task_categories", "size_categories") for one in many(says.get(name, ""))]
    else:
        found.append(repo["sdk"])
    readme = repo["files"].get("README.md")
    linked = re.findall(r"(?:arxiv\.org/(?:abs|pdf)|huggingface\.co/papers|hf\.co/papers)/(\d{4}\.\d{4,5})", readme) if isinstance(readme, str) else []
    return list(dict.fromkeys([*found, *(f"arxiv:{one}" for one in linked)]))


def short(text: str, length: int = 240) -> str:
    text = " ".join(text.split())
    return text if len(text) <= length else text[:length - 1].rstrip() + "…"


def rounded(number: int) -> str:
    return f"{number / 1e6:.1f}M" if number >= 1e6 else f"{number / 1e3:.1f}K" if number >= 1e3 else str(number)


def dated(time: str) -> str:
    return f"{int(time[8:10])} {datetime.fromisoformat(time):%b}, {time[:4]}"


def cell(value: object) -> str:
    """A value in a Markdown table."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return re.sub(r"([|*_~`>#])", r"\\\1", text).replace("\n", " ")


def feature(values: list) -> object:
    """The type of a dataset's column, or of what is in it, by its values."""
    values = [value for value in values if value is not None]
    if values and all(isinstance(value, dict) for value in values):
        return {name: feature([value.get(name) for value in values]) for name in dict.fromkeys(name for value in values for name in value)}
    if values and all(isinstance(value, list) for value in values):
        return {"feature": feature([one for value in values for one in value]), "_type": "List"}
    kinds = {type(value) for value in values}
    names = {frozenset(): "null", frozenset({bool}): "bool", frozenset({int}): "int64", frozenset({float}): "float64", frozenset({int, float}): "float64"}
    return {"dtype": names.get(frozenset(kinds), "string"), "_type": "Value"}


class HuggingFace(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today}T00:00:00Z"
        roles = {self.state["user"]: "admin", **self.state["orgs"]}
        self.roles = {name.lower(): role for name, role in roles.items()}
        if len(self.roles) != len(self.state["orgs"]) + 1 or not all(re.fullmatch(r"[\w.-]+", name, re.ASCII) for name in roles):
            raise ValueError("user and orgs: a name is there twice, or has other characters than letters, digits, - _ and .")
        self.names = {kind: {name.lower(): name for name in self.state[kind]} for kind in KINDS}
        for kind in KINDS:
            if len(self.names[kind]) != len(self.state[kind]):
                raise ValueError(f"{kind}: two names differ only in case")
            for name, repo in self.state[kind].items():
                self.check_repo(kind, name, repo)

    def check_repo(self, kind: str, name: str, repo: dict) -> None:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name, re.ASCII) or bad_title(name.split("/")[1]):
            raise ValueError(f"{kind}: {name!r} is not owner/name, or not a name the Hub takes")
        if any(not config or not split or not path.endswith(".jsonl") or path not in repo["files"] for config, splits in repo.get("viewer", {}).items() for split, path in splits.items()):
            raise ValueError(f"{name}: viewer needs names and a .jsonl file of the dataset for each split")
        if kind == "spaces" and (sdk := card(repo["files"]).get("sdk")) in SDK["enum"] and sdk != repo["sdk"]:
            raise ValueError(f"{name}: the sdk is {repo['sdk']}, and its card says {sdk}")
        if repo.get("private") and name.split("/")[0].lower() not in self.roles:
            raise ValueError(f"{name}: a private repository of somebody else is not seen by the user, and does not belong in the data")
        if "access" in repo and "gated" not in repo or repo.get("downloads_all_time", 10**30) < repo.get("downloads", 0):
            raise ValueError(f"{name}: access is only for a gated repository, and downloads_all_time counts the downloads too")
        if any(not tag or tag.startswith(CARD_TAGS) for tag in repo.get("tags", [])):
            raise ValueError(f"{name}: license, language, task_categories, arxiv, base_model and dataset tags come from the card in its README.md")
        pulls = repo.get("pull_requests", [])
        if len({pull["number"] for pull in pulls}) != len(pulls):
            raise ValueError(f"{name}: two pull requests have one number")
        times = [repo["created"], repo["modified"], self.now]
        for tree in (repo, *pulls):
            for path in tree["files"]:
                self.check_path(path, tree["files"], ValueError)
            made = [commit["at"] for commit in tree.get("commits", [])]
            if len({commit["oid"] for commit in tree.get("commits", [])}) != len(made) or made and (made[0] < repo["created"] or tree is repo and made[-1] > repo["modified"]):
                raise ValueError(f"{name}: two commits have one oid, or one is not between created and modified")
            if made != sorted(made) or any(time > self.now for time in (*made, tree.get("created", self.now))):
                raise ValueError(f"{name}: the commits must follow one another, and nothing is after the start of the run's date")
            times += [self.now, *made]
        if times[:3] != sorted(times[:3]):
            raise ValueError(f"{name}: created, modified and the start of the run's date must follow one another")
        for time in times:
            datetime.fromisoformat(time)  # a ValueError for a day that is not there

    @staticmethod
    def check_path(path: str, files: dict, error: type[Exception]) -> None:
        """An error for a path no file can have beside the others."""
        parts = path.split("/")
        if not all(parts) or {".", "..", ".git"} & set(parts) or "\\" in path or re.search(r"[\x00-\x1f\x7f]", path) or len(path.encode()) > 1000:
            raise error(f"{path[:80]!r} cannot be a file's path")
        if over := next((above for at in range(1, len(parts)) if (above := "/".join(parts[:at])) in files), None):
            raise error(f"{path}: {over} is a file, not a folder")
        if path not in files and any(other.startswith(f"{path}/") for other in files):
            raise error(f"{path} is a folder, not a file")

    # Repositories.

    def repo(self, kind: str, name: str) -> tuple[str, dict]:
        """A repository's name as it is written, and itself."""
        if name.lower() not in self.names[kind]:
            raise missing(f"there is no {KINDS[kind]} {name[:200]}, or it is private; search hf://{kind} for its name")
        name = self.names[kind][name.lower()]
        return name, self.state[kind][name]

    def role(self, name: str) -> str | None:
        return self.roles.get(name.split("/")[0].lower())

    def place(self, uri: str) -> tuple[str, str, str, str]:
        """The kind, name, revision and path of what an address names; a name without / is an owner, and maybe none."""
        kind, *parts = split(uri)
        revision = ""
        if len(parts) > 1 and "@" in parts[1]:
            parts[1], revision = parts[1].split("@", 1)
            if revision == "refs" and len(parts) > 3 and parts[2] == "pr":
                revision, parts[2:4] = f"refs/pr/{parts[3]}", []
            if not revision or revision == "refs":
                raise invalid("a revision after '@' is main or refs/pr/N")
        parts = [urllib.parse.unquote(part) for part in parts]
        if any(not re.fullmatch(r"[\w.-]+", part, re.ASCII) for part in parts[:2]):
            raise invalid(f"Invalid owner or repository name in {uri[:200]}")
        return kind, "/".join(parts[:2]), urllib.parse.unquote(revision), "/".join(parts[2:])

    @staticmethod
    def tree(repo: dict, revision: str) -> dict:
        """What holds the files of a revision: the repository itself for main, or a pull request."""
        if revision in ("", "main", "refs/heads/main"):
            return repo
        for pull in repo.get("pull_requests", []):
            if revision == f"refs/pr/{pull['number']}":
                return pull
        raise missing(f"Invalid rev id: {revision[:200]}. Here a revision is main or refs/pr/N, the pull request N")

    def described(self, kind: str, name: str) -> dict:
        """A repository as a list shows it."""
        repo = self.state[kind][name]
        says, shown = card(repo["files"]), {"type": "repo", "path": name, "uri": f"hf://{kind}/{name}", "repo_type": KINDS[kind], "private": repo.get("private", False)}
        if kind == "spaces":
            texts = {"title": says.get("title"), "description": short(" ".join(many(says.get("short_description", ""))))}
            shown |= {"likes": repo.get("likes", 0), "tags": tags(kind, repo), "sdk": repo["sdk"], **{key: text for key, text in texts.items() if text and isinstance(text, str)}}
        else:
            task = says.get("pipeline_tag") if kind == "models" else None
            shown |= {"gated": repo.get("gated", False), "likes": repo.get("likes", 0), "downloads": repo.get("downloads", 0), **({"task": task} if task and isinstance(task, str) else {})}
        return shown | {"updated_at": repo["modified"].replace("Z", ".000Z")}

    def ordered(self, kind: str, names: list[str], sort: str | None, default: str) -> list[str]:
        if sort is not None and sort not in SORTS:
            raise unsupported(f"--sort {sort[:40]} is not available here; {', '.join(SORTS)} are")
        by, repos = SORTS[sort or default], self.state[kind]
        return sorted(sorted(names, key=lambda name: (-repos[name].get("trending", 0), -repos[name].get("downloads", 0), name)), key=lambda name: repos[name].get(by, 0), reverse=True)

    @staticmethod
    def found(query: str, texts: dict[str, list[str]], best: bool) -> list[str]:
        """The keys whose texts have a word of the query, the most words first; ``best``: only those with as many as the first."""
        if len(query) > 1000:
            raise invalid("the query has more than 1,000 characters; search for a few words")
        query = " ".join(dict.fromkeys([term for term in terms(query) if term.lower() not in SMALL] or terms(query)))
        for start in (False, True, None):  # whole words, or else the beginnings of words, or else letters anywhere: llama3 is in Llama-3.1
            if start is None:
                asked = [bare for term in terms(query) if len(bare := re.sub(r"[\W_]", "", term.lower())) > 2]
                scores = {key: sum(any(term in re.sub(r"[\W_]", "", one.lower()) for one in said) for term in asked) for key, said in texts.items()}
            else:
                scores = {key: hits(query, *said, start=start) for key, said in texts.items()}
            if top := max(scores.values(), default=0):
                return sorted((key for key in texts if scores[key] >= (top if best else 1)), key=lambda key: -scores[key])
        return []

    # hf_fs, by command. Each gives what the connector does for one operation.

    def hf_fs(self, operations: list) -> dict:
        results = []
        for index, operation in enumerate(operations):
            try:
                results.append({"index": index, "status": "success", "result": self.operate(**operation)})
            except Refused as error:
                results.append({"index": index, "status": "error", "error": {"code": error.code, "message": str(error), "recovery": RECOVERY[error.code], "retryable": False}})
        if all(result["status"] == "error" for result in results):
            raise ToolError("\n\n---\n\n".join(f"## Operation {result['index'] + 1}\n\n[{result['error']['code']}] {result['error']['message']}\nRecovery: {result['error']['recovery']}" for result in results))
        return {"results": results}

    def operate(self, cmd: str, args: list[str]) -> dict:
        words, given = options(cmd, args)
        uri = address(words[0])
        if cmd in ("cat", "stat") and len(words) == 2:
            uri = f"{uri.rstrip('/')}/{words.pop().lstrip('/')}"
        if cmd == "search" and words[1:]:
            if "query" in given:
                raise invalid("duplicate option for query: --query")
            given["query"] = " ".join(words[1:])
        elif words[1:]:
            raise invalid(f"unexpected argument for {cmd}: {words[1][:80]}")
        kind = given["type"] = ALIASES.get(given.get("type"), given.get("type"))
        if kind is not None and kind not in TYPES:
            raise invalid(f"invalid entry type: {kind[:40]}. Use --type file for files.")
        most = 1000 if cmd == "search" else 10_000
        if not 1 <= given.get("limit", 1) <= most:
            raise invalid(f"limit must be between 1 and {most} for this command")
        if given.get("offset", 0) < 0 or not 0 <= given.get("max_bytes", 0) <= 80_000:
            raise invalid("offset must be non-negative, and max_bytes between 0 and 80000")
        parts = split(uri)
        uri = "/".join(["hf:/", *parts]) if parts else "hf://"
        return getattr(self, f"do_{cmd}")(uri, parts, given)

    @staticmethod
    def entries(cmd: str, uri: str, entries: list[dict], given: dict, default: int = 1000, more: str = "Rerun with a larger --limit, up to 10000.") -> dict:
        kept = [entry for entry in entries if given.get("type") in (None, entry["type"])]
        limit = given.get("limit", default)
        shown = {"uri": uri, "op": cmd, "entries": kept[:limit]}
        return shown | ({"truncated": True, "truncation_reason": "limit", "truncation_message": f"Showing {limit} of {len(kept)} entries. {more}"} if len(kept) > limit else {})

    @staticmethod
    def text(uri: str, path: str, content: str, given: dict, **more: str) -> dict:
        """The part of a text that was asked for, by bytes, no letter cut in two."""
        data, start = content.encode(), given.get("offset", 0)
        end = min(start + (given.get("max_bytes", 20_000) or 80_000), len(data))
        while 0 < start < len(data) and data[start] & 0xC0 == 0x80:
            start -= 1
        while end < len(data) and data[end] & 0xC0 == 0x80:
            end += 1
        part = data[start:end]
        rest = {"truncation_reason": "max_bytes", "next_offset": end} if end < len(data) else {}
        return {"uri": uri, "op": "cat", "path": path, "content": part.decode(), **more, "bytes": len(part), "truncated": bool(rest), **rest}

    def do_ls(self, uri: str, parts: list[str], given: dict) -> dict:
        glob, sort = given.get("glob"), given.get("sort")
        if not parts:
            found = [{"type": "file", "path": "README.md", "name": "README.md", "uri": "hf://README.md", "content_type": "text/markdown"}]
            found += [{"type": "dir", "path": name, "name": name, "uri": f"hf://{name}"} for name in KINDS]
            return self.entries("ls", uri, [entry for entry in found if not glob or matches(glob, entry["path"])], given)
        if parts[0] == "README.md":
            raise Refused("NOT_A_DIRECTORY", "ENOTDIR: not a directory")
        if parts[1:] == ["trending"] or len(parts) == 1 and sort == "trending":
            if sort not in (None, "trending", "trendingScore") or given.get("limit", 20) > 20 or glob or "RECURSIVE" in given:
                raise invalid(f"hf://{parts[0]}/trending takes --limit, from 1 to 20, and no other sort, glob or --recursive")
            names = [name for name in self.ordered(parts[0], list(self.state[parts[0]]), "trending", "trending") if self.state[parts[0]][name].get("trending")]
            found = [self.described(parts[0], name) | {"trending_score": self.state[parts[0]][name]["trending"]} for name in names[:given.get("limit", 20)]]
            return self.entries("ls", f"hf://{parts[0]}/trending", found, given)
        kind, name, revision, path = self.place(uri)
        if not name:
            raise unsupported(f"hf://{kind} is too large to list; use search hf://{kind} QUERY, ls hf://{kind}/trending or ls hf://{kind}/OWNER")
        if "/" not in name:
            names = self.ordered(kind, self.owned(kind, name), sort, "lastModified")
            found = [self.described(kind, one) for one in names if not glob or matches(glob, one.split("/")[1])]
            return self.entries("ls", uri, found, given)
        if sort:
            raise invalid(f"sort is not supported for repository file listings: {uri}")
        return self.entries("ls", uri, self.children(kind, name, revision, path, "RECURSIVE" in given, lambda one: not glob or matches(glob, one)), given)

    def owned(self, kind: str, owner: str) -> list[str]:
        names = [name for name in self.state[kind] if name.split("/")[0].lower() == owner.lower()]
        others = {name.split("/")[0].lower() for every in self.names.values() for name in every}
        if not names and owner.lower() not in others | set(self.roles):
            raise missing(f"there is no user or organization {owner[:100]} here; search hf://{kind} QUERY finds repositories by their names")
        return names

    def children(self, kind: str, name: str, revision: str, path: str, deep: bool, fits: object) -> list[dict]:
        """What is in a folder of a repository, folders first; ``deep``: also what is in its folders."""
        files = self.tree(self.repo(kind, name)[1], revision)["files"]
        if path in files:
            raise Refused("NOT_A_DIRECTORY", f"ENOTDIR: {path} is a file; cat reads it")
        inside = {file.removeprefix(f"{path}/" if path else ""): file for file in files if not path or file.startswith(f"{path}/")}
        if path and not inside:
            raise missing(f"no such folder: {path[:200]}")
        folders = sorted({"/".join(file.split("/")[:at]) for file in inside for at in range(1, file.count("/") + 1)})
        found = [{"type": "dir", "path": f"{path}/{folder}" if path else folder} for folder in folders if (deep or "/" not in folder) and fits(folder)]
        return found + [self.file(files, inside[file]) for file in sorted(inside) if (deep or "/" not in file) and fits(file)]

    @staticmethod
    def file(files: dict, path: str) -> dict:
        return {"type": "file", "path": path, "size": size(files[path]), **({} if isinstance(files[path], str) else {"lfs": True})}

    def do_find(self, uri: str, parts: list[str], given: dict) -> dict:
        if not parts or parts == ["README.md"] or len(parts) == 1 or parts[1] == "trending":
            raise unsupported("find needs an owner or a repository, such as hf://models/OWNER/NAME; use search hf://models QUERY to discover repositories")
        kind, name, revision, path = self.place(uri)

        def fits(one: str) -> bool:
            return ("name" not in given or matches(given["name"], one.split("/")[-1])) and ("path" not in given or matches(given["path"], one))

        if "/" not in name:
            found = [self.described(kind, one) for one in self.ordered(kind, self.owned(kind, name), None, "lastModified") if fits(one.split("/")[1])]
        elif path in (files := self.tree(self.repo(kind, name)[1], revision)["files"]):
            found = [self.file(files, path)] if fits(path.split("/")[-1]) else []
        else:
            found = self.children(kind, name, revision, path, True, fits)
        return self.entries("find", uri, found, given)

    def do_search(self, uri: str, parts: list[str], given: dict) -> dict:
        if not parts or parts == ["README.md"] or parts[1:] == ["trending"]:
            raise unsupported("search requires hf://models, hf://datasets or hf://spaces, each maybe with /OWNER")
        kind, owner, _, path = self.place(uri)
        if "/" in owner or path:
            raise unsupported("search is supported on discovery roots or owner namespaces, not repository scopes; use find for file discovery by name/path (not file contents) or cat for a known text file")
        query, wanted = given.get("query", "").strip(), [tag.strip() for tag in given.get("tags", [])]
        if any(not tag or tag.lower().startswith("or:") for tag in wanted) or len(wanted) > 20:
            raise invalid("--tag takes one exact tag, not or: expressions; repeat it, at most 20 times, to require several")
        if "kind" in given:
            if kind != "spaces" or given["kind"] != "mcp":
                raise invalid("--kind is supported only with search hf://spaces[/OWNER], and its only value is mcp")
            wanted.append("mcp-server")
        names = [name for name in (self.owned(kind, owner) if owner else self.state[kind]) if not wanted or set(wanted) <= set(tags(kind, self.state[kind][name]))]
        names = self.ordered(kind, names, given.get("sort"), "trending")
        if query:
            fitting = self.found(query, {name: self.said(kind, name) for name in names}, "sort" in given)
            names = [name for name in names if name in set(fitting)] if "sort" in given else fitting
        result = self.entries("search", uri, [self.described(kind, name) for name in names], given, 100, "Rerun with a larger --limit, up to 1000, or a narrower QUERY.")
        if not names and (query or wanted):
            result["warnings"] = [f"No repository matched{' both QUERY and --tag' if query and wanted else ''}. QUERY is looked for in repository names and titles, not in cards; for a task, language or license use --tag alone. A tag must match exactly: {TAGGED[kind]}."]
        return result

    def said(self, kind: str, name: str) -> list[str]:
        """What a repository is searched by."""
        repo = self.state[kind][name]
        says = card(repo["files"])
        texts = [name, *many(says.get("title" if kind == "spaces" else "pretty_name", ""))]
        return texts + ([*many(says.get("short_description", "")), *tags(kind, repo)] if kind == "spaces" else [])

    def do_stat(self, uri: str, parts: list[str], given: dict) -> dict:
        shown = {"uri": uri, "op": "stat", "exists": True}
        if parts == ["README.md"]:
            return shown | {"type": "file", "path": "README.md", "content_type": "text/markdown", "size": size(HELP)}
        if len(parts) < 2 or parts[1:] == ["trending"]:
            return shown | {"type": "dir", "path": "".join(parts[1:])}
        kind, name, revision, path = self.place(uri)
        try:
            if "/" not in name:
                self.owned(kind, name)
                return shown | {"type": "namespace", "path": "", "namespace": name}
            files = self.tree(self.repo(kind, name)[1], revision)["files"]
            if path in files:
                return shown | self.file(files, path)
            if path:
                self.children(kind, name, revision, path, False, bool)
            return shown | {"type": "dir" if path else "repo", "path": path}
        except Refused as error:
            if error.code != "HF_FS_NOT_FOUND":
                raise
            return shown | {"exists": False, "type": "missing", "path": path}

    def do_cat(self, uri: str, parts: list[str], given: dict) -> dict:
        if parts == ["README.md"]:
            return self.text(uri, "README.md", HELP, given, content_type="text/markdown")
        kind, name, revision, path = self.place(uri) if parts else ("", "", "", "")
        if not path:
            raise Refused("NOT_A_FILE", "cat requires a URI that points to a file path.")
        name, repo = self.repo(kind, name)
        files = self.tree(repo, revision)["files"]
        if path not in files:
            if any(file.startswith(f"{path}/") for file in files):
                raise Refused("NOT_A_FILE", f"cat requires a file path, got dir: {path}")
            raise missing(f"File does not exist: {path[:200]}")
        if path != "README.md":
            self.open(kind, name, repo)
        if not isinstance(files[path], str):
            raise Refused("TEXT_ONLY", f"Refusing to read {path}: it is not a text file.")
        return self.text(uri, path, files[path], given)

    def open(self, kind: str, name: str, repo: dict) -> None:
        """An error for a gated repository the user was not given access to."""
        if "gated" in repo and not repo.get("access") and not self.role(name):
            page = f"https://huggingface.co/{'' if kind == 'models' else kind + '/'}{name}"
            raise Refused("ACCESS_DENIED", f"EACCES: {name} is gated, and the user has no access to its files. Only the user can ask for it, at {page}")

    # What the other tools show.

    def hf_whoami(self) -> dict:
        def account(name: str) -> dict:
            return {"id": hashlib.sha256(name.encode()).hexdigest()[:24], "name": name, "url": f"https://huggingface.co/{name}"}

        orgs = [{**account(name), "display_name": name, "role": role} for name, role in self.state["orgs"].items()]
        return {"status": "authenticated", "account": {**account(self.state["user"]), "type": "user"}, "organizations": orgs, "credential": {"type": "personal_access_token", "role": "write"}}

    def hub_repo_details(self, repo_ids: list, repo_type: str = "", operations: list | None = None, config: str = "", split: str = "", offset: int = 0, limit: int = 5) -> str:
        operations = list(dict.fromkeys(operations or ["overview"]))
        viewing = operations != ["overview"]
        parts = []
        for name in repo_ids:
            kinds = [kind for kind in KINDS if repo_type in ("", KINDS[kind]) and name.lower() in self.names[kind]]
            if viewing and repo_type in ("model", "space"):
                parts.append(f"# {name}\n\nRequested dataset operation(s) `{', '.join(one for one in operations if one != 'overview')}`, but this repo was requested as a {repo_type}. Dataset Viewer operations only apply to dataset repos.")
                continue
            kinds = [kind for kind in kinds if kind == "datasets" or not viewing]
            if not kinds:
                what = "Dataset" if viewing else repo_type.capitalize()
                parts.append(f"# {name}\n\n- Error: " + (f"{what} '{name}' not found. Please check the {what.lower()} ID." if what else f"Could not find repo '{name}' as model, dataset, or space.") + " An ID is owner/name; hf_fs search finds it.")
                continue
            sections = []
            for kind in kinds:
                name, repo = self.repo(kind, name)
                shown = [self.overview(kind, name, repo)] if "overview" in operations else []
                shown += [self.structure(name, repo, config, split)] if "dataset_structure" in operations else []
                shown += [self.preview(name, repo, config, split, offset, min(max(limit, 1), 100))] if "dataset_preview" in operations else []
                sections.append(("" if repo_type or viewing else f"**Type: {KINDS[kind].capitalize()}**\n\n") + "\n\n".join(shown))
            parts.append("\n\n---\n\n".join(sections))
        return "\n\n---\n\n".join(parts)

    def overview(self, kind: str, name: str, repo: dict) -> str:
        says, lines = card(repo["files"]), [f"# {name}", "", "## Overview", f"- **Author:** {name.split('/')[0]}"]
        status, page = [text for key, text in (("gated", "🔒 Gated"), ("private", "🔐 Private")) if repo.get(key)], f"https://hf.co/{'' if kind == 'models' else kind + '/'}{name}"
        if kind == "spaces":
            lines += ["- **Visibility:** Private/Protected"] * bool(repo.get("private")) + [f"- **SDK:** {repo['sdk']}"]
            lines += [f"- **{label}:** {repo[key]}" for label, key in (("Runtime Stage", "stage"), ("Hardware", "hardware")) if key in repo]
            lines += [f"- **Likes:** {repo.get('likes', 0)}", f"- **Updated:** {dated(repo['modified'])}", f"- **Tags:** {', '.join(tags(kind, repo))}"]
            return "\n".join([*lines, "", f"**Link:** [{page}]({page})"])
        if kind == "models":
            lines += [f"- **{label}:** {', '.join(many(says[key]))}" for label, key in (("Task", "pipeline_tag"), ("Library", "library_name")) if says.get(key)]
        stats = [f"**{label}:** {shown}" for label, shown in (("Downloads", rounded(repo.get("downloads_all_time", 0))), ("Likes", str(repo.get("likes", 0)))) if shown != "0"]
        lines += [f"- {' | '.join(stats)}"] * bool(stats) + [f"- **Updated:** {dated(repo['modified'])}"] + [f"- **Status:** {' | '.join(status)}"] * bool(status) + [""]
        if "parameters" in repo:
            lines += ["## Technical Details", f"- **Parameters:** {rounded(repo['parameters'])}", ""]
        if found := tags(kind, repo):
            lines += ["## Tags", " ".join(f"`{tag}`" for tag in found), ""]
        labels = {"language": "Language", "license": "License", **({"datasets": "Datasets"} if kind == "models" else {"task_categories": "Task Categories", "size_categories": "Size Categories"})}
        if facts := [f"- **{label}:** {', '.join(many(says[key]))}" for key, label in labels.items() if says.get(key)]:
            lines += ["## Metadata", *facts, ""]
        lines.append(f"**Link:** [{page}]({page})")
        if kind == "datasets":
            lines += ["", "## Available deeper inspections", "Call `hub_repo_details` with:", '- `operations: ["dataset_structure"]` for configs, splits, sizes, parquet exports, and schema.', '- `operations: ["dataset_preview"]` with `config` and `split` for sample rows.']
        return "\n".join(lines)

    @staticmethod
    def rows(repo: dict, paths: list[str]) -> tuple[list[dict], dict] | None:
        """The rows in these files and the types of their columns; None when they cannot be read as rows."""
        try:
            rows = [json.loads(line) for path in paths for line in repo["files"][path].split("\n") if line.strip()]
            return (rows, feature(rows) if rows else {}) if all(isinstance(row, dict) for row in rows) else None
        except (AttributeError, ValueError, RecursionError):
            return None

    def splits(self, name: str, repo: dict) -> dict[tuple[str, str], list[str]] | str:
        """The configs and splits of a dataset with their files, or why there are none."""
        try:
            self.open("datasets", name, repo)
        except Refused as error:
            return str(error)
        return viewed(repo) or "it shows .jsonl files here, and this dataset has none. hf_fs lists and reads its files."

    @staticmethod
    def columns(types: dict) -> list[str]:
        return ["| # | Column | Type |", "|---:|---|---|", *(f"| {at} | {cell(name)} | {cell(kind)} |" for at, (name, kind) in enumerate(types.items(), 1)), ""]

    def structure(self, name: str, repo: dict, config: str, split: str) -> str:
        splits, lines = self.splits(name, repo), ["## Dataset Structure", ""]
        if isinstance(splits, str):
            return "\n".join([*lines, f"> Could not fetch splits from Dataset Viewer: {splits}"])
        lines += ["### Configs and Splits", "| Config | Split | Rows | Estimated Rows | Columns | Parquet Size |", "|---|---|---:|---:|---:|---:|"]
        read = {one: self.rows(repo, paths) for one, paths in splits.items()}
        for one, found in read.items():
            lines.append(f"| {cell(one[0])} | {cell(one[1])} | {rounded(len(found[0])) if found else '—'} | — | {len(found[1]) if found else '—'} | — |")
        lines += ["", f"Total rows: {rounded(sum(len(found[0]) for found in read.values() if found))}.", "", "### Parquet Exports", "", "> No parquet export files were listed.", "", "### Schema Preview", ""]
        target = (config, split) if config and split else next(iter(splits))
        if not read.get(target):
            return "\n".join([*lines, f"> Could not fetch rows of `{target[0]}/{target[1]}` from Dataset Viewer: there is no such split, or its file is not one JSON object a line"])
        return "\n".join([*lines, f"Using `{target[0]}/{target[1]}`.", "", *self.columns(read[target][1])]).rstrip()

    def preview(self, name: str, repo: dict, config: str, split: str, offset: int, limit: int) -> str:
        splits, lines = self.splits(name, repo), ["## Dataset Preview", ""]
        if isinstance(splits, str):
            return "\n".join([*lines, f"- Error: Could not fetch splits from Dataset Viewer: {splits}"])
        fitting = [one for one in splits if config in ("", one[0]) and split in ("", one[1])]
        if len(fitting) != 1 or len(splits) > 1 and not (config and split):
            why = f"Config/split `{config}` / `{split}` was not found." if not fitting else "`dataset_preview` requires `config` and `split` because this dataset has multiple choices."
            return "\n".join([*lines, why, "", "Available options:", *(f"- `{one}` / `{other}`" for one, other in list(splits)[:50])])
        [(config, split)] = fitting
        if not (found := self.rows(repo, splits[config, split])):
            return "\n".join([*lines, f"> Could not fetch rows from Dataset Viewer: the file of `{config}/{split}` is not one JSON object a line. Read it with hf_fs"])
        rows, types = found
        part, shown = rows[offset:offset + limit], list(types)[:30]
        lines += [f"- Dataset: `{name}`", f"- Config: `{config}`", f"- Split: `{split}`", f"- Rows: `{offset}-{offset + max(len(part) - 1, 0)}`", f"- Requested limit: `{limit}`", f"- Total rows: `{rounded(len(rows))}`", ""]
        lines += ["### Features", "", *self.columns(types), "### Rows", ""]
        if not part:
            return "\n".join([*lines, "No rows returned."])
        lines += [f"| # | {' | '.join(map(cell, shown))} |", f"|---:|{'|'.join('---' for _ in shown)}|"]
        room = 66_000
        for at, row in enumerate(part, offset):
            line = f"| {at} | {' | '.join(cell(row.get(column)) for column in shown)} |"
            room -= len(line) + 1
            if room < 0:
                lines += [f"{line[:max(room + len(line), 0)]}… |"] * (at == offset)
                lines += ["", f"Row preview output was truncated after approximately 66,000 characters, before the end of row {at}. Use a lower `limit` or a later `offset` to inspect more."]
                break
            lines.append(line)
        if len(types) > 30:
            lines += ["", f"Showing first 30 columns; omitted {len(types) - 30} wider columns."]
        return "\n".join(lines)

    # Changes.

    def owns(self, name: str) -> None:
        """An error unless the user may change the owner's repositories."""
        owner = name.split("/")[0]
        if self.role(owner) not in ("write", "admin"):
            raise ToolError(f"403 Forbidden: {self.state['user']} has no write access to {owner}. hf_whoami shows the user's organizations; hf_fs_write --create-pr proposes a change to an existing repository")

    @staticmethod
    def page(kind: str, name: str) -> str:
        return f"https://huggingface.co/{'' if kind == 'models' else kind + '/'}{name}"

    def create_repo(self, uri: str, source_uri: str = "", visibility: str = "", private: bool | None = None, sdk: str = "") -> dict:
        def named(given: str, field: str) -> tuple[str, str]:
            kind, name, revision, path = self.place(given) if (parts := split(given)) and parts[0] in KINDS else ("", "", "", "")
            if "/" not in name or revision or path:
                raise ToolError(f"{field} must point to a repository, as hf://models|datasets|spaces/OWNER/NAME, without a revision or a file path.")
            return kind, name

        kind, name = named(uri, "uri")
        if sdk and kind != "spaces":
            raise ToolError("sdk is only valid for Space repositories.")
        if visibility and private is not None:
            raise ToolError("Set either visibility or private, not both.")
        self.owns(name)
        owner, title = name.split("/")
        owner = next(one for one in (self.state["user"], *self.state["orgs"]) if one.lower() == owner.lower())
        name = f"{owner}/{title}"
        if bad_title(title):
            raise ToolError("400 Bad Request: a repository's name has at most 96 characters, does not start or end with - or ., has no -- or .., and does not end with .git")
        if name.lower() in self.names[kind]:
            raise ToolError(f"409 Conflict: You already created this {KINDS[kind]} repo: {self.names[kind][name.lower()]}")
        hidden = private if private is not None else visibility == "private" if visibility else None
        repo = {"files": {}, "created": self.now, "modified": self.now, **({"sdk": sdk or "static"} if kind == "spaces" else {})}
        result = {"action": "created", "uri": uri, "url": self.page(kind, name), "repo": name, "repo_type": KINDS[kind], **({"sdk": sdk} if sdk else {})}
        if source_uri:
            origin, source = named(source_uri, "source_uri")
            if origin != kind:
                raise ToolError(f"source_uri type ({KINDS[origin]}) must match uri type ({KINDS[kind]}).")
            source, original = self.repo(kind, source)
            self.open(kind, source, original)
            if sdk and sdk != original["sdk"]:
                raise ToolError(f"sdk ({sdk}) does not match the source Space sdk ({original['sdk']}). A duplicated Space keeps the source sdk; omit sdk when duplicating.")
            repo |= copy.deepcopy({key: original[key] for key in ("files", "tags", "viewer", "parameters", "sdk") if key in original})
            hidden = original.get("private", False) if hidden is None else hidden
            result = {**{key: value for key, value in result.items() if key != "sdk"}, "action": "duplicated", "source_uri": source_uri, "source_repo": source}
        self.state[kind][name] = repo | ({"private": True} if hidden else {})
        return result

    def hf_fs_write(self, cmd: str, args: list, content: str | None = None) -> dict:
        words, given = options(cmd, args)
        if words[1:]:
            raise invalid(f"unexpected argument for {cmd}: {words[1][:80]}")
        if (content is None) == (cmd == "put"):
            raise invalid("put requires content" if cmd == "put" else "content is only valid with put")
        uri = words[0]
        kind, name, revision, path = self.place(uri) if (parts := split(uri)) and parts[0] in KINDS else ("", "", "", "")
        if not path:
            raise ToolError(f"{cmd} requires a URI that points to a file path, as hf://models|datasets|spaces/OWNER/NAME/PATH.")
        if revision and given.get("branch", revision) != revision:
            raise ToolError("Specify the target branch either with uri '@revision' or with branch, not both.")
        branch = given.get("branch", revision)
        name, repo = self.repo(kind, name)
        tree = self.tree(repo, branch)
        if "CREATE_PR" not in given and not (branch.startswith("refs/pr/") and tree["author"] == self.state["user"]):
            self.owns(name)
        files, commits = tree["files"], tree.get("commits", [])
        if "parent" in given and (not re.fullmatch(r"[0-9A-Fa-f]{40}|[0-9A-Fa-f]{64}", given["parent"]) or not commits or commits[-1]["oid"] != given["parent"].lower()):
            raise ToolError("412 Precondition Failed: --parent-commit is not the last commit of the branch, which has changed since. Read the file again, and write without --parent-commit or with the last commit")
        if cmd == "rm" and path not in files:
            raise ToolError(f"404 Not Found: there is no file {path[:200]} in {name}. A folder is removed file by file")
        if cmd == "put":
            self.check_path(path, files, ToolError)
            content = self.decoded(content) if "BASE64" in given else content
        message = given.get("message", f"{'Put' if cmd == 'put' else 'Remove'} {path}")
        result = {"uri": uri, "op": cmd, "repo": name, "repo_type": KINDS[kind], "path": path, **({"bytes": size(content)} if cmd == "put" else {}), **({"branch": branch} if branch else {}), "message": message}
        if cmd == "put" and files.get(path) == content:
            return result
        said = {"description": given["description"]} if "description" in given else {}
        if "CREATE_PR" in given:
            number = max((pull["number"] for pull in repo.get("pull_requests", [])), default=0) + 1
            tree = {"number": number, "title": message, **said, "author": self.state["user"], "created": self.now, "files": dict(copy.deepcopy(files)), "commits": copy.deepcopy(commits)}
            repo.setdefault("pull_requests", []).append(tree)
            result["pull_request_url"] = f"{self.page(kind, name)}/discussions/{number}"
        if cmd == "put":
            tree["files"][path] = content
        else:
            del tree["files"][path]
            if tree is repo and "viewer" in repo:
                repo["viewer"] = {config: left for config, splits in repo["viewer"].items() if (left := {split: file for split, file in splits.items() if file != path})}
        if kind == "spaces" and tree is repo and (sdk := card(repo["files"]).get("sdk")) in SDK["enum"]:
            repo["sdk"] = sdk
        if tree is repo:
            repo["modified"] = self.now
            repo.pop("stage", None)  # a Space is built again, and nothing here says how that ends
        oid = hashlib.sha1(f"{self.new_number()} {name} {path} {message}".encode()).hexdigest()
        tree.setdefault("commits", []).append({"oid": oid, "title": message, **said, "author": self.state["user"], "at": self.now})
        return result | {"commit": {"oid": oid, "url": f"{self.page(kind, name)}/commit/{oid}"}}

    @staticmethod
    def decoded(content: str) -> str | dict:
        """What base64 stands for: a text, or the size and SHA-256 of what is none."""
        try:
            data = base64.b64decode("".join(content.split()), validate=True)
        except (binascii.Error, ValueError) as error:
            raise ToolError("base64 must be valid standard base64.") from error
        try:
            if b"\0" not in data:
                return data.decode()
        except UnicodeDecodeError:
            pass
        return {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
