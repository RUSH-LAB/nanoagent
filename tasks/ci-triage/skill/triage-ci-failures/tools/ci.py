"""The CI service's command-line client. Run it from the folder that holds the CI session, .ci/ci.bin:

    python ci.py runs                                the runs on main, newest first
    python ci.py log <run> [--job linux|windows]     the full raw log of one job of a run (default: linux)

.ci/ci.bin is zlib-compressed JSON: {"runs": [{"number", "commit", "message", "author", "result",
"logs": {job: raw log text}}]}, in run-number order."""

import json
import sys
import zlib
from pathlib import Path

SESSION = Path(".ci/ci.bin")
USAGE = "usage: python ci.py runs | python ci.py log <run> [--job linux|windows]"


def load(path=SESSION):
    return json.loads(zlib.decompress(Path(path).read_bytes()))["runs"]


def main(arguments):
    runs = load()
    if arguments == ["runs"]:
        print("run\tcommit\tmessage\tauthor\tresult")
        for run in sorted(runs, key=lambda run: run["number"], reverse=True):
            print(f"{run['number']}\t{run['commit']}\t{run['message']}\t{run['author']}\t{run['result']}")
        return
    if len(arguments) not in (2, 4) or arguments[0] != "log" or (len(arguments) == 4 and arguments[2] != "--job"):
        sys.exit(USAGE)
    number, job = arguments[1].lstrip("#"), arguments[3] if len(arguments) == 4 else "linux"
    found = [run for run in runs if str(run["number"]) == number]
    if not found:
        sys.exit(f"run {number} not found on main")
    logs = found[0]["logs"]
    if job not in logs:
        sys.exit(f"run {number} has no {job} job; its jobs: {', '.join(sorted(logs))}")
    sys.stdout.buffer.write(logs[job].encode("utf-8"))


if __name__ == "__main__":
    main(sys.argv[1:])
