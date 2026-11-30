"""The one place every harness's model calls take their provider and reasoning effort: a local forwarding
proxy that run.py starts for each run and points every harness's OpenRouter base URL at.

Each request goes to OpenRouter unchanged but for two settings in its JSON body: the provider
(``{"order": [provider], "allow_fallbacks": false}``) and the reasoning effort, in the field the
request's API reads it from (``reasoning.effort`` on chat completions and the Responses API;
``output_config.effort`` with adaptive thinking on the Anthropic messages API, which ignores
``reasoning``). The body goes gzipped (``Content-Encoding: gzip``, which OpenRouter decodes on all three APIs).
The response, streamed or not, goes back byte for byte as it arrives.

Large uploads from this machine sometimes arrive corrupted. On 2026-11-30, over Wi-Fi, 1 to 8 in 100
uploads of 200-400 KB, to OpenRouter, OpenAI and Anthropic alike and from curl as from Python, did; none
of 20 KB did. TLS catches it: the server answers the bad record with an alert ("bad record mac") and drops
the connection before it reads the request. So the proxy keeps uploads small (gzip) and few at once
(``max_uploads`` across every run on the machine, through lock files in ``slots``). A request whose
connection breaks before any byte of a response arrives was never answered, so it is sent again on a new
connection, up to :data:`RESENDS` times, each one logged (``resent``). A break after a response began
is never re-sent.

Every model request is logged to ``requests.jsonl`` as sent (its body without the conversation, tools
and instructions), with OpenRouter's status and generation id. A model request OpenRouter does not answer with success,
or that breaks on the way, fails the run (:attr:`Proxy.failure`); a POST to any other path is
refused. Other requests (a GET of the model list) pass through unchanged.
"""

from __future__ import annotations

import contextlib
import fcntl
import gzip
import http.client
import json
import threading
import time
from collections.abc import Callable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

# The APIs the harnesses speak, by the path's end, and where each reads the reasoning effort.
CHAT, RESPONSES, MESSAGES = "/chat/completions", "/responses", "/messages"
# The bulk of a body, left out of the log: the conversation, the tools and the instructions.
BULK = {"messages", "input", "tools", "system", "instructions"}
HOP_BY_HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade", "proxy-connection", "host", "content-length"}
# The most times a request no response began for is sent again.
RESENDS = 3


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


def pinned(path: str, body: dict[str, Any], provider: str, effort: str) -> dict[str, Any]:
    """``body`` with the provider and the reasoning effort set for ``path``'s API."""
    body = {**body, "provider": {"order": [provider], "allow_fallbacks": False}}
    if path.endswith(MESSAGES):
        body["output_config"] = {**body.get("output_config", {}), "effort": effort}
        body["thinking"] = {"type": "adaptive"}
    elif path.endswith((CHAT, RESPONSES)):
        body.pop("reasoning_effort", None)
        # The effort replaces any other way of sizing the reasoning (a token budget, on or off).
        kept = {name: value for name, value in body.get("reasoning", {}).items() if name not in {"effort", "max_tokens", "enabled"}}
        body["reasoning"] = {**kept, "effort": effort}
    else:
        raise ValueError(f"{path} is not a model API the proxy knows (chat completions, responses or messages)")
    return body


class Server(ThreadingHTTPServer):
    """A thread per connection, and a listen backlog for a harness's concurrent calls: the default 5 resets
    the connections a burst of calls opens beyond it ("Connection reset by peer")."""

    daemon_threads = True
    request_queue_size = 128


class Proxy:
    """Serves on 127.0.0.1 while in its ``with``; ``base_url`` is OpenRouter's ``upstream`` API root through it."""

    def __init__(self, upstream: str, provider: str, effort: str, log: Path, max_uploads: int, slots: Path) -> None:
        parts = urlsplit(upstream)
        if parts.scheme != "https":
            raise ValueError(f"OpenRouter's base_url must be https: {upstream}")
        self.host, self.root, self.provider, self.effort, self.log = parts.netloc, parts.path.rstrip("/"), provider, effort, log
        if max_uploads < 1:
            raise ValueError(f"max_uploads must be at least 1, not {max_uploads}")
        self.max_uploads, self.slots = max_uploads, slots
        self.failure: str | None = None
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

            def do_GET(self) -> None:
                self.forward(None)

            def do_POST(self) -> None:
                raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                try:
                    body = pinned(self.path.split("?")[0], json.loads(raw), proxy.provider, proxy.effort)
                except ValueError as error:
                    proxy.fail(f"the proxy refused POST {self.path}: {error}")
                    self.reply(400, json.dumps({"error": {"message": str(error)}}).encode())
                    return
                self.forward(body)

            def reply(self, status: int, data: bytes) -> None:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def forward(self, body: dict[str, Any] | None) -> None:
                started = time.time()
                data = None if body is None else gzip.compress(json.dumps(body).encode())
                headers = {name: value for name, value in self.headers.items() if name.lower() not in HOP_BY_HOP | {"content-encoding"}}
                if body is not None:
                    headers["Content-Encoding"] = "gzip"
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
                    while chunk := response.read1(65536):
                        to_client(lambda: self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk)))  # noqa: B023
                        if response.status >= 300 and len(excerpt) < 2000:
                            excerpt += chunk
                    to_client(lambda: self.wfile.write(b"0\r\n\r\n"))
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
                proxy.record({
                    "t": started, "path": self.path, "status": response.status, "generation_id": response.getheader("x-generation-id"),
                    "client_closed": client_closed, "resent": resent,
                    "body": {name: value for name, value in body.items() if name not in BULK},
                })
                if response.status >= 300:
                    proxy.fail(f"OpenRouter answered POST {self.path} with {response.status}: {excerpt[:2000].decode(errors='replace')}")

        return Handler
