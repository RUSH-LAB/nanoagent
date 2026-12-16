"""Every run in outputs/ (view.yaml's outputs), live, in the browser: a local server on 127.0.0.1 and a free port, then opened.

    ./run.sh view [outputs=<folder>]

The page (viewer/, built with the Astryx design system into viewer/dist/ by install.sh, no CDN) shows
a grid of task / use case × model × harness, and a run's result.json groups (given, result, workspace,
efficiency) and transcript.json's entries when its cell is clicked, each labelled by its field or entry
type. Every request reads the folder afresh, so runs a sweep finishes appear as it goes. A run is current when its task_code_hash is the one its
tasks/<category>/<plugin>/ folder has now (plugins.task_code_hash) and its benchmark_version the benchmark's version now
(plugins.benchmark_version); only current runs are served, never those of older task code or another benchmark version. The server
binds to localhost only and serves nothing but the page and the runs under the folder. A result.json without the fields the page shows (one written before
them) is left out, with one line in the log saying so.

    GET /                       the page
    GET /<file>                 the page's script, styles and fonts, from viewer/dist/
    GET /api/runs               one line per current run, for the grid
    GET /api/run?run=<folder>   one run, as the page shows it

A run is a folder of its own, outputs/task-<plugin>--task-code-hash-<8 hex>--benchmark-version-<version>--case-<case>--harness-<harness>--model-<model>--started-at-<start>/
(run.run_prefix); the server reads what a run is from its result.json, never from the folder's name.
"""

import json
import subprocess
import sys
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from omegaconf import MISSING
from slimconfig import Config, load_config

import plugins
from run import ENTRY_TYPES

HERE = Path(__file__).resolve().parent
PAGE = HERE / "viewer" / "dist"
# What the built page is made of; viewer/build.mjs writes nothing else.
TYPES = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".woff2": "font/woff2"}
# The result.json fields the page shows; a run without all of them is left out.
FIELDS = ("run", "given", "result", "workspace", "efficiency")
# Each result.json's grid line (None when it is left out), kept while the file is unchanged.
LINES: dict[Path, tuple[float, dict | None]] = {}


@dataclass
class ViewConfig(Config):
    # The runs' folder, relative to the project root unless absolute.
    outputs: str = MISSING
    # The tasks whose runs it shows; empty shows every task's.
    tasks: list[str] = MISSING


# Set by main from view.yaml.
OUTPUTS = Path()
TASKS: set[str] = set()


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


def read(path: Path) -> dict | None:
    """The run's result.json, or None, logged once, when it lacks a field the page shows."""
    result = json.loads(path.read_text(encoding="utf-8"))
    missing = [name for name in FIELDS if name not in result]
    if missing:
        print(f"view: skipping {path.relative_to(OUTPUTS)}: written before the page's fields (no {', '.join(missing)})", flush=True)
        return None
    return result


def outcome(result: dict) -> str:
    return "error" if result["result"]["check"] is None else "right" if result["result"]["check"]["correct"] else "wrong"


def runs() -> dict:
    """Every current run's line: its task's code hash and the benchmark version, worked out once for all runs."""
    hashes, version = plugins.task_code_hashes(), plugins.benchmark_version()
    lines = []
    for path in sorted(OUTPUTS.glob("*/result.json")):
        mtime = path.stat().st_mtime
        if path not in LINES or LINES[path][0] != mtime:
            result = read(path)
            line = result and {
                "run": path.parent.name, "task": result["run"]["task"], "case": result["run"]["case"], "model": result["run"]["model"], "harness": result["run"]["harness"],
                "task_code_hash": result["run"]["task_code_hash"], "benchmark_version": result["run"]["benchmark_version"], "started_at": result["run"]["started_at"],
                "outcome": outcome(result), "latency": result["efficiency"]["seconds"]["total"], "cost": result["efficiency"]["cost_usd"],
            }
            LINES[path] = (mtime, line)
        line = LINES[path][1]
        if line is not None and (not TASKS or line["task"] in TASKS) and hashes.get(line["task"]) == line["task_code_hash"] and line["benchmark_version"] == version:
            lines.append(line)
    return {"runs": lines}


def current(task: str, task_code_hash: str, benchmark_version: str) -> bool:
    """Whether a run is of its task's current code and the benchmark's current version: only those are shown;
    a run of older task code, of another benchmark version, or of a task no longer in tasks/, is not."""
    return (not TASKS or task in TASKS) and task in plugins.task_names() and task_code_hash == plugins.task_code_hash(task) and benchmark_version == plugins.benchmark_version()


def run_detail(run: str) -> dict:
    """The run, when current: its folder, its task's folder in tasks/, result.json's groups as written, transcript.json's entries and model_calls,
    and run.ENTRY_TYPES, every type an entry may have and its group."""
    home = inside(OUTPUTS, run)
    if not (home / "result.json").is_file() or (r := read(home / "result.json")) is None:
        raise Refused(HTTPStatus.NOT_FOUND, f"no run at {run}")
    if not current(r["run"]["task"], r["run"]["task_code_hash"], r["run"]["benchmark_version"]):
        raise Refused(HTTPStatus.NOT_FOUND, f"{run} is a run of older task code or another benchmark version than the current")
    transcript = json.loads((home / "transcript.json").read_text(encoding="utf-8"))
    return {
        "folder": home.name, "task_folder": plugins.task_folder(r["run"]["task"]).relative_to(plugins.ROOT).as_posix(),
        **{name: r[name] for name in FIELDS}, "entries": transcript["entries"], "model_calls": transcript["model_calls"],
        "entry_types": ENTRY_TYPES,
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


def main(config: ViewConfig) -> int:
    global OUTPUTS, TASKS
    OUTPUTS = plugins.ROOT / config.outputs
    TASKS = set(config.tasks)
    if missing := sorted(TASKS - set(plugins.task_names())):
        raise SystemExit(f"view: no such task in tasks/: {', '.join(missing)}")
    if not (PAGE / "index.html").is_file():
        raise SystemExit(f"view: no built page at {PAGE}; run bash install.sh")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Viewing {OUTPUTS} at {url} (Ctrl-C stops it)", flush=True)
    # On Linux (and WSL2, whose localhost the Windows browser reaches) the URL above is opened by hand.
    if sys.platform == "darwin":
        subprocess.run(["open", url], check=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(load_config(ViewConfig, [str(HERE / "view.yaml"), *sys.argv[1:]])))
