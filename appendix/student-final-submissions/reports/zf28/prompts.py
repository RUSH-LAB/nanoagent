"""The prompts of the cases whose verifiers this report's team wrote or changed, from the tasks' use-cases/ as they run.

    uv run reports/zf28/prompts.py

Writes prompts.tex beside it: per task, each such case's prompt, with the files it starts with or the hosts it may
reach. The cases are 006 to 010 of every task (written for the final project) and parcel-postage 001, 003 and 005,
whose verifiers now read the parcels from the case's orders.csv. citation-field-mismatch and refill-too-soon are new,
so every case is included.
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NEW = ["006", "007", "008", "009", "010"]
ALL = ["001", "002", "003", "004", "005", *NEW]
CASES = {
    "event-order-planner": NEW,
    "flight-router": NEW,
    "currency-exchange": NEW,
    "parcel-postage": ["001", "003", "005", *NEW],
    "oscar-film-finder": NEW,
    "citations-not-on-pubmed": NEW,
    "pubmed-coauthor-paper-count": NEW,
    "pubmed-full-text-available": NEW,
    "citation-field-mismatch": ALL,
    "refill-too-soon": ALL,
}


def tex(text: str) -> str:
    text = text.replace("\\", "\x00")
    text = re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")
    text = text.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}").replace("\x00", r"\textbackslash{}")
    return re.sub(r'"([^"]*)"', r"``\1''", text)


def name_tex(name: str) -> str:
    """A file or host name that may break across lines (\\nolinkurl, from xurl); a name with spaces, which \\nolinkurl
    would drop, in \\texttt."""
    return f"\\texttt{{{tex(name)}}}" if " " in name else f"\\nolinkurl{{{name}}}"


def main() -> None:
    parts = []
    for task, cases in CASES.items():
        parts += [f"\\paragraph{{{tex(task)}.}}", "\\begin{description}\\small"]
        for case in cases:
            spec = json.loads((ROOT / "tasks" / task / "use-cases" / f"{case}.json").read_text(encoding="utf-8"))
            given = []
            if spec.get("files"):
                given.append("files: " + ", ".join(name_tex(name) for name in spec["files"]))
            if spec.get("hosts"):
                given.append("hosts: " + ", ".join(name_tex(host) for host in spec["hosts"]))
            parts.append(f"\\item[{case}] {tex(spec['prompt'])}" + (f" ({'; '.join(given)})" if given else ""))
        parts.append("\\end{description}")
    (HERE / "prompts.tex").write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"wrote prompts.tex in {HERE}")


if __name__ == "__main__":
    main()
