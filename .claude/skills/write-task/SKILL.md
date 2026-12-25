---
name: write-task
description: Write one benchmark task in tasks/new/<task>/ from scratch, its skill and 5 natural use cases with code-computed verifiers. Use when asked to write, create or fix a task.
---

# Write a task

The argument is the task name `<task>`. The examples belong to an imaginary task, scaling a recipe.

## 1. What a task is

A task is one kind of job a real person needs done. It has one skill, which tells an agent how to do the job, and exactly 5 use cases, each a message a real person might send that needs the job done. Every use case has its own verifier, a program that decides from the agent's final reply and the files it left whether the result is right.

**The rule above all others: the skill and every prompt are as natural as possible.** The skill reads like instructions a person writes for a colleague, and each prompt like a message a person really sends, with the files they really have. The one fixed part is the skill's `## Output format` section, which states exactly the form of the result. The person asks for the job, and the agent finds the skill itself.

```
tasks/new/<task>/
  skill/<name>/SKILL.md        the skill
  skill/<name>/tools/...       general programs the skill gives the agent (optional)
  env/.python-version          the exact Python every run gets
  env/pyproject.toml           the packages every run gets
  env/uv.lock                  their exact versions
  env/<tool>/                  a uv path package building a pinned native tool (optional)
  use-cases/001.json ... 005.json
  use-cases/files/NNN/...      the files case NNN's workspace starts with (optional)
  use-cases/apps/<name>.json   the data a simulated app starts with (optional)
  verifiers/verifier_001.py ... verifier_005.py
```

Each `use-cases/NNN.json` holds exactly `{"prompt": ..., "verifier": "verifiers/verifier_NNN.py", "time_zone": "America/Chicago"}`, its time zone (an IANA name) where the person writing works, as the prompt or their organization says, and `America/Chicago` when nothing says it, plus only when needed `"files": {"<workspace path>": "use-cases/files/NNN/<file>"}`, copied into the workspace before the agent starts, `"hosts": ["<hostname>", ...]`, the only internet hosts the run may reach, over HTTPS (lowercase names, no wildcard or IP address; none by default; section 4), `"dates": "relative"`, when the case's dates move with the run (section 4a), and `"apps": {"<app>": "use-cases/apps/<name>.json"}`, the simulated apps it comes with (section 4b).

A run gives the agent the skill, installed whole, and one use case's prompt, in a fresh workspace holding that case's files, with `env/` preinstalled as its Python.

## 1a. When a job is not a task

Some jobs cannot be a fair, natural, checkable task. Drop such a job instead of bending it, and record it in `appendix/stale/submissions/invalid.json` under its name, as `"<task>": {"valid": false, "category": "<one of the categories below, word for word>", "reason": "<what in this job puts it there>"}`. These are the only reasons:

| Category | What it means | Examples |
|---|---|---|
| not verifiable by design | No deterministic program can decide right or wrong: the verdict depends on the machine or its load (timing a program), on a judgement of taste (make a page look good), or on building, installing and running a whole project. | code-optimize, dep-upgrade, issue-repro |
| no code computes the answer | Nothing in the submission computes the expected result from a case's input, so the answer would be typed in or guessed. | |
| not natural without a repository | The person would hand over a git repository (its history, tags, branches), which a case cannot hold; a JSON export or pasted log of it is a stand-in. | git-bisect-forensics, commit-semver-bump |
| needs an account | The job runs against the person's own account or credentials (a mailbox, a cloud console, an authenticated data source). | connect-and-report, cite-every-entry |
| the answer changes over time | The right answer depends on when the run happens: current availability, today's prices or weather, the newest papers. A saved snapshot is a stand-in nobody has. | citibike-nearby |
| not made fair | The cases cannot state or give everything the answer depends on, so a right answer needs a guess. | ledger-reconcile, telecommunications-flight-booking |
| runs the agent's code | The job's answer is code the agent writes, which only running it can check, and the verifier runs outside the sandbox, so it would run agent code on the host. A query the verifier runs read-only, under an authorizer that allows only reads and a step budget (as sql-query-repair does), is not this. | mbpp-verified-solver |
| not a real request | No real person makes this request, or has its input in that form, so the task can't simulate a real user. | semver-lock-solver, sportsbrief-changes |
| general coding exercise | A short program any model writes without the skill, such as merging byte ranges or counting pairs in a CSV. | ce52-byte-fragment-rebuilder, concept-cooccurrence-query |

These are final for the job as submitted.

A job that only repeats one already in the benchmark, the same job and decision structure with another organization's names or numbers, is a duplicate, not a drop: it measures nothing new, but its author gets credit. Of look-alikes, keep the one whose cases exercise a rule no kept task does, and record each other in `appendix/stale/submissions/duplicates.json` under its name, as `"<task>": {"kept": "<the kept task>", "reason": "<the kept tasks that cover each rule>"}`, for example standex-flight-policy and vumc-flight-policy.

## 2. The skill

`skill/<name>/SKILL.md` is written the way a person writes instructions for a colleague. It starts with frontmatter holding exactly `name`, its folder's name, and a one-line `description` of 30 to 200 characters, then gives in plain English:

- **The steps and every rule that decides the answer**: rounding, ties, order, edge cases. The skill is general: it holds no data or answer of any use case.
- **The exact form of the result**, in a section headed exactly `## Output format`, one canonical form wherever several are possible:
  - **The final reply** ends with the answer between `<answer>` and `</answer>`, each on a line of its own, and the skill states exactly the lines inside, e.g. "end your reply with `<answer>`, then `Serves: 6`, then one `ingredient: amount unit` line per ingredient, then `</answer>`". Text outside `<answer> ... </answer>` is free.
  - **The workspace files**: which must exist (name, columns, order, number format) and which must not change.

  The verifier checks exactly what `## Output format` states and nothing else, so that section must state everything the verifier needs, and the rest of the skill stays free prose. The result is never an `answer.json`, and the skill never mentions one.
- **Its tools, if any.** A skill may give the agent general programs of any kind (a Python script, a shell script, any executable) in `skill/<name>/tools/`, e.g. `tools/convert_units.py`. A tool works for any use case and holds no case data, and SKILL.md says what each tool does and how to run it. A tool may simulate an app or a service the person uses (a chess app, a map service), keeping its hidden state in a file in the sandbox; a determined agent could decode that file, but the skill forbids opening, reading or editing it, and that is accepted.

## 3. The environment

`env/` is the Python environment every run gets, self-contained and preinstalled before the agent starts, so the agent never spends effort setting it up. `.python-version` names the exact Python (e.g. `3.13.17`). `pyproject.toml` lists in `dependencies` exactly the packages the skill's tools, the job or the verifiers need, often none. Run `uv lock` in `env/` to write `uv.lock`. A native tool no wheel ships (a chess engine, say) is a uv path package in `env/`, listed in `[tool.uv.sources]` with `path`, that builds it from its source, pinned by its hash, when the packages are fetched, with the host's C++ compiler, and installs it into the environment, failing if the build is not the pinned one: `appendix/stale/tasks/visual-game/chess-forced-mate/env/stockfish/` builds Stockfish 11 this way. A task that must recalculate a workbook or turn an Office file into a PDF adds to `pyproject.toml` the table `[tool.benchmark]` with `programs = ["libreoffice"]`: the agent then has the machine's LibreOffice as `soffice`, without a window. The verifiers do not have it.

## 4. The use cases

**The prompt** is the whole message the agent gets, as a real person would type it to an assistant:

- Plain human language: no code, no JSON, CSV or YAML, no formulas or rule strings, no Markdown tables, headings, bullets or code blocks, and no file names, ids, query syntax or machine formats (an ISO date, a category code) the person wouldn't type. `./run.sh check` rejects a prompt holding a backtick, a brace, a bracket, `<`, `>`, `=`, `;`, `|`, `\`, `^`, `~`, `+` or `->`, or a line that is a heading, a table row or a bullet.
- Small data told in words ("I want to make my lasagna for 10 instead of 4; it uses 500 g of pasta and two cans of tomatoes"), never in a file made for the task: five names to watch are named in the message, not handed over as `watchlist.csv`. Anything a person would attach is a starting file the prompt mentions naturally ("my recipe is in this folder").
- It never mentions the skill, by name or as "the skill" (no "use the recipe skill to ..."), or `answer.json`, and never restates a rule the skill decides. Hinting at the situation ("some of these are in cups") is fine.
- One clear request for the result ("how much of each do I need?", "save the new recipe as recipe.txt").

**The situation is real**, which matters as much as the wording. Write the case from the person first, then build the data they would have:

- The starting files are what this person actually has, in the form they have it: the mail a mail app saves rather than a JSON export of its messages, the photos or scans a phone or scanner makes rather than a file invented to hold an image, a recipe book and a pantry list rather than a table of unit weights, a bank's CSV export as the bank writes it. A file's content is real (public data, a real export) or realistic hand-made data, never seeded random filler (word salad, placeholder names, made-up values no real file would hold). A job whose natural form the benchmark cannot give is not a task: drop it for a reason in section 1a, never invent a stand-in.
- The person says only what a person would say. No sentence exists to make the task work: no clock time stated for the agent's sake, no inventory of the files, no step-by-step script of operations dictated like a spec, no "a couple of steps are there to trip you up". A fact the job needs and the files cannot give is said the way a person would mention it ("for this Saturday's review"), or the case changes.
- **No prompt is generated from a template.** Each prompt is written by hand, as its own person in their own situation, never filled in from a pattern with names, places or numbers swapped, within a task or across tasks of the same kind (five flight requests that read as one form with different blanks fail). A script may write a starting file in its real format, but never a prompt.
- The test: could this exact message, with these attachments, appear in a real person's chat with an assistant? If any sentence or file would make a reader ask "who would write that?", rewrite the case.

**The five** vary in phrasing, length and detail (a terse one-liner, a chatty paragraph, a forwarded message, a file to open) and differ in substance, not just numbers: a typical case, edge cases (an empty result, zero, a tie, a boundary) and at least one case decided by a rule the skill states that is easy to overlook, so that an agent skipping it gives a plausible wrong answer.

**The expected output** of each case is computed by its verifier's code (section 5), never guessed, asked of a model or worked out by hand. The answer is unique, or the verifier accepts every answer the skill allows. No answer changes over time (current prices, today's weather, the newest posts); an answer counted from today is fine in a case whose dates move with the run (section 4a).

**A live service is fine** when the case's answer from it is fixed: a past date, a published record (arXiv's API, PubMed, a weather archive). The case lists the service's hosts in `"hosts"`, and the agent queries the real service, as a person would. Rate limits are left as they are: an agent that hits one waits and retries, as a person would, and the skill may say what a colleague would ("arXiv asks for 3 seconds between requests"). The verifier holds the facts the service gave for the case and computes EXPECTED from them; any script the writer used to fetch those facts is their own and not part of the task. Never hand the agent a saved copy of the service's records instead of the service.

## 4a. Dates that move with the run

When a case's answer depends on today's date (a rule counted from today, such as "book at least 14 days ahead"; a month or day named without a year, such as "in March"; a weekday, such as "It's Saturday"), its dates move with the run: they are written relative to the day the run happens, and the agent learns today's date the way it does in real use, from its harness and its machine. The person never says what today is: no "today is ...", "It's Monday the 28th today" or "I'm booking this on December 6". Claude Code, Codex and Hermes put today's date in their own prompt; dsh and pi put none, and learn it only from the environment (`date`, Python's `datetime`), which is real. A case whose dates don't matter to its answer keeps them fixed.

Such a case adds `"dates": "relative"` to its `use-cases/NNN.json` and writes every date in its prompt and its text files as a placeholder. The run renders them from its date, the date in the case's `time_zone` when it starts, before the agent starts, so the agent only ever sees natural dates. A placeholder is `{{STEPS}}` or `{{STEPS|FORMAT}}`:

- STEPS start from the run's date and apply in order: `+Nd` or `-Nd` (N days later or earlier); `+Nm` or `-Nm` (the 1st of the month N months later or earlier; `+0m` is the 1st of this month); `>mon` ... `>sun` (forward to that weekday, the day itself counting); `>work` (forward to the next working day, the day itself counting: a weekday that is no US federal holiday, each observed on the Friday before when it falls on a Saturday and the Monday after when on a Sunday).
- FORMAT (default `%Y-%m-%d`): `%Y` 2027, `%y` 27, `%m` 03, `%-m` 3, `%d` 05, `%-d` 5, `%o` 5th, `%B` March, `%b` Mar, `%A` Saturday, `%a` Sat, `%%` a percent sign; anything else is literal text.

For example `on {{+35d|%B %o}}` renders "on February 2nd", `{{+33d>sat+2d|%A %B %o}}` "Monday March 15th", `{{+2m|%B}}` the month after next, `DTSTART:{{+2m+3d-76d|%Y%m%d}}T194500` an invite's start, and a CSV cell `{{+6d}} 07:20` "2027-01-03 07:20". A work event (a meeting, a travel day, a booking day, a deadline, a hearing, a conference, an approval) never lands on a weekend or a holiday: it takes `>work` (`{{+21d>thu>work|%A %B %o}}`, the hearing; `{{+21d>thu>work-1d}}`, the flight the evening before, counted from the moved hearing), and so its weekday is rendered, never stated. A personal day or a weekend plan doesn't take it. A booking day that is the run's date stays `+0d`. `>work` moves a date up to three days, so keep every count clear of a rule's threshold by more than that. A weekday the wording depends on ("on Saturday", "the recount on Monday") is rendered from its date (`{{+7d|%A}}`) or made certain by a `>sat` step, never stated. A relative case's text holds no other `{{` or `}}`.

Binary files (a spreadsheet, a PDF, an image, an archive) can't hold relative dates: only UTF-8 text files are rendered, and a binary file in a relative case fails the run. Keep the dates such a case needs in its text files and prompt.

**The answer's substance must not change with the date.** A date-free answer (a decision, an offer id) is identical on every run date, and a date in the answer moves with the run, keeping its distance from the dates the case names. `./run.sh check` renders and checks a relative case on every day of a year and on February 29 of a leap year, because calendar effects change a case on some days only: a weekend, a month's length, a holiday it depends on. Design the dates so none can: count every date from the same anchor (the flight 35 days from today and the search results on that same day), align them to a weekday when the wording or a rule needs one (`>sat`), to a month's start when the question names a month (`+2m`), and keep counts clear of every threshold a rule draws.

The verifier gets the run's date from the module `rundate`, which the benchmark gives a relative case's verifier: `rundate.today` is the run's date, `rundate.day(steps, today)` the date a placeholder's STEPS name, and `rundate.render(text, today)` a stored file's text as the run gives it. It computes EXPECTED from those rendered inputs:

```python
from pathlib import Path

from rundate import day, render, today

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
EXPECTED = scale(render((FILES / "001/lasagna.txt").read_text(encoding="utf-8"), today), cook_on=day("+3d", today))
```

## 4b. Simulated apps

When the job is done in an app the person uses (a shared drive, a mailbox), the case comes with a simulated one, `apps/<app>/`, which the agent reaches through its connector's tools. The prompt speaks of it as a person does ("our shared drive"), never of tools or ids. Its data is JSON in the form the docstring of `apps/<app>/app.py` tells, as realistic as a starting file, written indented. A Google Doc or Sheet is a file of the Drive: `google-drive` and `google-docs` or `google-sheets` name the same data file, and EXPECTED one of them. In a relative case its texts hold placeholders, and the verifier reads it as `rundate.render_json(json.loads(text), today)`.

When the agent must change the app, EXPECTED also holds `"apps": {"<app>": <the state it leaves>}`, alone or beside `"answer"` and `"files"`, computed from the data. The verifier compares what the skill decides (who has access, say) in `run / "apps/<app>/state.json"`, never times or new ids, and EXPECTED's state changes only that: `./run.sh check` undoes each change in turn and requires "wrong"; `run / "apps/<app>/calls.jsonl"` holds every call. When nothing may change, it checks that too.

## 5. The verifiers

`verifiers/verifier_NNN.py` defines the case's `EXPECTED` and `def check(run):`, which returns `{"correct": bool, "reason": str}`. `EXPECTED` is the result in the skill's form, so a right run can be built from it alone: the list of lines inside `<answer> ... </answer>` (e.g. `["Serves: 10", "pasta: 1250 g", ...]`), or, when the answer is files the agent leaves, `{workspace path: text}`, or, when it is both, `{"answer": lines, "files": {workspace path: text}}`. EXPECTED is one right result; where the skill allows others (a binary file, say), the verifier checks the properties the skill states and accepts them all. It runs in the task's `env/`, so it imports only the standard library, the modules beside it and the packages `env/` lists: a package it needs goes into `env/pyproject.toml`, never the root one.

`EXPECTED` is never a pasted answer. The verifier computes it with code from the case's original input: its starting files, read from the task's own `use-cases/` and never from the run's workspace, which the agent may have changed, or the data its prompt tells in words. The solver, written from the skill's rules, sits beside the verifiers in `verifiers/` and is shared by the five cases:

```python
from pathlib import Path

from recipe import scale  # verifiers/recipe.py

EXPECTED = scale(Path(__file__).resolve().parent.parent / "use-cases/files/001/lasagna.txt", serves=10)  # the answer's lines
```

Where the input cannot give the answer (such as what an image depicts), the verifier holds only those ground-truth facts and computes the rest from them. `check(run)` compares the agent's answer with `EXPECTED`.

Optionally, and only when the result is something the task's tools must produce (such as moves played by clicking in an app the skill's tool simulates), a verifier also defines `def right_workspace(workspace, expected):`, which makes the right result with those tools in a copy of the case's starting workspace. `./run.sh check` uses it to build a right run; it is never used when judging a real run.

`run` is the run's folder. `run / "workspace"` holds the files the agent left. `run / "transcript.json"` is `{"entries": [...]}`, every entry of the run in time order, each `{"t": ..., "type": ..., "content": ...}`. The final reply is the content of the last `assistant_message` entry, and its answer is the last `<answer> ... </answer>` in it:

```python
import json
import re
from pathlib import Path


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None
```

A verifier is deterministic, with no model, network, clock or randomness, and fast: it computes EXPECTED in under 30 seconds. It reads nothing outside the run folder and the task's own files. It parses strictly and compares with EXPECTED only what the skill's `## Output format` states: in the reply, exactly the lines inside `<answer> ... </answer>`, ignoring only whitespace and blank lines; in a CSV, the exact header and rows, ignoring only whitespace around cells, a BOM and blank lines, and row order only where the skill leaves it free. Its reason names the first mismatch. The task's Python, its tools and verifiers, passes ruff with the repository's settings (`uv run ruff check tasks/new/<task>`).

## 6. Checklist before committing

Every box must hold. The ones marked (code) are checked by `./run.sh check task=<task>`, which must pass; check the rest by reading.

Task
- [ ] (code) Written to `tasks/new/<task>/` in the layout of section 1.
- [ ] (code) `env/` holds `.python-version` (one exact Python), `pyproject.toml` and a current `uv.lock`.
- [ ] `env/` lists every package the skill's tools, the job or the verifiers need.
- [ ] The job is none of section 1a's drops or duplicates; a dropped job is recorded in `appendix/stale/submissions/invalid.json` instead, a duplicate in `appendix/stale/submissions/duplicates.json`.

Skill
- [ ] (code) Its frontmatter holds its folder's name and a one-line description of 30 to 200 characters, and it never mentions `answer.json`.
- [ ] As natural as possible: plain English a person would write for a colleague, general, with every rule that decides the answer.
- [ ] (code) It has a section headed exactly `## Output format`, which states the whole form of the result.
- [ ] If the answer is in the reply, it states exactly the lines the reply ends with between `<answer>` and `</answer>`.
- [ ] If the answer is in files, it states exactly which files must exist (name, columns, order, number format) and which must not change.
- [ ] Any tools are in `tools/`, general, free of case data and described in SKILL.md; a tool that simulates an app keeps its state in a file the skill forbids opening.
- [ ] (code) The task's Python, its tools and verifiers, passes ruff.

Use cases
- [ ] (code) Exactly 5, and no prompt names the skill, says "skill" or mentions `answer.json`.
- [ ] (code) No prompt holds the characters or lines section 4 lists as code.
- [ ] Each prompt is one clear request in plain human language, with small data in words, never in a file made for the task, no file names, ids, query syntax or machine formats the person wouldn't type, and no restated rule of the skill.
- [ ] No prompt is generated from a template: each is written by hand as its own person and situation, not a pattern with blanks swapped, within the task or across tasks of its kind.
- [ ] Each case passes the real-chat test: the starting files are what the person actually has, in the form they have it, real or realistic and never seeded random filler, and no sentence exists only to make the task work.
- [ ] The five vary in phrasing and length, differ in substance, and at least one turns on an easy-to-overlook rule of the skill.
- [ ] No answer changes over time; a live service it queries gives a fixed answer, is listed in `hosts` and is queried by the agent itself, never replaced by a saved copy.
- [ ] No prompt says what today is. A case whose answer depends on today's date is `"dates": "relative"`, with every date in its prompt and text files a placeholder (section 4a), and none in a binary file. A work event takes `>work`, and a weekday the wording names is rendered, never stated.
- [ ] (code) An app's data loads and is consistent, and every file in `use-cases/apps/` is named by a case.
- [ ] (code) A relative case renders on every day of a year and on February 29, and its verifier says right for the right run and wrong for one value changed on each, with the same answer, but for the dates it holds moving with the run.

Verifiers
- [ ] Each computes EXPECTED with the shared solver in `verifiers/` from the case's original input, never from the workspace, and holds as facts only what the input cannot give.
- [ ] Each is deterministic, checks only what the skill's `## Output format` states and accepts every answer the skill allows.
- [ ] (code) Each computes its EXPECTED, in the skill's form, in under 30 seconds.
- [ ] (code) Each says right for a run that follows the skill literally, also with free text around `<answer> ... </answer>`, and says wrong for the same run with one value changed, naming that value.

Then pilot the task as README.md's "Submitting a task" says.
