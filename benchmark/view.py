"""Every run in outputs/ (view.yaml's outputs), live, in the browser: a local server on 127.0.0.1 and a free port, then opened.

    ./run.sh view [outputs=<folder>]

The page (viewer/, built with the Astryx design system into viewer/dist/ by install.sh, no CDN) shows
a grid of task / use case × model × harness, and a run's task (system prompt as configured and as sent,
the tools sent, prompt, skill), trace,
output, check and efficiency when its cell is clicked. Every request reads the folder afresh, so runs a
sweep finishes appear as it goes. A plugin's current version is the code hash its tasks/<plugin>/
folder has now (plugins.codehash); the grid shows runs of other hashes only when asked. The server
binds to localhost only and serves nothing but the page and the runs under the folder. A result.json without the fields the page shows (one written before
them) is left out, with one line in the log saying so.

    GET /                       the page
    GET /<file>                 the page's script, styles and fonts, from viewer/dist/
    GET /api/runs               each plugin's current code hash, and one line per run, for the grid
    GET /api/run?run=<folder>   one run, as the page shows it

A run is a folder of its own, outputs/<plugin>-<codehash>-<usecase>-<harness>-<model>-<start>/; the
server reads what a run is from its result.json, never from the folder's name.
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

HERE = Path(__file__).resolve().parent
PAGE = HERE / "viewer" / "dist"
# What the built page is made of; viewer/build.mjs writes nothing else.
TYPES = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".woff2": "font/woff2"}
# The result.json fields the page shows; a run without all of them is left out.
FIELDS = (
    "plugin", "codehash", "use_case", "harness", "model", "started_at", "system_prompt", "tools", "prompt", "skill_name", "skill", "verifier",
    "expected", "check", "workspace", "output", "refused", "error",
    "latency_seconds", "model_seconds", "tools_seconds", "overhead_seconds", "input_tokens", "output_tokens", "cost",
)
# Each result.json's grid line (None when it is left out), kept while the file is unchanged.
LINES: dict[Path, tuple[float, dict | None]] = {}


@dataclass
class ViewConfig(Config):
    # The runs' folder, relative to the project root unless absolute.
    outputs: str = MISSING


# Set by main from view.yaml.
OUTPUTS = Path()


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
    return "error" if result["error"] is not None else "right" if result["check"]["correct"] else "wrong"


def use_case(result: dict) -> str:
    """The use case's number: 001 for use-cases/001.json."""
    return Path(result["use_case"]).stem


def runs() -> dict:
    lines = []
    for path in sorted(OUTPUTS.glob("*/result.json")):
        mtime = path.stat().st_mtime
        if path not in LINES or LINES[path][0] != mtime:
            result = read(path)
            line = result and {
                "run": path.parent.name, "task": result["plugin"], "case": use_case(result), "model": result["model"], "harness": result["harness"],
                "codehash": result["codehash"], "started_at": result["started_at"],
                "outcome": outcome(result), "latency": result["latency_seconds"], "cost": result["cost"],
            }
            LINES[path] = (mtime, line)
        if LINES[path][1] is not None:
            lines.append(LINES[path][1])
    # A task's current code hash; a run of a task not (or no longer) in tasks/ has none.
    tasks = sorted({line["task"] for line in lines if (plugins.TASKS / line["task"] / "use-cases").is_dir()})
    return {"current": {plugin: plugins.codehash(plugin) for plugin in tasks}, "runs": lines}


def run_detail(run: str) -> dict:
    """The run's task (system prompt, user prompt, skill), trace, output, check and efficiency, and nothing else."""
    home = inside(OUTPUTS, run)
    if not (home / "result.json").is_file() or (r := read(home / "result.json")) is None:
        raise Refused(HTTPStatus.NOT_FOUND, f"no run at {run}")
    transcript = json.loads((home / "transcript.json").read_text(encoding="utf-8"))["messages"]
    return {
        "run": home.name, "task": r["plugin"], "case": use_case(r), "model": r["model"], "harness": r["harness"],
        "codehash": r["codehash"], "current": (plugins.TASKS / r["plugin"] / "use-cases").is_dir() and r["codehash"] == plugins.codehash(r["plugin"]),
        "system_prompt": r["system_prompt"], "tools": r["tools"], "prompt": r["prompt"], "skill_name": r["skill_name"], "skill": r["skill"],
        "trace": [message for message in transcript if message["role"] != "user"],
        "output": r["output"], "refused": r["refused"], "error": r["error"],
        "outcome": outcome(r), "verifier": f"tasks/{r['plugin']}/{r['verifier']}", "check": r["check"], "expected": r["expected"], "workspace": r["workspace"],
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


def main(config: ViewConfig) -> int:
    global OUTPUTS
    OUTPUTS = plugins.ROOT / config.outputs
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
    sys.exit(main(load_config(ViewConfig, [str(HERE / "view.yaml"), *sys.argv[1:]])))
