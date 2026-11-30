"""Every run in outputs/, live, in the browser: a local server on 127.0.0.1 and a free port, then opened.

    ./run.sh view

The page (view.html, no CDN) shows a grid of task case × model × harness, and each run's complete
input, trace, result and workspace when its cell is clicked. Every request reads outputs/ afresh, so
runs a sweep finishes appear as it goes. The server binds to localhost only and serves nothing but
the page and the runs under outputs/.

    GET /                                   the page
    GET /api/runs                           one line per run, for the grid
    GET /api/run?run=<folder>               a run's result.json, transcript.json, workspace file list and log
    GET /api/file?run=<folder>&path=<file>  one workspace file, as text
"""

import json
import subprocess
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from run import OUTPUTS

HERE = Path(__file__).resolve().parent
# Workspace files up to this size can be read inline; larger ones, and binary ones, are only listed.
INLINE_BYTES = 64 * 1024
# Each result.json's grid line, kept while the file is unchanged.
LINES: dict[Path, tuple[float, dict]] = {}


class Refused(Exception):
    def __init__(self, status: HTTPStatus, message: str) -> None:
        super().__init__(message)
        self.status = status


def inside(base: Path, relative: str) -> Path:
    """``relative`` under ``base``, refused when it leads anywhere else."""
    path = (base / relative).resolve()
    if not path.is_relative_to(base.resolve()):
        raise Refused(HTTPStatus.FORBIDDEN, f"{relative} is outside {base}")
    return path


def run_folder(run: str) -> Path:
    home = inside(OUTPUTS, run)
    if not (home / "result.json").is_file():
        raise Refused(HTTPStatus.NOT_FOUND, f"no run at {run}")
    return home


def runs() -> list[dict]:
    lines = []
    for path in sorted(OUTPUTS.glob("*/*/*/*/result.json")):
        mtime = path.stat().st_mtime
        if path not in LINES or LINES[path][0] != mtime:
            result = json.loads(path.read_text(encoding="utf-8"))
            line = {
                "run": str(path.parent.relative_to(OUTPUTS)), "task": result["plugin"], "case": result["case"], "model": result["model"], "harness": result["harness"],
                "outcome": "error" if result["error"] is not None else "right" if result["correct"] else "wrong",
                "latency": result["latency_seconds"], "cost": result["cost"],
            }
            LINES[path] = (mtime, line)
        lines.append(LINES[path][1])
    return lines


def run_detail(run: str) -> dict:
    home = run_folder(run)
    result = json.loads((home / "result.json").read_text(encoding="utf-8"))
    workspace = home / "workspace"
    files = [{"path": str(path.relative_to(workspace)), "size": path.stat().st_size} for path in sorted(workspace.rglob("*")) if path.is_file() and not path.is_symlink()]
    log = OUTPUTS / "logs" / result["plugin"] / home.parent.name / result["harness"] / "run.log"
    return {
        "result": result,
        "transcript": json.loads((home / "transcript.json").read_text(encoding="utf-8")),
        "files": files,
        "inline_bytes": INLINE_BYTES,
        "log": log.read_text(encoding="utf-8", errors="replace") if log.is_file() else None,
    }


def workspace_file(run: str, name: str) -> str:
    path = inside(run_folder(run) / "workspace", name)
    if not path.is_file():
        raise Refused(HTTPStatus.NOT_FOUND, f"no file {name} in {run}")
    if path.stat().st_size > INLINE_BYTES:
        raise Refused(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, f"{name} is over {INLINE_BYTES} bytes")
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise Refused(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, f"{name} is not UTF-8 text") from None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlparse(self.path)
        query = {name: values[0] for name, values in parse_qs(url.query).items()}
        try:
            if url.path == "/":
                self.send(HTTPStatus.OK, "text/html; charset=utf-8", (HERE / "view.html").read_bytes())
            elif url.path == "/api/runs":
                self.json(runs())
            elif url.path == "/api/run":
                self.json(run_detail(self.param(query, "run")))
            elif url.path == "/api/file":
                self.send(HTTPStatus.OK, "text/plain; charset=utf-8", workspace_file(self.param(query, "run"), self.param(query, "path")).encode())
            else:
                raise Refused(HTTPStatus.NOT_FOUND, f"no page {url.path}")
        except Refused as refused:
            self.send(refused.status, "text/plain; charset=utf-8", f"{refused}\n".encode())

    @staticmethod
    def param(query: dict[str, str], name: str) -> str:
        if name not in query:
            raise Refused(HTTPStatus.BAD_REQUEST, f"{name}= is required")
        return query[name]

    def json(self, value: object) -> None:
        self.send(HTTPStatus.OK, "application/json", json.dumps(value).encode())

    def send(self, status: HTTPStatus, kind: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        pass


def main() -> int:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Viewing {OUTPUTS} at {url} (Ctrl-C stops it)", flush=True)
    subprocess.run(["open", url], check=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit(f"view takes no arguments, not {' '.join(sys.argv[1:])}")
    sys.exit(main())
