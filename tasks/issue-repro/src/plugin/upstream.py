"""What this plugin fetches at run time, and the checks on it:

- the upstream fix, only when judging: from the Hugging Face datasets server's rows API for SWE-bench
  Verified (one row by its offset; a scan of the pages when the row moved), else from the pull
  request's diff on GitHub where the build proved that diff gives the same fix byte for byte; either
  way checked against the sha256 the catalog recorded (the bug reports ship with the plugin, see
  plugin.catalog);
- the repository at the buggy commit, from GitHub's codeload;
- a CPython build, from releases.astral.sh (see plugin.pythons).

Every request goes through :data:`OPENER` (urllib, which honours the sandbox's HTTPS_PROXY and follows
redirects), retried on 429, 5xx and network errors. Tests replace OPENER; nothing here reads the environment."""

from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass

DATASET = "princeton-nlp/SWE-bench_Verified"
ROWS_URL = "https://datasets-server.huggingface.co/rows?dataset={dataset}&config=default&split=test&offset={offset}&length={length}"
# GitHub answers with a redirect to patch-diff.githubusercontent.com.
PULL_DIFF_URL = "https://github.com/{repo}/pull/{number}.diff"
PAGE = 100
ROWS_TOTAL = 500
USER_AGENT = "nanoagent-issue-repro/0.2 (+https://rush-lab.org)"
RETRY_DELAYS = (2.0, 5.0, 10.0, 20.0, 30.0)  # the dataset server answers 503 in bursts under load
FALLBACK_DELAYS = (2.0, 5.0)  # fewer tries when the pull request's diff can stand in
MAX_RETRY_AFTER = 30.0
TRANSIENT = frozenset({408, 425, 429, 500, 502, 503, 504})
SECTION = re.compile(r"diff --git a/(\S+) b/(\S+)\n")


@dataclass(frozen=True)
class Response:
    status: int
    headers: dict[str, str]
    body: bytes


def urllib_open(url: str, *, timeout: float, max_bytes: int, accept: str) -> Response:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read(max_bytes + 1)
            return Response(response.status, {key.lower(): value for key, value in response.headers.items()}, body)
    except urllib.error.HTTPError as error:
        return Response(error.code, {key.lower(): value for key, value in (error.headers or {}).items()}, b"")


# The one way out: tests put a fake here.
OPENER: Callable[..., Response] = urllib_open


class OutOfTime(RuntimeError):
    """The caller's deadline passed before an answer came: try again later, nothing is wrong yet."""


def get(
    url: str,
    *,
    what: str,
    timeout: float = 60.0,
    max_bytes: int = 64 << 20,
    accept: str = "*/*",
    retries: tuple[float, ...] | None = None,
    deadline: float | None = None,
) -> Response:
    """GET ``url``: retried on transient failures, refused when over ``max_bytes``; a plain error names
    ``what``. With a ``deadline`` (time.monotonic()), no attempt or wait runs past it: OutOfTime instead."""
    retries = RETRY_DELAYS if retries is None else retries
    last = ""
    wait = 0.0
    for attempt, delay in enumerate((0.0, *retries)):
        pause = max(delay, wait)
        if deadline is not None and time.monotonic() + pause + 1.0 > deadline:
            raise OutOfTime(f"no answer for {what} in the time this call had left" + (f" (last: {last})" if last else ""))
        if pause:
            time.sleep(pause)
        wait = 0.0
        limit = timeout if deadline is None else max(1.0, min(timeout, deadline - time.monotonic()))
        try:
            response = OPENER(url, timeout=limit, max_bytes=max_bytes, accept=accept)
        except (OSError, TimeoutError) as error:
            last = f"{type(error).__name__}: {error}"
            continue
        if response.status == 200:
            if len(response.body) > max_bytes:
                raise RuntimeError(f"{what} is larger than this plugin accepts ({max_bytes >> 20} MB)")
            return response
        last = f"HTTP {response.status}"
        if response.status not in TRANSIENT:
            break
        try:  # a server that says when to come back is believed, within reason
            wait = min(MAX_RETRY_AFTER, float(response.headers.get("retry-after", "0")))
        except ValueError:
            wait = 0.0
    raise RuntimeError(f"could not fetch {what}: {last} (after {attempt + 1} tries)")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Fix:
    """The upstream fix of one instance, and where it came from: ``dataset`` or ``pull_request``."""

    text: str
    source: str


def rows(offset: int, length: int, *, retries: tuple[float, ...] | None = None, deadline: float | None = None) -> tuple[list[dict], str]:
    """``length`` rows of the dataset from ``offset``, and the dataset revision the server named."""
    url = ROWS_URL.format(dataset=urllib.parse.quote(DATASET, safe=""), offset=offset, length=length)
    response = get(url, what="the SWE-bench Verified rows", timeout=60.0, max_bytes=32 << 20, accept="application/json", retries=retries, deadline=deadline)
    try:
        data = json.loads(response.body)
        found = [item for item in data["rows"]]
    except (ValueError, KeyError, TypeError):
        raise RuntimeError("the dataset server answered something other than rows") from None
    for item in found:
        if item.get("truncated_cells"):
            raise RuntimeError(f"the dataset server cut row {item.get('row_idx')}: {item['truncated_cells']}")
    return found, response.headers.get("x-revision", "")


def dataset_fix(instance: str, row: int, fix_sha256: str, *, retries: tuple[float, ...] | None = None, deadline: float | None = None) -> str:
    """The fix of ``instance`` from its row (or, when the row moved, a scan of every page), checked
    against the digest this plugin was built with."""
    found, _ = rows(row, 1, retries=retries, deadline=deadline)
    match = [item["row"] for item in found if item.get("row", {}).get("instance_id") == instance]
    if not match:
        for offset in range(0, ROWS_TOTAL, PAGE):
            page, _ = rows(offset, PAGE, retries=retries, deadline=deadline)
            match = [item["row"] for item in page if item.get("row", {}).get("instance_id") == instance]
            if match:
                break
    if not match:
        raise RuntimeError(f"the dataset no longer holds {instance}")
    fix = match[0].get("patch", "")
    if sha256(fix) != fix_sha256:
        raise RuntimeError(f"the dataset now serves a different fix for {instance} than the one this version validated")
    return fix


def pull_fix(diff: str, files: Sequence[str]) -> str:
    """SWE-bench's fix out of its pull request's diff: the sections of the fix's files in the fix's
    order, without the ``index`` lines the dataset's patches leave out. The build proves, instance by
    instance, that this gives the dataset's fix byte for byte."""
    sections: dict[str, str] = {}
    for section in re.split(r"(?m)^(?=diff --git )", diff):
        match = SECTION.match(section)
        if not match or match.group(2) not in files:
            continue
        lines = section.splitlines(keepends=True)
        header = next((index for index, line in enumerate(lines) if line.startswith("--- ")), len(lines))
        sections[match.group(2)] = "".join(line for index, line in enumerate(lines) if not (index < header and line.startswith("index ")))
    return "".join(sections[path] for path in files if path in sections)


def pull_request_fix(repo: str, number: int, files: Sequence[str], fix_sha256: str, *, deadline: float | None = None) -> str:
    """The fix from the pull request's diff on GitHub, checked against the digest."""
    url = PULL_DIFF_URL.format(repo=repo, number=number)
    body = get(url, what="the pull request's diff", timeout=60.0, max_bytes=16 << 20, accept="text/plain", retries=FALLBACK_DELAYS, deadline=deadline).body
    try:
        fix = pull_fix(body.decode("utf-8"), files)
    except UnicodeDecodeError:
        raise RuntimeError("the pull request's diff is not UTF-8 text") from None
    if sha256(fix) != fix_sha256:
        raise RuntimeError("the pull request's diff no longer gives the fix this version validated")
    return fix


def fix(
    instance: str, *, row: int, fix_sha256: str, repo: str, number: int, files: Sequence[str], fallback: bool, deadline: float | None = None
) -> Fix:
    """The upstream fix of ``instance``: from the dataset server, else, where the build proved the two
    equal, from the pull request's diff. A plain error names what failed when neither answers;
    OutOfTime when the ``deadline`` (time.monotonic()) passes first."""
    try:
        return Fix(dataset_fix(instance, row, fix_sha256, retries=FALLBACK_DELAYS if fallback else None, deadline=deadline), "dataset")
    except OutOfTime:
        raise
    except RuntimeError as error:
        first = str(error)
    if not fallback:
        raise RuntimeError(f"{first} (this instance has no other source the build proved equal)")
    try:
        return Fix(pull_request_fix(repo, number, files, fix_sha256, deadline=deadline), "pull_request")
    except OutOfTime:
        raise
    except RuntimeError as error:
        raise RuntimeError(f"{first}; then {error}") from None


def tarball(url: str, *, timeout: float, max_bytes: int) -> bytes:
    return get(url, what="the repository archive", timeout=timeout, max_bytes=max_bytes, accept="application/x-gzip").body
