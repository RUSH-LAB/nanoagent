"""Every case of the report's tasks, as the agent gets it: the prompt and the starting files (cases.tex, Appendix B).

make_numbers.py calls write() and it writes cases.tex beside it, from tasks/<task>/use-cases/<id>.json: for each task a
list of its cases, each with its starting files (their names, or their number and folder when there are many) and its
prompt, word for word. A prompt whose dates move with the run ("dates": "relative") is shown as a run on SHOWN_DATE
would get it, with the benchmark's own rundate.render.
"""

import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHOWN_DATE = date(2026, 12, 14)
MANY = 6  # more starting files than this are shown as their number and the folder that holds them


def tex(text: str) -> str:
    out = []
    for char in text:
        out.append(
            {
                "\\": r"\textbackslash{}",
                "&": r"\&",
                "%": r"\%",
                "$": r"\$",
                "#": r"\#",
                "_": r"\_",
                "{": r"\{",
                "}": r"\}",
                "~": r"\textasciitilde{}",
                "^": r"\textasciicircum{}",
                "<": r"\textless{}",
                ">": r"\textgreater{}",
            }.get(char, char)
        )
    return "".join(out)


def files_of(case: dict) -> str:
    names = sorted(case.get("files", {}))
    if not names:
        return "none"
    if len(names) <= MANY:
        return ", ".join(f"\\texttt{{{tex(name)}}}" for name in names)
    tops = sorted({name.split("/")[0] for name in names})
    where = ", ".join(f"\\texttt{{{tex(top)}/}}" for top in tops)
    return f"{len(names)} files under {where}"


def write(tasks: list[str]) -> None:
    import rundate  # benchmark/rundate.py: make_numbers.py puts benchmark/ on the path

    parts = []
    for task in tasks:
        items = []
        for path in sorted((ROOT / "tasks" / task / "use-cases").glob("*.json")):
            case = json.loads(path.read_text(encoding="utf-8"))
            prompt = case["prompt"]
            moved = case.get("dates") == "relative"
            if moved:
                prompt = rundate.render(prompt, SHOWN_DATE)
            note = " \\emph{(dates as for a run on 14 December 2026; they move with the run)}" if moved else ""
            items.append(f"\\item[{path.stem}] \\emph{{Files:}} {files_of(case)}. \\emph{{Prompt:}} ``{tex(prompt.strip())}''{note}")
        parts += [f"\\paragraph{{{tex(task)}.}}", "\\begin{description}\\setlength{\\itemsep}{1pt}\\small\\raggedright", *items, "\\end{description}"]
    (HERE / "cases.tex").write_text("\n".join(parts) + "\n", encoding="utf-8")
