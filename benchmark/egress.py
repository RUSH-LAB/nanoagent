"""The one way out of a harness's sandbox to the internet: a local proxy that lets through only a run's
allowed hosts.

A harness's sandbox (harnesses.coding_environment) denies every network connection but to localhost,
DNS included, so the harness reaches its model through the run's model proxy (proxy.py) on 127.0.0.1
and nothing else directly. A use case that needs the internet lists its hosts (``"hosts"`` in
use-cases/NNN.json, plugins.use_cases); the harness gets this proxy as HTTPS_PROXY and HTTP_PROXY, and
it tunnels (CONNECT) or forwards (a plain HTTP request) to exactly those hostnames. Any other host is
answered 403 with the reason in its body, so a blocked request fails visibly in the agent's tool. Hosts
are matched by name, not by address: macOS's sandbox filters a connection only by localhost or any, and
an allowed host's addresses change from one lookup to the next. Every request is logged to
``raw/egress.jsonl``: when, the host and port, and whether it was let through.
"""

from __future__ import annotations

import json
import select
import socket
import threading
import time
from collections.abc import Iterable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

TUNNEL_IDLE = 300.0


class Egress:
    """Serves on 127.0.0.1 while in its ``with``; ``url`` is the proxy, letting through only ``hosts``."""

    def __init__(self, hosts: Iterable[str], log: Path) -> None:
        self.hosts = frozenset(host.lower() for host in hosts)
        self.log, self.lock = log, threading.Lock()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self.handler())
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def __enter__(self) -> Egress:
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_: Any) -> None:
        self.server.shutdown()
        self.server.server_close()

    def allowed(self, method: str, host: str, port: int) -> bool:
        allowed = host.lower() in self.hosts
        with self.lock, self.log.open("a", encoding="utf-8") as log:
            log.write(json.dumps({"at": time.time(), "method": method, "host": host, "port": port, "allowed": allowed}) + "\n")
        return allowed

    def handler(self) -> type[BaseHTTPRequestHandler]:
        egress = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_: Any) -> None:
                pass

            def refuse(self, host: str) -> None:
                body = f"network access to {host} is not allowed in this run: only {', '.join(sorted(egress.hosts)) or 'no host'}\n".encode()
                self.send_response(403, "Forbidden by the benchmark")
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)
                self.close_connection = True

            def do_CONNECT(self) -> None:
                host, _, port = self.path.rpartition(":")
                if not egress.allowed("CONNECT", host, int(port)):
                    return self.refuse(host)
                with socket.create_connection((host, int(port)), timeout=30) as upstream:
                    self.send_response(200, "Connection established")
                    self.end_headers()
                    sockets = [self.connection, upstream]
                    while True:
                        ready, _, _ = select.select(sockets, [], [], TUNNEL_IDLE)
                        if not ready:
                            break
                        for source in ready:
                            data = source.recv(65536)
                            if not data:
                                self.close_connection = True
                                return
                            (upstream if source is self.connection else self.connection).sendall(data)
                self.close_connection = True

            def forward(self) -> None:
                parts = urlsplit(self.path)
                host, port = parts.hostname or "", parts.port or 80
                if parts.scheme != "http" or not egress.allowed(self.command, host, port):
                    return self.refuse(host or self.path)
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length) if length else b""
                headers = "".join(f"{name}: {value}\r\n" for name, value in self.headers.items() if name.lower() not in {"proxy-connection", "connection", "keep-alive"})
                target = parts.path + (f"?{parts.query}" if parts.query else "") or "/"
                with socket.create_connection((host, port), timeout=30) as upstream:
                    upstream.sendall(f"{self.command} {target} HTTP/1.1\r\n{headers}Connection: close\r\n\r\n".encode() + body)
                    while data := upstream.recv(65536):
                        self.wfile.write(data)
                self.close_connection = True

            do_GET = do_POST = do_PUT = do_DELETE = do_HEAD = do_PATCH = do_OPTIONS = forward

        return Handler
