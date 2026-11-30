"""The one place every harness's model calls take their provider and reasoning effort: a local forwarding
proxy that run.py starts for each run and points every harness's OpenRouter base URL at.

Each request goes to OpenRouter unchanged but for two settings in its JSON body: the provider
(``{"order": [provider], "allow_fallbacks": false}``) and the reasoning effort, in the field the
request's API reads it from (``reasoning.effort`` on chat completions and the Responses API;
``output_config.effort`` with adaptive thinking on the Anthropic messages API, which ignores
``reasoning``). The response, streamed or not, goes back byte for byte as it arrives.

Every model request is logged to ``requests.jsonl`` as sent (its body without the conversation, tools
and instructions), with OpenRouter's status and generation id. A model request OpenRouter does not answer with success,
or that breaks on the way, fails the run (:attr:`Proxy.failure`); a POST to any other path is
refused. Other requests (a GET of the model list) pass through unchanged.
"""

from __future__ import annotations

import contextlib
import http.client
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

# The APIs the harnesses speak, by the path's end, and where each reads the reasoning effort.
CHAT, RESPONSES, MESSAGES = "/chat/completions", "/responses", "/messages"
# The bulk of a body, left out of the log: the conversation, the tools and the instructions.
BULK = {"messages", "input", "tools", "system", "instructions"}
HOP_BY_HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade", "proxy-connection", "host", "content-length"}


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

    def __init__(self, upstream: str, provider: str, effort: str, log: Path) -> None:
        parts = urlsplit(upstream)
        if parts.scheme != "https":
            raise ValueError(f"OpenRouter's base_url must be https: {upstream}")
        self.host, self.root, self.provider, self.effort, self.log = parts.netloc, parts.path.rstrip("/"), provider, effort, log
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
                data = None if body is None else json.dumps(body).encode()
                headers = {name: value for name, value in self.headers.items() if name.lower() not in HOP_BY_HOP}
                upstream = http.client.HTTPSConnection(proxy.host, timeout=600)
                sent = None
                try:
                    upstream.request(self.command, self.path, body=data, headers=headers)
                    sent = time.time()
                    response = upstream.getresponse()
                    self.send_response(response.status)
                    for name, value in response.getheaders():
                        if name.lower() not in HOP_BY_HOP:
                            self.send_header(name, value)
                    self.send_header("Transfer-Encoding", "chunked")
                    self.end_headers()
                    excerpt = b""
                    while chunk := response.read1(65536):
                        self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                        self.wfile.flush()
                        if response.status >= 300 and len(excerpt) < 2000:
                            excerpt += chunk
                    self.wfile.write(b"0\r\n\r\n")
                except Exception as error:
                    if body is not None:
                        failed = time.time()
                        # What the failed request was, for finding why: its size and headers (no credentials),
                        # and how long its upstream connection sat waiting since the request went out.
                        proxy.record({
                            "t": started, "path": self.path, "failed": f"{type(error).__name__}: {error}", "seconds": failed - started,
                            "bytes": len(data), "idle_seconds": None if sent is None else failed - sent,
                            "headers": {name: value for name, value in headers.items() if name.lower() != "authorization"},
                            "body": {name: value for name, value in body.items() if name not in BULK},
                        })
                        proxy.fail(f"POST {self.path} failed in the proxy: {type(error).__name__}: {error}")
                    raise
                finally:
                    upstream.close()
                if body is None:
                    return
                proxy.record({
                    "t": started, "path": self.path, "status": response.status, "generation_id": response.getheader("x-generation-id"),
                    "body": {name: value for name, value in body.items() if name not in BULK},
                })
                if response.status >= 300:
                    proxy.fail(f"OpenRouter answered POST {self.path} with {response.status}: {excerpt[:2000].decode(errors='replace')}")

        return Handler
