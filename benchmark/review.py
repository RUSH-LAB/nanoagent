"""A static site for reviewing every task by eye, with no model call: an index of the tasks, searchable, each with
chips for dates that move with the run, a live service and simulated apps, and a page per task with its skill's description and
## Output format, and each case's prompt, attachments, apps' data and EXPECTED (behind a click), light and dark.

    ./run.sh review [site=<folder>]

A case is shown as a run started now gets it (plugins.UseCase.inputs): a relative case's prompt and files rendered
for today. Each EXPECTED is computed as a run computes it: the case's verifier run in its task's env/ by
plugins.judge, given today for a relative case. The site is written afresh to review.yaml's site (in outputs/,
which git ignores), and its path printed. A verifier that cannot compute EXPECTED, or a link or image that points
at nothing, fails the build after the whole site is written.
"""

import html
import json
import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from omegaconf import MISSING
from slimconfig import Config, load_config

import plugins

HERE = Path(__file__).resolve().parent
IMAGE = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
# How much of an attachment or EXPECTED a page shows.
TEXT_LINES, TEXT_CHARS, EXPECTED_CHARS, IMAGE_BYTES = 40, 12_000, 40_000, 2_000_000


@dataclass
class ReviewConfig(Config):
    # The site's folder, relative to the project root unless absolute; emptied first.
    site: str = MISSING
    # Tasks whose EXPECTED are computed at once, each in its own environment.
    parallel: int = MISSING


CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a65;--card:#fff;--line:#e4e1d8;--bubble:#e8f0fe;--bubble-fg:#0f2a55;
--chip:#eceae3;--dates:#fde9c8;--dates-fg:#7a4a00;--live:#dfe8fb;--live-fg:#1f3f80;--code:#f4f2ec;--err:#b3261e}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#e9e7e1;--muted:#9b998f;--card:#1f1f1c;--line:#34332e;--bubble:#22344f;
--bubble-fg:#dbe7ff;--chip:#2c2b27;--dates:#4a3612;--dates-fg:#f5cf8c;--live:#1f2c4a;--live-fg:#b7cbf7;--code:#23231f;--err:#ff8a80}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
main{max-width:920px;margin:0 auto;padding:24px 16px 80px}a{color:inherit}h1{font-size:1.6rem;margin:.2em 0}h2{font-size:1.2rem;margin:2em 0 .5em}
.muted{color:var(--muted)}.chip{display:inline-block;font-size:.75rem;padding:1px 8px;border-radius:999px;background:var(--chip);margin-left:6px;white-space:nowrap}
.dates{background:var(--dates);color:var(--dates-fg)}.live{background:var(--live);color:var(--live-fg)}
input[type=search]{width:100%;font:inherit;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);margin:12px 0}
ul.tasks{list-style:none;padding:0;margin:0}ul.tasks li{padding:10px 0;border-bottom:1px solid var(--line)}ul.tasks a{font-weight:600;text-decoration:none}
ul.tasks a:hover{text-decoration:underline}.desc{display:block;color:var(--muted);font-size:.92rem}
pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;font:13px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre}
.case{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:20px 0}
.bubble{background:var(--bubble);color:var(--bubble-fg);border-radius:16px 16px 4px 16px;padding:12px 16px;margin:8px 0 12px auto;max-width:88%;white-space:pre-wrap;overflow-wrap:anywhere}
.file{margin:12px 0}.file .name{font-family:ui-monospace,Menlo,monospace;font-size:.9rem}img.att{max-width:100%;min-width:160px;image-rendering:pixelated;border:1px solid var(--line);border-radius:6px;display:block;margin-top:6px;background:#fff}
details{margin-top:12px}summary{cursor:pointer;font-weight:600}.err{color:var(--err)}nav.pn{display:flex;justify-content:space-between;gap:12px;margin:12px 0;font-size:.92rem}
.skill{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:4px 16px}
"""

FILTER_JS = """
const q=document.getElementById('q'),items=[...document.querySelectorAll('ul.tasks li')],shown=document.getElementById('shown');
q.addEventListener('input',()=>{const s=q.value.toLowerCase();let n=0;for(const li of items){const ok=li.textContent.toLowerCase().includes(s);li.hidden=!ok;n+=ok}shown.textContent=n});
"""


def page(title: str, body: str, script: str = "") -> str:
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>{body}</main>"
            + (f"<script>{script}</script>" if script else "") + "</body></html>")


def size(n: int) -> str:
    return f"{n} B" if n < 1024 else f"{n / 1024:.1f} KB" if n < 1024**2 else f"{n / 1024**2:.1f} MB"


def output_format(text: str) -> str:
    """A SKILL.md's ## Output format section, verbatim (check.py makes sure each task has one)."""
    return re.search(r"^## Output format\n.*?(?=^#{1,2} |\Z)", text, re.S | re.M).group(0).rstrip()


def expected_all(task: str, cases: list[plugins.UseCase], today: date) -> list[tuple[object, str | None]]:
    """Each case's (EXPECTED, None), or (None, why it failed), computed as a run computes it: its verifier run by
    plugins.judge in the task's env/, synced into a folder of its own, given ``today`` for a relative case."""
    with tempfile.TemporaryDirectory() as scratch:
        environment = Path(scratch) / "venv"
        try:
            plugins.env_sync(cases[0].env, environment, offline=False)
        except RuntimeError as error:
            return [(None, str(error))] * len(cases)
        results = []
        for case in cases:
            try:
                results.append((plugins.judge(plugins.task_folder(task) / case.verifier, environment, today if case.relative else None)["expected"], None))
            except RuntimeError as error:
                results.append((None, str(error)))
        return results


def render_expected(value) -> str:
    def block(text: str) -> str:
        cut = len(text) > EXPECTED_CHARS
        return f"<pre>{html.escape(text[:EXPECTED_CHARS])}</pre>" + (f'<p class="muted">… truncated, {len(text)} characters in all</p>' if cut else "")

    if isinstance(value, list):
        return block("\n".join(map(str, value)))
    if isinstance(value, dict) and (set(value) == {"answer", "files"} or isinstance(value.get("apps"), dict)):
        return "".join(f"<p><b>{key.capitalize()}</b></p>" + render_expected(part) for key, part in value.items())
    if isinstance(value, dict):
        return "".join(f'<p class="file name">{html.escape(str(k))}</p>' + block(v if isinstance(v, str) else json.dumps(v, indent=2)) for k, v in value.items())
    return block(json.dumps(value, indent=2))


def render_file(site: Path, task: str, case: str, name: str, data: bytes) -> str:
    """An attachment as the agent gets it: an image shown, text shown in part, anything else named."""
    head = f'<div class="file"><span class="name">{html.escape(name)}</span> <span class="muted">· {size(len(data))}</span>'
    if Path(name).suffix.lower() in IMAGE:
        if len(data) > IMAGE_BYTES:
            return head + '<p class="muted">image too large to show here</p></div>'
        target = site / "img" / task / case / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return head + f'<img class="att" src="{html.escape(f"img/{task}/{case}/{name}")}" alt="{html.escape(name)}"></div>'
    try:
        text = None if b"\0" in data[:8192] else data.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is None:
        return head + "</div>"
    lines = text.splitlines()
    shown = "\n".join(lines[:TEXT_LINES])
    note = [f"first {TEXT_LINES} of {len(lines)} lines"] if len(lines) > TEXT_LINES else []
    if len(shown) > TEXT_CHARS:
        shown = shown[:TEXT_CHARS]
        note.append(f"cut at {TEXT_CHARS} characters")
    return head + f"<pre>{html.escape(shown)}</pre>" + (f'<p class="muted">… {", ".join(note)}</p>' if note else "") + "</div>"


def broken_links(site: Path) -> list[str]:
    """Every href or src in the site's pages that names no file of the site."""
    broken = []
    for path in sorted(site.glob("*.html")):
        for target in re.findall(r'(?:href|src)="([^"]+)"', path.read_text(encoding="utf-8")):
            if not (site / html.unescape(target)).is_file():
                broken.append(f"{path.name} -> {target}")
    return broken


def main(config: ReviewConfig) -> int:
    site = plugins.ROOT / config.site
    today = date.today()
    tasks = plugins.task_names()
    cases = {task: plugins.use_cases(task) for task in tasks}
    if site.exists():
        shutil.rmtree(site)
    site.mkdir(parents=True)

    with ThreadPoolExecutor(config.parallel) as pool:
        computed = dict(zip(tasks, pool.map(lambda task: expected_all(task, cases[task], today), tasks)))
    failures = [(task, case.id, error) for task in tasks for case, (_, error) in zip(cases[task], computed[task]) if error]

    info = {}
    for index, task in enumerate(tasks):
        skill = cases[task][0].skill.read_text(encoding="utf-8")
        description = plugins.skill_frontmatter(skill)["description"]
        relative, live = any(case.relative for case in cases[task]), any(case.hosts for case in cases[task])
        apps = sorted({app for case in cases[task] for app, _ in case.apps})
        info[task] = (description, relative, live, apps)
        nav = '<nav class="pn">' + (f'<a href="{tasks[index - 1]}.html">← {tasks[index - 1]}</a>' if index else "<span></span>") + '<a href="index.html">All tasks</a>' \
            + (f'<a href="{tasks[index + 1]}.html">{tasks[index + 1]} →</a>' if index + 1 < len(tasks) else "<span></span>") + "</nav>"
        body = [nav, f"<h1>{html.escape(task)}</h1>", f"<p>{html.escape(description)}</p>",
                f'<div class="skill"><pre style="white-space:pre-wrap;border:0;background:none;padding:8px 0">{html.escape(output_format(skill))}</pre></div>']
        for case, (value, error) in zip(cases[task], computed[task]):
            prompt, files = case.inputs(today)
            body.append(f'<section class="case"><h2 style="margin-top:0">Case {case.id}</h2>')
            if case.hosts:
                body.append(f'<p class="muted">Live service: {html.escape(", ".join(case.hosts))}</p>')
            if case.relative:
                body.append(f'<p class="muted">Dates move with the run; shown as rendered for {today.isoformat()}.</p>')
            body.append(f'<div class="bubble">{html.escape(prompt)}</div>')
            if files:
                body.append(f'<p class="muted">{len(files)} attachment{"s" if len(files) != 1 else ""}</p>')
                body += [render_file(site, task, case.id, name, data) for name, data in sorted(files.items())]
            for app, data in case.app_stored(today).items():
                body.append(f'<p class="muted">The app {html.escape(app)} starts with</p>')
                body.append(render_file(site, task, case.id, f"{app}.json", json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")))
                plugins.filled(data, lambda path, case=case: body.append(render_file(site, task, case.id, path, case.app_text(path).encode("utf-8"))))
            inner = f'<pre class="err">{html.escape(error)}</pre>' if error else render_expected(value)
            body.append(f"<details><summary>Expected answer</summary>{inner}</details></section>")
        body.append(nav)
        (site / f"{task}.html").write_text(page(task, "".join(body)), encoding="utf-8")

    relative = sum(info[task][1] for task in tasks)
    live = sum(info[task][2] for task in tasks)
    items = []
    for task in tasks:
        description, dated, served, apps = info[task]
        chips = ('<span class="chip dates">dates move with the run</span>' if dated else "") + ('<span class="chip live">live service</span>' if served else "") \
            + "".join(f'<span class="chip">{html.escape(app)}</span>' for app in apps)
        items.append(f'<li><a href="{task}.html">{html.escape(task)}</a>{chips}<span class="desc">{html.escape(description)}</span></li>')
    count = sum(len(cases[task]) for task in tasks)
    index = (f'<h1>Task review</h1><p class="muted">{len(tasks)} tasks · {count} cases · {relative} with dates that move with the run (shown for {today.isoformat()}) · '
             f'{live} with a live service · showing <span id="shown">{len(tasks)}</span></p>'
             f'<input type="search" id="q" placeholder="Filter by name, description or status" autofocus><ul class="tasks">{"".join(items)}</ul>')
    (site / "index.html").write_text(page("Task review", index, FILTER_JS), encoding="utf-8")

    broken = broken_links(site)
    files = [path for path in site.rglob("*") if path.is_file()]
    print(f"{len(tasks)} tasks, {count} cases, {relative} with dates that move with the run (shown for {today.isoformat()}), {live} with a live service")
    print(f"{len(failures)} EXPECTED failures, {len(broken)} broken links; {len(files)} files, {size(sum(path.stat().st_size for path in files))}")
    for task, case, error in failures:
        print(f"EXPECTED failed: {task} case {case}: {error.strip().splitlines()[-1]}")
    for link in broken:
        print(f"broken link: {link}")
    print(f"site: {site / 'index.html'}", flush=True)
    return 1 if failures or broken else 0


if __name__ == "__main__":
    sys.exit(main(load_config(ReviewConfig, [str(HERE / "review.yaml"), *sys.argv[1:]])))
