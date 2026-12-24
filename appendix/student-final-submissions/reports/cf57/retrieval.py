"""Replay the original PDF regex calls and measure page screening without a model."""

import csv
import json
import re
import sys
from pathlib import Path
from statistics import mean, median
from time import perf_counter_ns

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLS = ROOT / "harnesses"
sys.path.insert(0, str(TOOLS / "pi-context-bloom"))
from pages import snippets  # noqa: E402
from screen import build, candidates  # noqa: E402


def queries():
    with (HERE / "attempts.csv").open() as file:
        for row in csv.DictReader(file):
            if row["harness"] not in ("pi-context", "pi-combined"):
                continue
            task = row["task"]
            if task != "exam-digitization" and not (task == "regents-ela-grading" and row["harness"] == "pi-combined"):
                continue
            folder, = (ROOT / "outputs").glob(f"task-{task}--*--started-at-{row['started_at']}")
            entries = json.loads((folder / "transcript.json").read_text())["entries"]
            replies = {e["tool_call_id"]: e["content"] for e in entries if e["type"] == "tool_result"}
            for e in entries:
                if e["type"] != "assistant_tool_call" or e["content"]["name"] != "mcp__source__pages":
                    continue
                args = e["content"]["arguments"]
                if args.get("search"):
                    pdf = folder / "workspace" / Path(args["pdf"]).name
                    yield row, pdf, args["search"], replies[e["tool_call_id"]]


def measure(fn, repeats):
    samples = []
    for _ in range(repeats):
        start = perf_counter_ns()
        result = fn()
        samples.append(perf_counter_ns() - start)
    return result, median(samples) / 1000


def scan(texts, query):
    pattern = re.compile(query, re.I)
    lines = [f"{len(texts)} physical pages"]
    for i, text in enumerate(texts, 1):
        for match in pattern.finditer(text):
            lines.append(f"{i}: {text[max(0, match.start()-35):match.end()+65]}")
    return "\n".join(lines)


def size(index):
    # Both indexes are flat. Count shared integer objects only once.
    items = [*index, *index.values()] if isinstance(index, dict) else index
    return sys.getsizeof(index) + sum(sys.getsizeof(obj) for obj in {id(v): v for v in items}.values())


def replay(row, pdf, query, expected):
    texts, extract = measure(lambda: [" ".join(p.extract_text().split()) for p in PdfReader(pdf).pages], 1)
    matches = {i for i, text in enumerate(texts) if re.search(query, text, re.I)}
    reference, elapsed = measure(lambda: scan(texts, query), 21)
    if reference != expected:
        raise ValueError(f"Transcript mismatch: {pdf.name}, {query!r}")
    result = dict(task=row["task"], case=row["case"], run=row["started_at"], query=query,
                  pages=len(texts), hits=len(matches), extract_us=extract, scan_us=elapsed)
    kept = {}
    for mode in ("index", "bloom"):
        index, construction = measure(lambda: build(texts, mode), 5)
        kept[mode] = set(candidates(query, index, len(texts)))
        answer, latency = measure(lambda: snippets(texts, query, index), 21)
        if not matches <= kept[mode] or answer != expected:
            raise ValueError(f"Lost a match: {mode}, {pdf.name}, {query!r}")
        result.update({mode + "_build_us": construction, mode + "_bytes": size(index),
                       mode + "_search_us": latency, mode + "_kept": len(kept[mode])})
    if not kept["index"] <= kept["bloom"]:
        raise ValueError("Bloom screen lost an exact candidate")
    return result


def search_summary(rows):
    def line(*cells):
        return " & ".join(cells) + r" \\"

    def values(key):
        return [row[key] for row in rows]

    def summary(key, scale=1):
        samples = values(key)
        return f"{mean(samples)/scale:.2f} / {median(samples)/scale:.2f}"

    def improvement(key, baseline):
        return f"{median(100*(1-v/b) for v, b in zip(values(key), values(baseline), strict=True)):.1f}"

    lines = [line("Scan", "---", "---", summary("scan_us"), "---")]
    for mode, label in [("index", "Inverted"), ("bloom", "Bloom")]:
        lines.append(line(label, summary(mode+"_build_us", 1000), summary(mode+"_bytes", 1024),
                          summary(mode+"_search_us"), improvement(mode+"_search_us", "scan_us")))
    (HERE / "draft-search-pairs.tex").write_text("\n".join(lines) + "\n")


def main():
    for name in ("pages.py", "screen.py", "rpc.py"):
        if (TOOLS / "pi-context-index" / name).read_bytes() != (TOOLS / "pi-context-bloom" / name).read_bytes():
            raise ValueError(f"Index implementations differ in {name}")
    rows = [replay(*args) for args in queries()]
    with (HERE / "searches.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    search_summary(rows)
    pages = sum(r["pages"] for r in rows)
    hits = sum(r["hits"] for r in rows)
    report = {"Queries": len(rows), "Pages": pages, "Hits": hits,
              "Extract": f"{median(r['extract_us'] for r in rows)/1000:.1f}",
              "Scan": f"{median(r['scan_us'] for r in rows):.1f}"}
    for mode in ("index", "bloom"):
        kept = sum(r[mode + "_kept"] for r in rows)
        report[mode.title() + "Kept"] = kept
        report[mode.title() + "Skipped"] = f"{100*(1-kept/pages):.1f}"
        report[mode.title() + "False"] = f"{100*(kept-hits)/(pages-hits):.1f}"
        for key, label, scale in [("build_us", "Build", 1000), ("bytes", "Size", 1024), ("search_us", "Search", 1)]:
            report[mode.title() + label] = f"{median(r[mode+'_'+key] for r in rows)/scale:.2f}"
    report["Collisions"] = report["BloomKept"] - report["IndexKept"]
    report["CollisionRate"] = f"{100*report['Collisions']/(pages-report['IndexKept']):.1f}"
    print(report)
    (HERE / "draft-search.tex").write_text("".join(
        r"\newcommand{\Search" + k + "}{" + str(v) + "}\n" for k, v in report.items()))


if __name__ == "__main__":
    main()
