"""Every run in outputs/, live, in the browser: a local server on 127.0.0.1 and a free port, then opened.

    ./run.sh view

The page (viewer/, built with the Astryx design system into viewer/dist/ by install.sh, no CDN) shows
a grid of task case × model × harness, and a run's task, trace, output, check and efficiency when its
cell is clicked. Every request reads outputs/ afresh, so runs a sweep finishes appear as it goes. The
server binds to localhost only and serves nothing but the page and the runs under outputs/.

    GET /                       the page
    GET /<file>                 the page's script, styles and fonts, from viewer/dist/
    GET /api/runs               one line per run, for the grid
    GET /api/run?run=<folder>   one run, as the page shows it
"""

import json
import subprocess
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import plugins
from run import OUTPUTS

PAGE = Path(__file__).resolve().parent / "viewer" / "dist"
# What the built page is made of; viewer/build.mjs writes nothing else.
TYPES = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".woff2": "font/woff2"}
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
    """The run's task (its system prompt, user message and skill, word for word), trace, output, check and
    efficiency, and nothing else."""
    home = run_folder(run)
    r = json.loads((home / "result.json").read_text(encoding="utf-8"))
    transcript = json.loads((home / "transcript.json").read_text(encoding="utf-8"))
    return {
        "task": r["plugin"], "case": r["case"], "model": r["model"], "harness": r["harness"],
        "system": r["system_prompt"], "prompt": r["prompt"], "skill": r["skill"],
        "trace": [message for message in transcript if message["role"] != "user"],
        "output": r["output"], "refused": r["refused"], "error": r["error"],
        "outcome": "error" if r["error"] is not None else "right" if r["correct"] else "wrong",
        # run.py's judge calls verify_task in the plugin's verifier package, with the reference it pinned, if any.
        "verifier": f"{plugins.plugin_root(r['plugin']).relative_to(plugins.ROOT)}/verifier/", "verifier_call": f'verify_task("{r["task"]}", ...)', "verdict": r["verdict"], "reference": r["reference"],
        "efficiency": {
            "latency": r["latency_seconds"], "model": r["model_seconds"], "tools": r["tools_seconds"], "overhead": r["overhead_seconds"],
            "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"], "cost": r["cost"],
        },
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlparse(self.path)
        query = {name: values[0] for name, values in parse_qs(url.query).items()}
        try:
            if url.path == "/":
                self.send(HTTPStatus.OK, "text/html; charset=utf-8", (PAGE / "index.html").read_bytes())
            elif url.path == "/api/runs":
                self.json(runs())
            elif url.path == "/api/run":
                self.json(run_detail(self.param(query, "run")))
            else:
                path = inside(PAGE, url.path.lstrip("/"))
                if not path.is_file() or path.suffix not in TYPES:
                    raise Refused(HTTPStatus.NOT_FOUND, f"no page {url.path}")
                self.send(HTTPStatus.OK, TYPES[path.suffix], path.read_bytes())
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
    if not (PAGE / "index.html").is_file():
        raise SystemExit(f"view: no built page at {PAGE}; run bash install.sh")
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
