"""A coding harness's result: what it left in `answer.json` of its workspace."""

from __future__ import annotations

import json
import math
import os
import stat
from pathlib import Path
from typing import Any

MAX_BYTES = 1 << 20


class AnswerError(ValueError):
    """answer.json is not one strict JSON object."""


def read_answer(workspace: Path) -> tuple[dict[str, Any] | None, str | None, str | None]:
    """The output, refusal or failure a coding agent's answer.json gives."""
    try:
        fd = os.open(workspace / "answer.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None, None, "wrote no answer.json"
    except OSError as error:
        return None, None, f"cannot open answer.json: {error.strerror}"
    if not stat.S_ISREG(os.fstat(fd).st_mode):  # checked before reading: a directory or a FIFO must not be opened as text
        os.close(fd)
        return None, None, "answer.json is not a regular file"
    try:
        with os.fdopen(fd, "rb") as answer:
            value = decode_json_object(answer.read())
    except AnswerError as error:
        return None, None, f"answer.json is invalid: {error}"
    if set(value) == {"refused"}:
        reason = value["refused"]
        if not isinstance(reason, str) or not reason.strip():
            return None, None, "answer.json needs a nonempty refusal reason"
        return None, reason, None
    return value, None, None


def decode_json_object(data: bytes) -> dict[str, Any]:
    """Decode one UTF-8 JSON object: no duplicate keys, no NaN/Infinity, no trailing data."""
    if len(data) > MAX_BYTES:
        raise AnswerError(f"{len(data)} bytes exceeds the {MAX_BYTES} byte limit")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise AnswerError(f"not UTF-8: {error}") from error
    try:
        value = json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_reject_constant, parse_float=_finite_float)
    except AnswerError:
        raise
    except ValueError as error:
        raise AnswerError(str(error)) from error
    except RecursionError as error:
        raise AnswerError("nesting is too deep") from error
    if not isinstance(value, dict):
        raise AnswerError(f"top level is {type(value).__name__}, not an object")
    try:
        json.dumps(value, ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError as error:  # an escaped lone surrogate cannot be kept as UTF-8
        raise AnswerError(f"not encodable as UTF-8: {error.reason}") from error
    return value


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise AnswerError(f"duplicate key {key!r}")
        result[key] = value
    return result


def _reject_constant(name: str) -> Any:
    raise AnswerError(f"non-finite number {name}")


def _finite_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise AnswerError(f"non-finite number {text}")
    return value
