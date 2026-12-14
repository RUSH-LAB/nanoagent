"""comp580-bench: minimal single-loop coding harness comparing full vs compact JSON tool results.

Adapted from comp580-agent v0.2.0 (yw251, rl165) to the student-benchmark Path A runner protocol:
  - Streams OpenAI-compatible /chat/completions with stream_options.include_usage=True.
  - Reads installed skills from ~/.comp580/skills/*/SKILL.md.
  - Enforces a shared 64-KiB full-JSON tool-result byte cap before formatting.
  - Differs between --condition full (indent=2) and --condition compact (separators=(',', ':'))
    exclusively in JSON presentation whitespace inside format_tool_result.
"""

from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import __version__

VERSION = __version__
MAX_OUTPUT_BYTES = 64 * 1024
MAX_MODEL_CALLS = 24
TOOL_TIMEOUT_S = 60

# Every kind of event comp580-bench prints on stdout; relayed by Comp580Relay in benchmark/harnesses.py.
EVENTS = {"start", "call_start", "delta", "call_end", "tool_call", "tool_result", "error", "final"}


def _schema(name: str, description: str, properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


TOOL_SCHEMAS = [
    _schema(
        "list_files",
        "List regular files and directories inside the workspace (relative path, default '.').",
        {"path": {"type": "string"}},
        ["path"],
    ),
    _schema(
        "read_json",
        "Read a UTF-8 JSON file in the workspace and return its parsed JSON object.",
        {"path": {"type": "string"}},
        ["path"],
    ),
    _schema(
        "read_csv",
        "Read a UTF-8 CSV file in the workspace and return its column names and rows as structured records.",
        {"path": {"type": "string"}},
        ["path"],
    ),
    _schema(
        "read_file",
        "Read a UTF-8 text file from the workspace or from an installed skill directory.",
        {"path": {"type": "string"}},
        ["path"],
    ),
    _schema(
        "search_file",
        "Search for a literal substring in a UTF-8 file and return matching lines with 1-based line numbers.",
        {"path": {"type": "string"}, "literal": {"type": "string"}},
        ["path", "literal"],
    ),
    _schema(
        "run_python",
        "Execute a Python snippet in the workspace using the task's Python environment and return stdout, stderr, and exit_code.",
        {"code": {"type": "string"}},
        ["code"],
    ),
    _schema(
        "write_file",
        "Write UTF-8 text to a relative file path inside the workspace (e.g., an output CSV requested by the task).",
        {"path": {"type": "string"}, "content": {"type": "string"}},
        ["path", "content"],
    ),
]


def json_full(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)


def format_tool_result(data: Any, condition: str) -> str:
    """Serialize structured tool results identically in content, differing only in JSON whitespace.

    The shared 64-KiB byte cap is always checked on the full indented representation before calling
    this function so compact mode cannot fit additional data under the limit.
    """
    if condition == "full":
        return json_full(data)
    if condition == "compact":
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    raise ValueError(f"unsupported condition: {condition!r}")


def emit(event: str, **fields: Any) -> None:
    assert event in EVENTS
    print(json.dumps({"type": event, **fields}, ensure_ascii=False), flush=True)


def skills_root() -> Path:
    return (Path.home() / ".comp580" / "skills").resolve()


def skills_prompt() -> str:
    root = skills_root()
    if not root.is_dir():
        return ""
    lines = []
    for skill in sorted(root.glob("*/SKILL.md")):
        raw = skill.read_text(encoding="utf-8")
        parts = raw.split("---", 2)
        if len(parts) < 3:
            continue
        front = dict(re.findall(r"^(name|description): *(.+)$", parts[1], re.M))
        if "name" in front and "description" in front:
            lines.append(f"- {front['name']}: {front['description']} (read {skill})")
    if not lines:
        return ""
    return "\n\nSkills: when a task matches one, read its SKILL.md file first with read_file and follow every rule and output format exactly.\n" + "\n".join(lines)


class WorkspaceTools:
    def __init__(self, workspace: Path, *, max_bytes: int = MAX_OUTPUT_BYTES, strip_env: set[str] | None = None) -> None:
        self.workspace = workspace.resolve()
        self.max_bytes = max_bytes
        self.strip_env = strip_env or set()
        self.allowed_skills = skills_root()

    def _resolve_read(self, raw_path: str) -> Path:
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise ValueError("path must be a nonempty string")
        candidate = Path(raw_path)
        if candidate.is_absolute():
            resolved = candidate.resolve()
            if resolved == self.allowed_skills or self.allowed_skills in resolved.parents:
                return resolved
            if resolved == self.workspace or self.workspace in resolved.parents:
                return resolved
            raise ValueError("absolute path must be inside the workspace or ~/.comp580/skills")
        resolved = (self.workspace / candidate).resolve()
        if resolved != self.workspace and self.workspace not in resolved.parents:
            raise ValueError("path escapes workspace")
        return resolved

    def _resolve_write(self, raw_path: str) -> Path:
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise ValueError("path must be a nonempty string")
        candidate = Path(raw_path)
        if candidate.is_absolute():
            raise ValueError("write path must be relative to workspace")
        resolved = (self.workspace / candidate).resolve()
        if self.workspace not in resolved.parents:
            raise ValueError("write path escapes workspace")
        return resolved

    def _read_utf8(self, path: Path) -> str:
        if not path.is_file():
            raise FileNotFoundError(f"file not found: {path.name}")
        data = path.read_bytes()
        if len(data) > self.max_bytes:
            raise ValueError(f"file exceeds {self.max_bytes}-byte limit")
        return data.decode("utf-8")

    def execute(self, name: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], bool, int | None]:
        try:
            if name == "list_files":
                target = self._resolve_read(arguments["path"])
                if not target.is_dir():
                    raise ValueError("path is not a directory")
                entries = sorted(
                    {"name": item.name, "type": "dir" if item.is_dir() else "file", "bytes": item.stat().st_size if item.is_file() else 0}
                    for item in target.iterdir()
                )
                return {"path": arguments["path"], "entries": entries}, False, 0

            if name == "read_json":
                target = self._resolve_read(arguments["path"])
                text = self._read_utf8(target)
                data = json.loads(text)
                return {"path": arguments["path"], "data": data}, False, 0

            if name == "read_csv":
                target = self._resolve_read(arguments["path"])
                text = self._read_utf8(target)
                reader = csv.DictReader(text.splitlines())
                return {"path": arguments["path"], "columns": list(reader.fieldnames or []), "rows": list(reader)}, False, 0

            if name == "read_file":
                target = self._resolve_read(arguments["path"])
                text = self._read_utf8(target)
                return {"path": arguments["path"], "text": text}, False, 0

            if name == "search_file":
                literal = arguments["literal"]
                if not isinstance(literal, str) or not literal:
                    raise ValueError("literal must be a nonempty string")
                target = self._resolve_read(arguments["path"])
                text = self._read_utf8(target)
                matches = [{"line": idx, "text": line} for idx, line in enumerate(text.splitlines(), 1) if literal in line]
                return {"path": arguments["path"], "literal": literal, "matches": matches}, False, 0

            if name == "write_file":
                target = self._resolve_write(arguments["path"])
                content = arguments["content"]
                if not isinstance(content, str):
                    raise ValueError("content must be a string")
                encoded = content.encode("utf-8")
                if len(encoded) > self.max_bytes:
                    raise ValueError(f"content exceeds {self.max_bytes}-byte limit")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(encoded)
                return {"path": arguments["path"], "bytes": len(encoded)}, False, 0

            if name == "run_python":
                code = arguments["code"]
                if not isinstance(code, str):
                    raise ValueError("code must be a string")
                py_exe = sys.executable
                if venv := os.environ.get("VIRTUAL_ENV"):
                    candidate_py = Path(venv) / "bin" / "python"
                    if candidate_py.is_file():
                        py_exe = str(candidate_py)
                env = {k: v for k, v in os.environ.items() if k not in self.strip_env}
                done = subprocess.run(
                    [py_exe, "-X", "utf8", "-c", code],
                    cwd=self.workspace,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=TOOL_TIMEOUT_S,
                )
                return {"stdout": done.stdout, "stderr": done.stderr, "exit_code": done.returncode}, done.returncode != 0, done.returncode

            raise ValueError(f"unknown tool: {name}")
        except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
            return {"error": {"type": type(error).__name__, "message": str(error)}}, True, 1

    def serialize(self, raw: dict[str, Any], condition: str) -> tuple[str, bool]:
        """Apply shared full-JSON byte limit before formatting into full or compact JSON."""
        full_text = json_full(raw)
        if len(full_text.encode("utf-8")) > self.max_bytes:
            err = {"error": {"type": "OutputLimitError", "message": f"Full JSON tool result exceeded {self.max_bytes} bytes"}}
            return format_tool_result(err, condition), True
        return format_tool_result(raw, condition), False


def call_model(base_url: str, key: str, body: dict[str, Any]) -> dict[str, Any]:
    """One streamed OpenAI-compatible chat completion with usage reporting."""
    payload = json.dumps({**body, "stream": True, "stream_options": {"include_usage": True}}, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        payload,
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    message: dict[str, Any] = {"role": "assistant", "content": ""}
    reasoning_parts: list[str] = []
    calls: dict[int, dict[str, Any]] = {}
    usage: dict[str, Any] | None = None
    with urllib.request.urlopen(request, timeout=600) as response:
        for raw_line in response:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line.startswith("data:"):
                continue
            data = line.removeprefix("data:").strip()
            if data == "[DONE]":
                continue
            chunk = json.loads(data)
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices") or []:
                delta = choice.get("delta") or {}
                r_text = delta.get("reasoning") or delta.get("reasoning_content")
                if r_text:
                    emit("delta", kind="reasoning", text=r_text)
                    reasoning_parts.append(r_text)
                c_text = delta.get("content")
                if c_text:
                    emit("delta", kind="content", text=c_text)
                    message["content"] += c_text
                for part in delta.get("tool_calls") or []:
                    idx = part["index"]
                    whole = calls.setdefault(idx, {"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                    whole["id"] += part.get("id") or ""
                    fn = part.get("function") or {}
                    whole["function"]["name"] += fn.get("name") or ""
                    whole["function"]["arguments"] += fn.get("arguments") or ""
    if reasoning_parts:
        message["reasoning_content"] = "".join(reasoning_parts)
    if calls:
        message["tool_calls"] = [calls[idx] for idx in sorted(calls)]
    return {"message": message, "usage": usage}


def parse_flags(argv: list[str]) -> dict[str, str]:
    flags: dict[str, str] = {}
    i = 0
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            flags[argv[i]] = argv[i + 1]
            i += 2
        else:
            raise ValueError(f"unexpected argument: {argv[i]!r}")
    return flags


def main(argv: list[str] | None = None) -> int:
    flags = parse_flags(sys.argv[1:] if argv is None else argv)
    model = flags["--model"]
    base_url = flags["--base-url"].rstrip("/")
    api_key_env = flags["--api-key-env"]
    key = os.environ[api_key_env]
    condition = flags.get("--condition", "full")
    if condition not in {"full", "compact"}:
        emit("error", message=f"unsupported condition: {condition}")
        return 1

    system = flags["--system-prompt"] + skills_prompt() + f"\n\nWorking directory: {os.getcwd()}"
    user_prompt = sys.stdin.read()
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_prompt},
    ]
    tools = WorkspaceTools(Path.cwd(), strip_env={api_key_env, "OPENROUTER_API_KEY"})

    emit("start", version=VERSION)
    for _ in range(MAX_MODEL_CALLS):
        emit("call_start")
        try:
            response = call_model(base_url, key, {"model": model, "messages": messages, "tools": TOOL_SCHEMAS})
        except (OSError, ValueError, urllib.error.URLError) as error:
            emit("error", message=str(error))
            return 1
        message = response["message"]
        emit("call_end", usage=response["usage"])
        messages.append(message)
        if not message.get("tool_calls"):
            emit("final", text=message["content"])
            return 0
        for tc in message["tool_calls"]:
            tc_id = tc["id"]
            tc_name = tc["function"]["name"]
            tc_args_str = tc["function"]["arguments"]
            emit("tool_call", id=tc_id, name=tc_name, arguments=tc_args_str)
            try:
                args = json.loads(tc_args_str) if tc_args_str.strip() else {}
                if not isinstance(args, dict):
                    raise ValueError("tool arguments must be a JSON object")
                raw, is_err, code = tools.execute(tc_name, args)
            except (ValueError, KeyError, TypeError) as error:
                raw, is_err, code = {"error": {"type": type(error).__name__, "message": str(error)}}, True, 1
            visible, over_limit = tools.serialize(raw, condition)
            if over_limit:
                is_err, code = True, 1
            emit("tool_result", id=tc_id, name=tc_name, output=visible, is_error=is_err, exit_code=code)
            messages.append({"role": "tool", "tool_call_id": tc_id, "content": visible})

    emit("error", message=f"exceeded max model calls ({MAX_MODEL_CALLS})")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
