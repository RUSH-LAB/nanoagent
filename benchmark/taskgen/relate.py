"""Final stage for a task whose dates move with the run: rewrites a case's dates as rundate placeholders and marks the
case "dates": "relative". Run from the repo root: python3 relate.py <task dir> <spec.json>.

Spec: {"anchor": {case: "YYYY-MM-DD"}, "files": {case: {file: {old: steps}}}, "prompts": {case: [[old, new], ...]},
"fixed": [case, ...]}. "anchor" is the day the case's request was written (the run's date): every ISO date
(2027-01-12) and compact date (20270112) in that case's files becomes {{+Nd}} / {{+Nd|%Y%m%d}}, N its days from the
anchor. "files" replaces given strings with given steps; "prompts" replaces given prompt text."""

import json
import re
import sys
from datetime import date
from pathlib import Path


def relative(text, anchor):
    """``text`` with every ISO or compact date written as a placeholder counted from ``anchor``."""
    def steps(found, form):
        days = (date.fromisoformat(found if "-" in found else f"{found[:4]}-{found[4:6]}-{found[6:]}") - anchor).days
        return "{{" + f"{days:+d}d" + form + "}}"
    text = re.sub(r"\b20\d\d-\d\d-\d\d\b", lambda m: steps(m.group(), ""), text)
    return re.sub(r"\b20\d\d[01]\d[0-3]\d\b", lambda m: steps(m.group(), "|%Y%m%d"), text)


def dated_source(source, anchor):
    """Python source with every quoted ISO date ('2027-01-12', or '2027-01-12 09:30') written as a call of the
    verifier's dated(steps), counted from ``anchor``."""
    def call(found):
        days = (date.fromisoformat(found.group(1)) - anchor).days
        return f'dated("{days:+d}d")' + (f' + " {found.group(2)}"' if found.group(2) else "")
    return re.sub(r"""['"](20\d\d-\d\d-\d\d)(?: (\d\d:\d\d))?['"]""", call, source)


def main(task, spec):
    for case, anchor in spec.get("anchor", {}).items():
        for path in sorted((task / "use-cases/files" / case).rglob("*")):
            if path.is_file():
                path.write_text(relative(path.read_text(encoding="utf-8"), date.fromisoformat(anchor)), encoding="utf-8")
    for case, files in spec.get("files", {}).items():
        for name, changes in files.items():
            path = task / "use-cases/files" / case / name
            text = path.read_text(encoding="utf-8")
            for old, new in changes.items():
                assert old in text, (case, name, old)
                text = text.replace(old, "{{" + new + "}}")
            path.write_text(text, encoding="utf-8")
    for case, replacements in spec.get("prompts", {}).items():
        path = task / f"use-cases/{case}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for old, new in replacements:
            assert old in data["prompt"], (case, old)
            data["prompt"] = data["prompt"].replace(old, new)
        if case not in spec.get("fixed", []):
            data = {"prompt": data["prompt"], "verifier": data["verifier"], "dates": "relative",
                    **{key: value for key, value in data.items() if key not in ("prompt", "verifier", "dates")}}
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
