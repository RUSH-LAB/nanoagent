"""The one place every harness's model calls take their provider, reasoning effort and output token ceiling: a local forwarding
proxy that run.py starts for each run and points every harness's OpenRouter base URL at.

Each request goes to OpenRouter unchanged but for three settings in its JSON body: the provider
(``{"order": [provider], "allow_fallbacks": false}``), the reasoning effort, in the field the
request's API reads it from (``reasoning.effort`` on chat completions and the Responses API;
``output_config.effort`` with adaptive thinking on the Anthropic messages API, which ignores
``reasoning``), and the most output tokens, in that API's field (``max_completion_tokens``,
``max_output_tokens``, ``max_tokens``), over whatever the harness asked. The body goes gzipped (``Content-Encoding: gzip``, which OpenRouter decodes on all three APIs).
The response, streamed or not, goes back byte for byte as it arrives.

Large uploads from this machine sometimes arrive corrupted. On 2026-11-30, over Wi-Fi, 1 to 8 in 100
uploads of 200-400 KB, to OpenRouter, OpenAI and Anthropic alike and from curl as from Python, did; none
of 20 KB did. TLS catches it: the server answers the bad record with an alert ("bad record mac") and drops
the connection before it reads the request. So the proxy keeps uploads small (gzip) and few at once
(``max_uploads`` across every run on the machine, through lock files in ``slots``). A request whose
connection breaks before any byte of a response arrives was never answered, so it is sent again on a new
connection, up to :data:`RESENDS` times, each one logged (``resent``). A break after a response began
is never re-sent.

Every model request is logged to ``raw/model/calls.jsonl`` as sent (its body without the conversation, tools
and instructions), with OpenRouter's status and generation id, the response's ``Content-Type`` and ``Content-Encoding`` (``content_type``,
``content_encoding``, None when it sent none) and its clock (started_at, first_event_at, ended_at), and kept whole: ``raw/model/NNN.request.json``,
the JSON body as sent before gzip, and ``NNN.response``, the response's bytes as they arrived, numbered in
the order the requests came. The harness's ``Accept-Encoding`` goes on to OpenRouter, which compresses a
response that is not streamed when the harness accepts it (Hermes's context summaries come back gzipped), so a
response's bytes are read back (:func:`answer`) through the encoding it declared. The first model request's system prompt and tools, as sent, are
:meth:`Proxy.setup`, and the text the harness put in its requests (:meth:`Proxy.injected`) is read from
them as sent. A model request OpenRouter does not answer with success,
or that breaks on the way, fails the run (:attr:`Proxy.failure`); a POST to any other path but a token
count's (below) is refused. A model request for another model than the run's never goes to OpenRouter: the proxy answers it
404 itself and logs it (``refused``), and the run goes on. Every harness asks for the run's model; such a
request comes from a program the agent wrote and ran (one, on 2026-12-04, asked for a Claude model by its
default name), and what the agent made of the refusal is its own doing, judged with the run.

The proxy alone holds the OpenRouter key. The harness gets a token of the run's own (:attr:`Proxy.token`),
good only at this proxy, which every POST must carry (``Authorization: Bearer``) and which the proxy
replaces with the key; one without it is answered 401 and logged (``refused``). The only GET is of
OpenRouter's public model list (Hermes's, sent with no credential), which goes on with none; any other
(``/credits``, ``/key``) is answered 404 and logged (``refused``). Neither fails the run: only a program the
agent wrote sends one.

A token count (``/messages/count_tokens``) is no model request. Claude Code asks for one when the Read tool
reads a file its own rough estimate puts over a quarter of the Read limit (6250 of 25000 tokens), to decide
whether the file fits; with no answer it decides on that estimate. It goes to OpenRouter like a model
request, for the run's model only and pinned to the provider, logged (``count_tokens``) but not numbered or
timed as a model call. On 2026-12-04 OpenRouter answered it 404 Not Found, for any model (it serves no
token counting), with no generation id: no generation, nothing billed. That answer goes back to Claude Code
and the run goes on; any other answer fails the run, since what it costs is unknown.
"""

from __future__ import annotations

import contextlib
import fcntl
import gzip
import http.client
import json
import os
import secrets
import threading
import time
from collections.abc import Callable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from profiler import accumulate_usage, messages_usage, normalize_usage

# The APIs the harnesses speak, by the path's end, and where each reads the reasoning effort.
CHAT, RESPONSES, MESSAGES = "/chat/completions", "/responses", "/messages"
# The Messages API's token counting, which Claude Code asks before it hands the model a large file it read.
COUNT_TOKENS = "/messages/count_tokens"
# The bulk of a body, left out of the log: the conversation, the tools and the instructions.
BULK = {"messages", "input", "tools", "system", "instructions"}
HOP_BY_HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade", "proxy-connection", "host", "content-length"}
# The most times a request no response began for is sent again.
RESENDS = 3
# The one GET a harness makes (Hermes, for its model metadata, with no credential): OpenRouter's public
# model list, below its API root. It passes through with no credential; any other GET is refused.
MODELS = "/models"
# How Claude Code's Skill tool loads a skill (2.1.332): a user message of its own, one text part, the skill's
# base directory on this first line and its SKILL.md's body after, with the call's ``args`` filled in for
# $ARGUMENTS or else appended as "ARGUMENTS: <args>". On the Messages API it joins the user message that
# carries the call's result. ``args`` may quote the case's prompt.
SKILL_TOOL, SKILL_LOAD = "Skill", "Base directory for this skill: "


class Unanswered(Exception):
    """The connection broke before any byte of the response arrived."""


class Response(http.client.HTTPResponse):
    """Tells a response that never began (:class:`Unanswered`) from one that broke after it began."""

    def begin(self) -> None:
        try:
            first = self.fp.peek(1)
        except TimeoutError:
            raise  # the server may be at work on it
        except OSError as error:
            raise Unanswered(f"{type(error).__name__}: {error}") from error
        if not first:
            raise Unanswered("the server closed the connection without a response")
        super().begin()


@contextlib.contextmanager
def slot(slots: Path, count: int) -> Iterator[None]:
    """Holds one of ``count`` lock files in ``slots``, shared by every proxy on the machine, waiting for a free one."""
    slots.mkdir(parents=True, exist_ok=True)
    while True:
        for index in range(count):
            with (slots / f"{index}.lock").open("a") as file:
                try:
                    fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                yield
                return
        time.sleep(0.05)


def texts(content: Any) -> list[str]:
    """A message's or system field's texts: a string, or its text parts (no tool result's)."""
    return [content] if isinstance(content, str) else [part["text"] for part in content or [] if part.get("type") in {"text", "input_text"}]


def text(content: Any) -> str:
    return "\n\n".join(texts(content))


def bare(value: Any) -> Any:
    """``value`` without its cache markers, which a harness moves from request to request, and with a text
    content as its one text part, which a harness may send either way."""
    if isinstance(value, dict):
        return {name: bare([{"type": "text", "text": item}] if name == "content" and isinstance(item, str) else item) for name, item in value.items() if name != "cache_control"}
    return [bare(item) for item in value] if isinstance(value, list) else value


def tool_text(content: Any) -> str:
    """A tool result's content as sent: its text parts as they are, any other part (an image) as its JSON."""
    return content if isinstance(content, str) else "".join(part["text"] if part.get("type") in {"text", "input_text", "output_text"} else json.dumps(part) for part in content or [])


def added(sent: str, reported: str) -> list[str]:
    """The text a harness sent around a tool's reported output, which the sent text holds whole."""
    if sent == reported:
        return []
    if sent.endswith(reported):
        return [sent[: len(sent) - len(reported)]]
    if sent.startswith(reported):
        return [sent[len(reported):]]
    start = sent.index(reported)
    return [sent[:start], sent[start + len(reported):]]


def conversation(path: str, body: dict[str, Any], prompt: str, reported: dict[str, str], failed: bool) -> list[tuple[str, list[dict[str, Any]]]]:
    """A request's conversation, message by message: its key (what it is, to find the beginning two requests
    share), and the text the harness put there: a whole user, system or developer turn (its text parts
    joined; source its role); a text part of a user message that also carries the prompt (``prompt``, the
    part as sent) or tool results (text_in_user); and the text around a tool's ``reported`` output in its
    result (text_in_tool_result); a tool result as sent, when it does not hold the reported output (a harness
    truncating it) or, in a ``failed`` run, the harness never reported the call (tool_result_modified).
    """
    found = []
    for index, item in enumerate(conversation := items(path, body)):
        role, kind, content = item.get("role", ""), item.get("type", "message"), item.get("content")
        said: list[dict[str, Any]] = []
        results = []
        if kind in {"function_call_output", "custom_tool_call_output"}:
            results = [(item["call_id"], tool_text(item["output"]))]
        elif role == "tool":
            results = [(item["tool_call_id"], tool_text(content))]
        elif role in {"user", "system", "developer"} and kind == "message" and not (index == 0 and system_first(path, conversation)):
            parts = [] if isinstance(content, str) else [part for part in content or [] if part.get("type") == "tool_result"]
            results = [(part["tool_use_id"], tool_text(part.get("content"))) for part in parts]
            own = [part for part in texts(content) if not holds_prompt(path, conversation, index, part, prompt)]
            if parts or len(own) < len(texts(content)):
                said += [{"source": "text_in_user", "text": part} for part in own]
            elif own:
                said.append({"source": role, "text": "\n\n".join(own)})
        for call, sent in results:
            if call not in reported and not failed:
                raise RuntimeError(f"the harness sent a result of tool call {call}, which it never reported")
            if call not in reported or reported[call] not in sent:
                said.append({"source": "tool_result_modified", "text": sent, "tool_call_id": call})
                continue
            said += [{"source": "text_in_tool_result", "text": text, "tool_call_id": call} for text in added(sent, reported[call]) if text]
        found.append((json.dumps(bare(item), sort_keys=True), said))
    return found


def shared(one: list[str], other: list[str]) -> int:
    """How many messages two conversations begin with alike."""
    count = 0
    for a, b in zip(one, other):
        if a != b:
            break
        count += 1
    return count


def items(path: str, body: dict[str, Any]) -> list[dict[str, Any]]:
    """A request's conversation: the Responses API's input, the others' messages."""
    found = body["input"] if path.endswith(RESPONSES) else body["messages"]
    return [{"type": "message", "role": "user", "content": found}] if isinstance(found, str) else found


def system_first(path: str, conversation: list[dict[str, Any]]) -> bool:
    """Whether the conversation's first message is its system prompt: on chat completions and the Responses
    API (with no ``instructions``, Codex sends its own as a developer message), a system or developer one."""
    return not path.endswith(MESSAGES) and bool(conversation) and conversation[0].get("role") in {"system", "developer"}


def skill_load(path: str, conversation: list[dict[str, Any]], index: int, part: str) -> bool:
    """Whether text ``part`` of message ``index`` is a skill Claude Code's Skill tool loaded (SKILL_LOAD):
    on the Messages API, it begins with that line, in a user message carrying the result of a Skill call."""
    if not path.endswith(MESSAGES) or not part.startswith(SKILL_LOAD) or isinstance(content := conversation[index].get("content"), str):
        return False
    calls = {call["id"] for item in conversation if item.get("role") == "assistant" and isinstance(item.get("content"), list) for call in item["content"] if call.get("type") == "tool_use" and call.get("name") == SKILL_TOOL}
    return any(result.get("type") == "tool_result" and result.get("tool_use_id") in calls for result in content or [])


def holds_prompt(path: str, conversation: list[dict[str, Any]], index: int, part: str, prompt: str) -> bool:
    """Whether text ``part`` of message ``index`` is the case's ``prompt`` as the harness sent it: it holds
    the prompt and is no skill load (:func:`skill_load`), which may quote it."""
    return prompt in part and not skill_load(path, conversation, index, part)


def sent_prompt(path: str, body: dict[str, Any], prompt: str, first: bool) -> dict[str, Any]:
    """The system prompt, tools and user prompt a model request carries, as sent: the Messages API's
    ``system``, the Responses API's ``instructions``, and a first system or developer message
    (:func:`system_first`); the one text part of a user message that is the case's ``prompt`` as sent (:func:`holds_prompt`)."""
    conversation = items(path, body)
    parts = [text(body.get("system")), body.get("instructions") or "", text(conversation[0]["content"]) if system_first(path, conversation) else ""]
    user = [part for index, item in enumerate(conversation) if item.get("role") == "user" for part in texts(item.get("content")) if holds_prompt(path, conversation, index, part, prompt)]
    if len(user) > 1 or (first and not user):
        raise RuntimeError(f"a request of the harness carries {len(user)} user text parts holding the case's prompt, not one")
    return {"system": "\n\n".join(part for part in parts if part), "tools": body.get("tools") or [], **({"user": user[0]} if user else {})}


def pinned(path: str, body: dict[str, Any], provider: str, effort: str, max_output: int) -> dict[str, Any]:
    """``body`` with the provider, the reasoning effort and the output token ceiling set for ``path``'s API;
    a token count's with the provider alone."""
    body = {**body, "provider": {"order": [provider], "allow_fallbacks": False}}
    if path.endswith(COUNT_TOKENS):
        return body
    if path.endswith(MESSAGES):
        body["output_config"] = {**body.get("output_config", {}), "effort": effort}
        body["thinking"] = {"type": "adaptive"}
        body["max_tokens"] = max_output
    elif path.endswith((CHAT, RESPONSES)):
        if path.endswith(CHAT):
            body.pop("max_tokens", None)
            body["max_completion_tokens"] = max_output
        else:
            body["max_output_tokens"] = max_output
        body.pop("reasoning_effort", None)
        # The effort replaces any other way of sizing the reasoning (a token budget, on or off).
        kept = {name: value for name, value in body.get("reasoning", {}).items() if name not in {"effort", "max_tokens", "enabled"}}
        body["reasoning"] = {**kept, "effort": effort}
    else:
        raise ValueError(f"{path} is not a model API the proxy knows (chat completions, responses or messages)")
    return body


def events(text: str) -> list[dict[str, Any]]:
    """A streamed response's events: the JSON of each ``data:`` line, but the closing ``[DONE]``. A line ends at "\n", not
    at the other characters str.splitlines knows (U+0085, U+2028), which JSON may hold as they are."""
    return [json.loads(line[5:]) for line in text.split("\n") if line.startswith("data:") and line[5:].strip() not in {"", "[DONE]"}]


def answer(call: dict[str, Any], data: bytes) -> tuple[bool, list[dict[str, Any]]]:
    """A model call's response (``data``, its bytes as kept) read through the ``Content-Encoding`` and
    ``Content-Type`` its record in calls.jsonl (``call``) holds: whether it was streamed, and its events, or
    the one JSON body of a response that was not. A clear failure for any other encoding or type."""
    encoding, kind = call["content_encoding"], (call["content_type"] or "").split(";")[0].strip()
    if encoding == "gzip":
        data = gzip.decompress(data)
    elif encoding not in {None, "identity"}:
        raise RuntimeError(f"model call {call['call']:03d}'s response came with Content-Encoding {encoding}, which the proxy does not read")
    if kind == "text/event-stream":
        return True, events(data.decode())
    if kind == "application/json":
        return False, [json.loads(data)]
    raise RuntimeError(f"model call {call['call']:03d}'s response came with Content-Type {call['content_type']}, neither a stream (text/event-stream) nor JSON")


def reported(path: str, streamed: bool, found: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The usage a response to ``path``'s API reports (``found``, from :func:`answer`), in that API's terms,
    None when it reports none: a response not streamed, its body's; a streamed one, the Messages API's
    message_start usage as its last message_delta updates it, the Responses API's finished response's, the
    last chat completions chunk's. OpenRouter puts the call's cost in it (``cost``, USD)."""
    if not streamed:
        return found[0].get("usage")
    if path.endswith(MESSAGES):
        deltas = [event["usage"] for event in found if event.get("type") == "message_delta"]
        if not deltas:
            return None
        return {**next(event["message"]["usage"] for event in found if event.get("type") == "message_start"), **deltas[-1]}
    if path.endswith(RESPONSES):
        done = [event["response"]["usage"] for event in found if event.get("type") in {"response.completed", "response.incomplete"}]
    else:
        done = [event["usage"] for event in found if event.get("usage")]
    return done[-1] if done else None


def spent(raw: Path) -> tuple[dict[str, int], float]:
    """The tokens (normalize_usage's terms) and cost (USD) the provider reports for a run's model calls, from
    the proxy's record in ``raw`` (raw/model): each call it answered with success once, however often it was
    sent. A response whose stream broke on an error event, reporting no usage, counts none; any other without
    usage, or whose usage has no cost, fails."""
    total: dict[str, int] = {}
    cost = 0.0
    for line in (raw / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        call = json.loads(line)
        if "call" not in call or call["status"] >= 300:
            continue
        path = call["path"].split("?")[0]
        streamed, answered = answer(call, (raw / f"{call['call']:03d}.response").read_bytes())
        found = reported(path, streamed, answered)
        if found is None:
            if not any(event.get("type") in {"error", "response.failed"} or event.get("error") for event in answered):
                raise RuntimeError(f"model call {call['call']:03d} ({path}) was answered with success but its response reports no usage")
            continue
        if "cost" not in found:
            raise RuntimeError(f"model call {call['call']:03d} ({path}) reports usage without its cost")
        if path.endswith(MESSAGES):
            found_tokens = messages_usage(found["input_tokens"], found["output_tokens"], found.get("cache_read_input_tokens") or 0, found.get("cache_creation_input_tokens") or 0, (found.get("output_tokens_details") or {}).get("thinking_tokens"))
        else:
            found_tokens = normalize_usage(found)
        accumulate_usage(total, found_tokens)
        cost += found["cost"]
    return total, cost


class Server(ThreadingHTTPServer):
    """A thread per connection, and a listen backlog for a harness's concurrent calls: the default 5 resets
    the connections a burst of calls opens beyond it ("Connection reset by peer")."""

    daemon_threads = True
    request_queue_size = 128


class Proxy:
    """Serves on 127.0.0.1 while in its ``with``; ``base_url`` is OpenRouter's ``upstream`` API root through it."""

    def __init__(self, upstream: str, key: str, model: str, provider: str, effort: str, max_output: int, raw: Path, max_uploads: int, slots: Path) -> None:
        parts = urlsplit(upstream)
        if parts.scheme != "https":
            raise ValueError(f"OpenRouter's base_url must be https: {upstream}")
        self.host, self.root, self.provider, self.effort, self.max_output, self.log = parts.netloc, parts.path.rstrip("/"), provider, effort, max_output, raw / "calls.jsonl"
        self.model, self.key = model, key
        # The one credential the harness gets, good only here for this run: the proxy alone holds the key.
        self.token = f"taskbench-{secrets.token_hex(24)}"
        self.bodies = raw
        self.bodies.mkdir(parents=True)
        self.count = 0
        # Every model request in arrival order: when it came, its path and its body as sent.
        self.requests: list[tuple[float, str, dict[str, Any]]] = []
        if max_uploads < 1:
            raise ValueError(f"max_uploads must be at least 1, not {max_uploads}")
        self.max_uploads, self.slots = max_uploads, slots
        self.failure: str | None = None
        # Every answered model request's clock, in the order they ended: its number (call, the request's NNN), when its body was sent (started_at), when the
        # first event of its response (a line starting "data:" or "event:") arrived (first_event_at, null when
        # none did) and when its last byte did (ended_at). The run's model measures are these, for every harness.
        self.clocks: list[dict[str, float | None]] = []
        self.lock = threading.Lock()
        self.server = Server(("127.0.0.1", 0), self.handler())
        self.base_url = f"http://127.0.0.1:{self.server.server_port}{self.root}"

    def __enter__(self) -> Proxy:
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_: Any) -> None:
        self.server.shutdown()
        self.server.server_close()

    def fail(self, message: str) -> None:
        with self.lock:
            self.failure = self.failure or message

    def number(self, path: str, body: dict[str, Any], data: bytes) -> Path:
        """Numbers a model request in arrival order and keeps its body as sent; the stem its response is kept under."""
        with self.lock:
            self.count += 1
            self.requests.append((time.time(), path, body))
            stem = self.bodies / f"{self.count:03d}"
        stem.with_suffix(".request.json").write_bytes(data)
        return stem

    def setup(self, prompt: str) -> list[dict[str, Any]]:
        """Each version of the system prompt, tools and user prompt the requests carried (sent_prompt), once,
        when a request first carries it: ``part`` (system, tools or user), ``content``, ``at`` (when the
        request came) and ``first`` (the first request's)."""
        versions: list[dict[str, Any]] = []
        last: dict[str, Any] = {}
        for index, (at, path, body) in enumerate(self.requests):
            for part, content in sent_prompt(path, body, prompt, index == 0).items():
                if part not in last or content != last[part]:
                    last[part] = content
                    versions.append({"part": part, "content": content, "at": at, "first": index == 0})
        return versions

    def injected(self, prompt: str, reported: dict[str, str], failed: bool) -> list[dict[str, Any]]:
        """The text the harness put in its requests (:func:`conversation`), each once, when it first sent it:
        a request's messages after the beginning it shares with the earlier request it shares the most with
        (its conversation so far, which the harness may have rewritten). ``prompt`` is the user prompt as
        sent; ``reported``, each tool call's output as the harness reported it; ``failed``, whether the run failed."""
        seen: list[list[str]] = []
        turns = []
        for at, path, body in self.requests:
            messages = conversation(path, body, prompt, reported, failed)
            keys = [key for key, _ in messages]
            start = max((shared(keys, earlier) for earlier in seen), default=0)
            seen.append(keys)
            turns += [{"at": at, **said} for _, found in messages[start:] for said in found]
        return turns

    def record(self, entry: dict[str, Any]) -> None:
        with self.lock, self.log.open("a", encoding="utf-8") as log:
            log.write(json.dumps(entry) + "\n")

    def handler(self) -> type[BaseHTTPRequestHandler]:
        proxy = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_: Any) -> None:
                pass

            def handle(self) -> None:
                # A harness drops a kept-alive connection when it is done with it.
                with contextlib.suppress(ConnectionError):
                    super().handle()

            def refused(self, status: int, message: str, body: dict[str, Any] | None = None) -> None:
                """Answers a request the proxy does not send on, logged (``refused``); the run goes on."""
                proxy.record({"t": time.time(), "command": self.command, "path": self.path, "refused": message, **({} if body is None else {"body": {name: value for name, value in body.items() if name not in BULK}})})
                self.reply(status, json.dumps({"type": "error", "error": {"type": "not_found_error" if status == 404 else "authentication_error", "message": message}}).encode())

            def authorized(self) -> bool:
                if self.headers.get("Authorization") == f"Bearer {proxy.token}":
                    return True
                self.refused(401, "the request does not carry this run's token")
                return False

            def do_GET(self) -> None:
                if self.path.split("?")[0] != f"{proxy.root}{MODELS}":
                    self.refused(404, f"GET {self.path} is not served here; the only GET is {proxy.root}{MODELS}")
                    return
                self.forward(None)

            def do_POST(self) -> None:
                raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                if not self.authorized():
                    return
                try:
                    body = pinned(self.path.split("?")[0], json.loads(raw), proxy.provider, proxy.effort, proxy.max_output)
                except ValueError as error:
                    proxy.fail(f"the proxy refused POST {self.path}: {error}")
                    self.reply(400, json.dumps({"error": {"message": str(error)}}).encode())
                    return
                if body.get("model") != proxy.model:
                    self.refused(404, f"model {body.get('model')!r} is not available here; the only model is {proxy.model!r}", body)
                    return
                self.forward(body, self.path.split("?")[0].endswith(COUNT_TOKENS))

            def reply(self, status: int, data: bytes) -> None:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def forward(self, body: dict[str, Any] | None, counting: bool = False) -> None:
                """``body`` is a POST's, None for a GET; ``counting``, a token count's, which is no model request."""
                started = time.time()
                encoded = None if body is None else json.dumps(body).encode()
                stem = None if body is None or counting else proxy.number(self.path.split("?")[0], body, encoded)
                data = None if encoded is None else gzip.compress(encoded)
                headers = {name: value for name, value in self.headers.items() if name.lower() not in HOP_BY_HOP | {"content-encoding", "authorization", "x-api-key"}}
                if body is not None:
                    headers["Content-Encoding"] = "gzip"
                    headers["Authorization"] = f"Bearer {proxy.key}"
                upstream, sent, resent = None, None, []
                # The harness may hang up before the stream ends (codex does once it has the response's last event).
                # That is the harness's choice, not a failed call: the rest goes unwritten, but the response is still
                # read to its end, so an upstream failure still fails the run.
                client_closed = False

                def to_client(send: Callable[[], object]) -> None:
                    nonlocal client_closed
                    if client_closed:
                        return
                    try:
                        send()
                        self.wfile.flush()
                    except ConnectionError:
                        client_closed = self.close_connection = True

                try:
                    while True:
                        upstream = http.client.HTTPSConnection(proxy.host, timeout=600)
                        upstream.response_class = Response
                        try:
                            with slot(proxy.slots, proxy.max_uploads):
                                upstream.request(self.command, self.path, body=data, headers=headers)
                            sent = time.time()
                            response = upstream.getresponse()
                            break
                        except (OSError, Unanswered) as error:
                            # Sent again only if it broke while sending, or before any byte of a response (Unanswered).
                            if (isinstance(error, OSError) and sent is not None) or len(resent) == RESENDS:
                                raise
                            upstream.close()
                            resent.append(f"{type(error).__name__}: {error}")
                            sent = None
                    self.send_response(response.status)
                    for name, value in response.getheaders():
                        if name.lower() not in HOP_BY_HOP:
                            self.send_header(name, value)
                    self.send_header("Transfer-Encoding", "chunked")
                    to_client(self.end_headers)
                    excerpt = b""
                    first_event = None
                    with open(os.devnull if stem is None else stem.with_suffix(".response"), "wb") as kept:
                        while chunk := response.read1(65536):
                            if first_event is None and (b"data:" in chunk or b"event:" in chunk):
                                first_event = time.time()
                            kept.write(chunk)
                            to_client(lambda: self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk)))  # noqa: B023
                            if response.status >= 300 and len(excerpt) < 2000:
                                excerpt += chunk
                    to_client(lambda: self.wfile.write(b"0\r\n\r\n"))
                    ended = time.time()
                except Exception as error:
                    if body is not None:
                        failed = time.time()
                        # What the failed request was, for finding why: its size and headers (no credentials),
                        # and how long its upstream connection sat waiting since the request went out.
                        proxy.record({
                            "t": started, "path": self.path, "failed": f"{type(error).__name__}: {error}", "seconds": failed - started,
                            "bytes": len(data), "idle_seconds": None if sent is None else failed - sent, "resent": resent,
                            "headers": {name: value for name, value in headers.items() if name.lower() != "authorization"},
                            "body": {name: value for name, value in body.items() if name not in BULK},
                        })
                        proxy.fail(f"POST {self.path} failed in the proxy: {type(error).__name__}: {error}")
                    raise
                finally:
                    if upstream is not None:
                        upstream.close()
                if body is None:
                    return
                if counting:
                    proxy.record({"t": started, "path": self.path, "status": response.status, "count_tokens": True, "resent": resent, "body": {name: value for name, value in body.items() if name not in BULK}})
                    if response.status != 404:
                        proxy.fail(f"OpenRouter answered POST {self.path} with {response.status}, not with the 404 that is known to cost nothing: {excerpt[:2000].decode(errors='replace')}")
                    return
                clock = {"call": int(stem.name), "started_at": sent, "first_event_at": first_event, "ended_at": ended}
                with proxy.lock:
                    proxy.clocks.append(clock)
                proxy.record({
                    "t": started, **clock, "path": self.path, "status": response.status, "generation_id": response.getheader("x-generation-id"),
                    "content_type": response.getheader("Content-Type"), "content_encoding": response.getheader("Content-Encoding"),
                    "client_closed": client_closed, "resent": resent,
                    "body": {name: value for name, value in body.items() if name not in BULK},
                })
                if response.status >= 300:
                    proxy.fail(f"OpenRouter answered POST {self.path} with {response.status}: {excerpt[:2000].decode(errors='replace')}")

        return Handler
