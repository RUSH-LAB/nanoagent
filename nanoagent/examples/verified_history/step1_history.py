"""Opt-in verified-result reuse for five audited pure PolicyCheck tasks.

This module performs no model calls. The caller executes the unchanged task runner
on a miss and passes its fresh, independent verdict to ``store``. A stored verdict
is never read: every hit is independently checked again against the current input.
Use a fresh directory for each model/trial episode; never preload oracle outputs.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
import re
import stat
import tempfile
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

FORMAT = "policycheck-verified-history-v1"
TASKS = {
    "pc-coverage-timeline": "resolve-coverage",
    "pc-claim-allocation": "allocate-claims",
    "pc-payment-ledger": "reconcile-ledger",
    "pc-evidence-audit": "audit-evidence",
    "pc-recheck-planner": "plan-rechecks",
}
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
ENTRY_NAME = re.compile(r"[0-9a-f]{64}\.json\Z")


class InvalidCachedOutput(ValueError):
    """A verifier adapter uses this only for a known output-contract violation."""


def canonical_json(value: Any) -> str:
    """Keep JSON types, array order, and exact Unicode; reject non-JSON values."""
    def check(node: Any) -> None:
        if node is None or type(node) in (str, bool, int):
            return
        if type(node) is float:
            if not math.isfinite(node):
                raise ValueError("non-finite numbers are not valid history inputs")
            return
        if type(node) is list:
            for item in node:
                check(item)
            return
        if type(node) is dict and all(type(key) is str for key in node):
            for item in node.values():
                check(item)
            return
        raise TypeError("history values must be JSON with string object keys")

    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key in history entry")
        result[key] = value
    return result


def _read_json(value: str) -> Any:
    def invalid_constant(_: str) -> None:
        raise ValueError("non-finite number in history entry")

    return json.loads(value, object_pairs_hook=_pairs, parse_constant=invalid_constant)


def _accepted(verdict: Any) -> bool:
    if hasattr(verdict, "to_dict"):
        verdict = verdict.to_dict()
    return (
        type(verdict) is dict
        and verdict.get("valid") is True
        and type(verdict.get("score")) in (int, float)
        and verdict["score"] == 1
    )


@dataclass(frozen=True)
class HistoryIdentity:
    plugin_id: str
    task_id: str
    arguments: dict[str, Any]
    source_digest: str
    model: str
    settings: dict[str, Any]
    harness_version: str
    _canonical: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if TASKS.get(self.plugin_id) != self.task_id:
            raise ValueError("history is restricted to the five audited pure main tasks")
        if not isinstance(self.source_digest, str) or SHA256.fullmatch(self.source_digest) is None:
            raise ValueError("source_digest must be a lowercase SHA-256 digest of all task sources")
        if type(self.arguments) is not dict or type(self.settings) is not dict:
            raise TypeError("arguments and settings must be JSON objects")
        if not all(type(value) is str and value.strip() for value in (self.model, self.harness_version)):
            raise ValueError("model and harness_version must be nonempty strings")
        # Snapshot now so a caller mutating its original dict cannot change a key later.
        document = {
            "format": FORMAT, "plugin_id": self.plugin_id, "task_id": self.task_id,
            "arguments": self.arguments, "source_digest": self.source_digest,
            "model": self.model, "settings": self.settings, "harness_version": self.harness_version,
        }
        object.__setattr__(self, "_canonical", canonical_json(document))

    @property
    def key(self) -> str:
        return hashlib.sha256(self._canonical.encode("utf-8")).hexdigest()

    def document(self) -> dict[str, Any]:
        return json.loads(self._canonical)


@dataclass(frozen=True)
class Lookup:
    hit: bool
    reason: str
    key: str
    output: dict[str, Any] | None = None
    verdict: Any = None
    lookup_s: float = 0.0
    verifier_s: float = 0.0


@dataclass(frozen=True)
class Stored:
    stored: bool
    reason: str
    key: str


class VerifiedHistory:
    """Bounded, atomically written POSIX cache; one directory per trial/model.

    Verification callbacks are synchronous. Unexpected verifier exceptions propagate
    to the experiment recorder rather than silently becoming a correctness pass.
    Invalid cache JSON/identity/output is an observable miss; the caller recomputes.
    """

    def __init__(self, directory: Path | str, *, enabled: bool = False,
                 max_entries: int = 128, max_entry_bytes: int = 2 * 1024 * 1024) -> None:
        if type(enabled) is not bool:
            raise TypeError("enabled must be boolean")
        if type(max_entries) is not int or max_entries < 1:
            raise ValueError("max_entries must be a positive integer")
        if type(max_entry_bytes) is not int or max_entry_bytes < 1:
            raise ValueError("max_entry_bytes must be a positive integer")
        self.directory = Path(directory)
        self.enabled = enabled
        self.max_entries = max_entries
        self.max_entry_bytes = max_entry_bytes

    @contextmanager
    def _lock(self):
        if self.directory.is_symlink():
            raise ValueError("history directory must not be a symlink")
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        lock_fd = os.open(self.directory / ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
            os.close(lock_fd)

    def lookup(self, identity: HistoryIdentity, *, validate_input: Callable[[], Any],
               verify_output: Callable[[dict[str, Any]], Any]) -> Lookup:
        start = time.perf_counter()
        key = identity.key

        def miss(reason: str, verifier_s: float = 0.0) -> Lookup:
            return Lookup(False, reason, key, lookup_s=time.perf_counter() - start, verifier_s=verifier_s)

        # This check is identical in disabled/enabled arms and happens before disk access.
        if not _accepted(validate_input()):
            raise ValueError("input failed the independent task input validator")
        if not self.enabled:
            return miss("disabled")
        with self._lock():
            file = self.directory / f"{key}.json"
            if file.is_symlink():
                return miss("unsafe_entry")
            try:
                fd = os.open(file, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            except FileNotFoundError:
                return miss("absent")
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode):
                    return miss("unsafe_entry")
                raw = stream.read(self.max_entry_bytes + 1)
            if len(raw) > self.max_entry_bytes:
                return miss("oversized_entry")
        try:
            record = _read_json(raw.decode("utf-8"))
            if type(record) is not dict or set(record) != {"identity", "output"}:
                return miss("invalid_entry")
            if canonical_json(record["identity"]) != identity._canonical:
                return miss("identity_mismatch")
            output = record["output"]
            if type(output) is not dict:
                return miss("invalid_output")
            canonical_json(output)
        except (ValueError, TypeError, UnicodeError, RecursionError):
            return miss("corrupt_entry")
        verify_start = time.perf_counter()
        try:
            verdict = verify_output(output)
        except InvalidCachedOutput:
            return miss("invalid_output", time.perf_counter() - verify_start)
        verifier_s = time.perf_counter() - verify_start
        if not _accepted(verdict):
            return miss("verifier_rejected", verifier_s)
        return Lookup(True, "verified_hit", key, output, verdict, time.perf_counter() - start, verifier_s)

    def store(self, identity: HistoryIdentity, output: dict[str, Any], verdict: Any) -> Stored:
        """Store only a complete result accepted by the caller's fresh task verifier."""
        key = identity.key
        if not self.enabled:
            return Stored(False, "disabled", key)
        if not _accepted(verdict):
            return Stored(False, "verifier_rejected", key)
        if type(output) is not dict:
            return Stored(False, "invalid_output", key)
        encoded = canonical_json({"identity": identity.document(), "output": output}).encode("utf-8")
        if len(encoded) > self.max_entry_bytes:
            return Stored(False, "oversized_entry", key)
        with self._lock():
            target = self.directory / f"{key}.json"
            with tempfile.NamedTemporaryFile(dir=self.directory, prefix=".pending-", delete=False) as stream:
                pending = Path(stream.name)
                try:
                    stream.write(encoded)
                    stream.flush()
                    os.fsync(stream.fileno())
                except BaseException:
                    pending.unlink(missing_ok=True)
                    raise
            try:
                os.replace(pending, target)
            finally:
                pending.unlink(missing_ok=True)
            # Oldest inserted result is evicted. No unrelated files are ever removed.
            entries = [p for p in self.directory.iterdir()
                       if ENTRY_NAME.fullmatch(p.name) and not p.is_symlink() and p.is_file()]
            entries.sort(key=lambda p: (p.stat().st_mtime_ns, p.name))
            for old in entries[:max(0, len(entries) - self.max_entries)]:
                old.unlink()
        return Stored(True, "stored", key)
