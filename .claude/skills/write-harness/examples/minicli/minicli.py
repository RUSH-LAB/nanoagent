"""minicli: a minimal coding agent CLI, standard library only. One agent loop over an OpenAI-compatible chat
completions API, its responses streamed, with one tool, bash, and the skills in ~/.minicli/skills listed in its
system prompt.

    echo "<prompt>" | minicli --model <id> --base-url <API root> --api-key-env <variable> --system-prompt <text>

It prints one JSON event per line, every kind listed in EVENTS, and ends with ``final`` (or ``error``).
"""

import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

VERSION = "0.1.0"
# Every kind of event minicli prints: the list a runner relays.
EVENTS = {"start", "call_start", "delta", "call_end", "tool_call", "tool_result", "error", "final"}
BASH = {
    "type": "function",
    "function": {
        "name": "bash",
        "description": "Run a bash command in the working directory and get its output and exit code.",
        "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
    },
}


def emit(event: str, **fields) -> None:
    assert event in EVENTS
    print(json.dumps({"type": event, **fields}), flush=True)


def skills() -> str:
    """Each skill's name, description and file, from its SKILL.md's frontmatter."""
    lines = []
    for skill in sorted((Path.home() / ".minicli" / "skills").glob("*/SKILL.md")):
        front = dict(re.findall(r"^(name|description): *(.+)$", skill.read_text(encoding="utf-8").split("---")[1], re.M))
        lines.append(f"- {front['name']}: {front['description']} (read {skill})")
    return "\n\nSkills: when a task matches one, read its file first and follow it.\n" + "\n".join(lines) if lines else ""


def call(base_url: str, key: str, body: dict) -> dict:
    """One streamed chat completion: its deltas printed as they come, and the whole message and usage it made."""
    request = urllib.request.Request(
        f"{base_url}/chat/completions", json.dumps({**body, "stream": True, "stream_options": {"include_usage": True}}).encode(),
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    message, calls, usage = {"role": "assistant", "content": ""}, {}, None
    with urllib.request.urlopen(request, timeout=600) as response:
        for line in response:
            data = line.decode().strip().removeprefix("data:").strip()
            if not line.startswith(b"data:") or data == "[DONE]":
                continue
            chunk = json.loads(data)
            usage = chunk.get("usage") or usage
            for choice in chunk.get("choices", []):
                delta = choice["delta"]
                for kind, field in (("reasoning", "reasoning"), ("content", "content")):
                    if delta.get(field):
                        emit("delta", kind=kind, text=delta[field])
                        if kind == "content":
                            message["content"] += delta[field]
                for part in delta.get("tool_calls") or []:
                    whole = calls.setdefault(part["index"], {"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                    whole["id"] += part.get("id") or ""
                    for name in ("name", "arguments"):
                        whole["function"][name] += (part.get("function") or {}).get(name) or ""
    if calls:
        message["tool_calls"] = [calls[index] for index in sorted(calls)]
    return {"message": message, "usage": usage}


def main() -> int:
    flags = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    model, base_url, key = flags["--model"], flags["--base-url"].rstrip("/"), os.environ[flags["--api-key-env"]]
    system = flags["--system-prompt"] + skills() + f"\n\nWorking directory: {os.getcwd()}"
    messages = [{"role": "system", "content": system}, {"role": "user", "content": sys.stdin.read()}]
    emit("start", version=VERSION)
    while True:
        emit("call_start")
        try:
            response = call(base_url, key, {"model": model, "messages": messages, "tools": [BASH]})
        except OSError as error:
            emit("error", message=str(error))
            return 1
        message = response["message"]
        emit("call_end", usage=response["usage"])
        messages.append(message)
        if not message.get("tool_calls"):
            emit("final", text=message["content"])
            return 0
        for tool in message["tool_calls"]:
            emit("tool_call", id=tool["id"], name=tool["function"]["name"], arguments=tool["function"]["arguments"])
            try:
                command = json.loads(tool["function"]["arguments"])["command"]
                done = subprocess.run(["bash", "-c", command], capture_output=True, text=True, timeout=600)
                output, code = done.stdout + done.stderr, done.returncode
            except (ValueError, KeyError, subprocess.TimeoutExpired) as error:
                output, code = f"error: {error}", None
            emit("tool_result", id=tool["id"], output=output, exit_code=code)
            messages.append({"role": "tool", "tool_call_id": tool["id"], "content": output if code is None else f"{output}\n[exit code {code}]"})


if __name__ == "__main__":
    sys.exit(main())
