# Student benchmark

```bash
bash install.sh     # the exact setup from lock files: harnesses and packages (needs Node 26.12.1 and uv 0.13.10)
./run.sh sweep      # every case of every task × harness × model in benchmark/sweep.yaml, 8 runs at once
./run.sh view       # the dashboard of the finished runs
./run.sh check task=<task>   # whether a task may be submitted, with no model call
./run.sh review     # a static site of every task to review by eye, written to outputs/review/
```

Every run is one case of one task on one harness and model, its own process, and the sweep schedules each one on its own: the next starts as soon as one ends, so a task's cases run at the same time like any other runs. At most 8 go at once (`max_parallel`), few because some cases query live public services whose rate limits we leave alone.

To add a model, add its OpenRouter id to `Model` in `benchmark/run.py` and an entry under `models` in `benchmark/config.yaml` with its settings: `provider`, the one OpenRouter provider every call goes to (no fallback), by its slug (`nebius`, not `Nebius`), `max_output_tokens` and `context_window`, that provider's output and context limits, `input_modalities` (`[text]` or `[text, image]`), and `prices` (USD per million tokens: `input`, `cached_input`, `cache_write`, `output`). All of them are on the model's page on OpenRouter (`openrouter.ai/<id>`): its Providers tab lists each provider with its context, max output and prices, and its overview gives the input modalities. Pick a provider that supports tool calling, and use its input price as `cache_write` when it lists none. Then name the model in `models=[...]` of a sweep. Each model's runs use only its own entry, so adding one changes no other model's runs.

OpenRouter reserves credit for every model call in flight, as much as it could cost at the output limit, and refuses one it cannot reserve for (402), which fails the run. So before any run starts, the sweep checks that the key can pay now for one such call per run going at once, and fails if it cannot.

A run builds its task's Python environment offline, from the packages in `.cache/uv-env`. So before any run starts, online and outside the sandbox, the sweep fetches there the packages of each of its tasks, once per task, and `./run.sh run` those of its own task: with them all there already, as for a run the sweep started, this is only uv's check of the lock (a few hundredths of a second). A lock that cannot be fetched fails the run, or the sweep, before any run starts.

`./run.sh review` (`benchmark/review.py`, `benchmark/review.yaml`) writes, with no model call, an index of the tasks, searchable, with chips for dates that move with the run and a live service, and a page per task with its skill's description and `## Output format` and each case's prompt, attachments and EXPECTED behind a click, in light and dark. A case is shown as a run started now gets it, a relative one rendered for today, and its EXPECTED is computed as a run computes it, by its verifier in its task's env/. It prints the site's path, and fails if a verifier cannot compute EXPECTED or a link points at nothing.

Course staff's next announcement to students is in `announcement/`: `final-project.md`, the benchmark update and the final project, and `handoff.md`, how to hand the final project to a coding agent.

## A task

```
tasks/<category>/<task>/
  skill/<name>/SKILL.md      how to do the task
  skill/<name>/tools/...     general programs the skill gives the agent, any language (optional)
  env/.python-version, pyproject.toml, uv.lock   the Python environment every run gets, preinstalled
  env/<tool>/                a uv path package that builds a pinned native tool (optional)
  use-cases/NNN.json         exactly 5, one per use case: {"prompt", "verifier"}, maybe "files", "hosts" and "dates"
  use-cases/files/NNN/...    the files case NNN's workspace starts with (optional)
  verifiers/verifier_NNN.py  one per case
```

Each student writes five tasks, each one skill and its five use cases. The benchmark only runs tasks; Claude Code writes them with the project skill `/write-task <task>` (`.claude/skills/write-task/`), which is how to write a task. `submissions/<task>/` holds each student's submission, `submissions/invalid.json` lists the submissions that are not valid tasks, and why, and `submissions/duplicates.json` lists the duplicates, each credited to its author and merged into the kept task it names.

- **SKILL.md**: frontmatter `name` and a one-line `description` (30–200 characters), then the rules in plain English, as natural as instructions a person writes for a colleague. It is general (no case data or answers, never `answer.json`), and its section `## Output format`, which the verifiers check and nothing else, states exactly what the final reply's `<answer> ... </answer>` block at its end must hold and which workspace files must exist (name, columns, order, number format) or must not change, and may give the agent tools: general programs of any kind in `skill/<name>/tools/`, holding no case data, each described in SKILL.md in plain English.
- **env/** (required, self-contained): `.python-version` (the exact Python, e.g. `3.13.17`), `pyproject.toml` and `uv.lock` (the exact packages), the Python environment every run of the task gets. The runner builds it offline, from the packages fetched before the run (see above), before the harness starts, off its clock, outside the workspace, and makes it the agent's active `python`, so no agent spends tokens setting up Python. The task's verifiers run in it too. `dependencies` lists exactly what the skill's tools, the job or the verifiers need (often nothing); lock it with `uv lock` in env/. A native tool no wheel ships (an engine such as Stockfish) is a uv path package in env/, such as `env/stockfish/`, that builds it from its pinned source at fetch time, with the host's C++ compiler, and installs it into the environment.
- **The prompt**: one clear request in plain human language, with no code, data syntax, tables or code blocks. It is self-contained: small data told in words, anything a person would attach a starting file it mentions naturally. It never mentions the skill (no "use the X skill to ...") or `answer.json` and never restates a rule the skill decides. The situation is real: the starting files are what the person actually has, in the form they have it, and no sentence exists only to make the task work. What a person would just say (names to watch, a date) is in the message in plain words, never in a file made for the task. No prompt is generated from a template: each is written by hand as its own person in their own situation, never a pattern with names or numbers swapped, and starting files hold real or realistic data, never seeded random filler.
- **Five cases** that differ in substance (a typical case, edge cases, a tricky rule), each with EXPECTED computed by its verifier's code, never by a model, and none whose answer changes over time (a live service with a fixed answer is fine).
- **Workspace files** (`"files"`) are copied into the agent's workspace before it starts. A uv project among them is synced offline before the harness starts, off the clock.
- **Network**: none but the model, unless the case lists the hosts it needs (`"hosts"`); only those are reachable, over HTTPS.
- **Dates**: a run's date is the host's local date when it starts, the date the agent learns from its harness and machine, as in real use: Claude Code, Codex and Hermes write today's date into their own prompt ("Today's date is ...", `<current_date>`, "Conversation started: ..."), dsh and pi write none and leave it to the environment (`date`, Python's clock). No prompt says what today is. A case whose answer depends on today's date says `"dates": "relative"`: every date in its prompt and its UTF-8 text files is a placeholder, `{{STEPS}}` or `{{STEPS|FORMAT}}` (`benchmark/rundate.py`; e.g. `{{+35d|%B %o}}`, "February 2nd"), rendered for the run's date before the agent starts, so the agent sees only natural dates and the answer is the same whenever it runs. A work event (a meeting, a travel day, a booking day, a deadline, a hearing, a conference, an approval) takes the step `>work`, the next weekday that is no US federal holiday (observed on the Friday before or the Monday after when it falls on a weekend), so that no run puts it on a weekend or a holiday; a date counted from it (the day before) is counted from the moved date, and a personal day or a weekend plan doesn't take it. Its verifier gets the date as `rundate.today` and computes EXPECTED from the rendered inputs. A run of a relative case that crosses local midnight fails with no result. `./run.sh check` renders and checks a relative case on every day of a year and February 29, and fails it if its answer changes beyond its dates moving with the run. Write-task's section 4a has the syntax.
- **The verifier**: Python defining `EXPECTED` and `check(run)`, which returns `{"correct": bool, "reason": str}`. It runs in its task's env/, in a Python of its own (`plugins.judge`: `-I`, with only its own folder importable), so it imports only the standard library, env/'s packages and the modules beside it. `EXPECTED` is the result in the skill's form: the list of lines inside the final reply's `<answer> ... </answer>`, or, when the answer is files the agent leaves, `{workspace path: text}`, or, when it is both, `{"answer": lines, "files": {workspace path: text}}` (one right result: the verifier may accept others, such as any real PDF where EXPECTED gives a text one). It is never a pasted answer: the verifier computes it with code from the case's original input, its starting files read from `tasks/<task>/use-cases/` (never from the run's workspace, which the agent may have changed) or the data its prompt tells in words, with the solver its five cases share beside them in `verifiers/`. Only what the input cannot give (such as what an image depicts) is held as ground-truth facts, and the rest is computed from them. `check(run)` compares the agent's answer with `EXPECTED`. `run` is the run's folder: `run / "workspace"` holds the files the agent left, untouched, `run / "transcript.json"` every entry of the run, its last reply among them, and `run / "raw"` the exact model requests and responses (outside the workspace: the agent never sees its own logs). Deterministic (no model, network, clock or randomness) and fast (it computes EXPECTED in under 30 seconds), it checks only what SKILL.md states, for the reply and the workspace; an answer in the reply is read only from the last `<answer> ... </answer>` block of the final reply, whitespace and blank lines ignored; it accepts every answer the skill allows, and its reason names the first mismatch. Only for a result the task's tools must produce (such as moves played by clicking in an app), it may also define `right_workspace(workspace, expected)`, which makes that result with those tools in a copy of the case's starting workspace so that `./run.sh check` can build a right run; it is never used when judging a real run. It computes EXPECTED and reads the final reply like this:

```python
import json
import re
from pathlib import Path

from payments import top_payer  # the solver the five cases share, in verifiers/payments.py

EXPECTED = [f"Top payer: {top_payer(Path(__file__).resolve().parent.parent / 'use-cases/files/001/payments.csv')}"]


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    lines = [line.strip() for line in blocks[-1].splitlines() if line.strip()]
    return {"correct": lines == EXPECTED, "reason": f"the answer is {lines!r}, not {EXPECTED!r}" if lines != EXPECTED else "the answer is right"}
```

## Submitting a task

A task lives in `tasks/<category>/<task>/`, `<category>` the folder of its review `feedback/<category>/<task>.md` (moving a task is one `git mv` in each); everything names it by `<task>` alone. A student adds `tasks/new/<task>/` in a pull request. It must pass `./run.sh check task=<task>` (`benchmark/check.py`), which checks what write-task's checklist marks (code): the layout, SKILL.md's frontmatter and its `## Output format`, env/ and its lock, ruff, the prompts, and every verifier, run in the task's env/: it computes EXPECTED in under 30 seconds, says right for a made-up run that gives EXPECTED, literally and with free text around the answer, and says wrong for the same run with one value changed, naming it. Then a pilot runs its cases on every harness: `./run.sh sweep 'tasks=[<task>]'`. A task every harness solves in all 5 cases does not separate harnesses and goes back for revision.

## A run

One case, one harness, one model. The harness gets the system prompt `You are a helpful assistant.`, the case's prompt as the user prompt, and its task's skill installed where it reads skills, and runs as a single agent loop (its subagent tools off). Every harness is told the model's context window and, where it has a setting for it, its input modalities (the model's `input_modalities` in `benchmark/config.yaml`: Codex's model catalog, pi's and dsh's model definitions, Hermes's `model.supports_vision`; Claude Code has none and may always send an image). Every shell the agent gets keeps the task environment first on PATH, so `python3` and `python` are its: no shell keeps the PATH of a login shell, whose macOS profile puts `/usr/bin` first (Codex runs with `allow_login_shell=false`; Hermes, which takes its shells' environment from one login bash, sources a file restoring PATH there, `terminal.shell_init_files`). The case's verifier runs in the run's task environment, which the harness reads but cannot write: once before the harness starts, so a verifier that cannot compute its `EXPECTED` fails the setup, and, when the harness ends without an error, to judge the run's folder, after `transcript.json` is written and before `result.json`. Every model call goes through `benchmark/proxy.py`, with the model's own provider and output limit and one reasoning effort for all harnesses. The proxy alone holds the OpenRouter key: the harness gets, in the key's variable, a token of its run's own that only that proxy accepts, which the proxy replaces with the key, so no agent ever sees the key; a POST without the token is answered 401. The only GET it passes on is of OpenRouter's public model list (Hermes reads its model metadata there), with no credential; any other (`/credits`, `/key`) is answered 404. Neither fails the run, since only a program the agent wrote sends one. The proxy answers a request for any other model than the run's with a 404 itself, without failing the run: such a request comes from a program the agent wrote, not from the harness. Claude Code's token count (`/messages/count_tokens`, which it asks before it hands the model a large file) goes to OpenRouter for the run's model, pinned to its provider, and is no model call: OpenRouter answers it 404, at no cost, and Claude Code decides on its own estimate; any other answer fails the run.

Every harness runs in a sandbox (`harnesses.coding_environment`): on macOS `sandbox-exec`, as this paragraph tells, and on Linux (and Windows, in WSL2) bubblewrap with every namespace its own (`harnesses.bubblewrap`), as its last sentence tells; either way with nothing outside its run but the runtimes it reads. It writes only its workspace, `raw/` and the home, temp and bin folders it gets in its run's sandbox folder, `~/.cache/taskbench/<8 random characters>/`, beside the task's Python environment: no system temp, no `/tmp`, and, whatever the checkout's path, short enough that a Unix socket in its temp folder fits macOS's 104-byte limit (a Python multiprocessing manager starts there, and Hermes's execute_code binds its RPC socket there, the longest; a run fails at its start if that one would not fit; a run folder's path is too long). Every other path does not exist, as it sees it: read, listed, stat'ed or tested, it answers that it is missing (the sandbox's `with errno ENOENT`), whether it is there (`~/.ssh`, the checkout's `.env`, the sandbox folder, the run folder, `outputs/`, `benchmark/`, the system's temp folder) or not, so a harness looking for a `.git` or a `package.json` above its folders finds none. What it reads is allowed by every spelling, each link on the way to it resolved in turn (`harnesses._spellings`), since the sandbox checks a path as it is spelled: uv names its Python installs by a minor-version link (a venv's `home`), a venv's python is a link, and `/etc` and `/var` link into `/private`. Of the folders above the ones it reads it sees each one's own metadata, so a path through it resolves, and lists only `/`, which dyld must open to find the system's shared library cache (a process it cannot open `/` in aborts before it starts). The Python runners run with `-P` and load `profiler.py` from its file (`run.RUNNER`), so they never list `benchmark/`. It reaches no network but two ports of localhost, its model proxy's and its egress proxy's (its case's hosts, `plugins.egress`), and the Unix sockets in the folders it writes; no other local service. It sees no process but its sandbox's own: the kernel's process table and every process's arguments (`sysctl` `kern.proc.*` and `kern.procargs2`, which the sandbox's process-info rules do not cover) and `sysmond`, from which `pgrep` gets every process on the machine with its command line, are denied, so `pgrep` and `ps` fail (`ps` is setuid, which the sandbox never runs) and a process it starts is known by the id its shell gives (`$!`). dsh syncs every folder above its home, up to `/`, when it stores an image it read, with no setting for where it stops: a preload turns those opens to its temp folder, so it opens nothing outside the run. Hermes 0.19.0's execute_code always binds its socket in `/tmp` on macOS, with no setting for it, so the runner redefines that one function with the folder Linux uses, the run's temp folder (`harnesses.hermes_socket_in_temp`), and fails if the shipped line is not there. macOS's developer tools in `/usr/bin` (git, make, cc) are xcrun shims, which write a cache in the system's temp folder on every call and run the tool with TMPDIR set to it: the tools themselves, in the active developer folder (`xcode-select --print-path`), come before `/usr/bin` on PATH, with SDKROOT set to its SDK, so none touches the system's temp folder. On Linux the same holds by namespaces: a read-only empty root holds only what the harness reads and writes, so every other path is missing (a folder above them holds only them), its own process namespace and `/proc` show it only its own processes, and its network namespace has only its own loopback, where a bridge listens on its two ports and relays each connection over a Unix socket in its sandbox folder to the real port; Python multiprocessing's semaphores get a `/dev/shm` of its own, gone with it. The sandbox folder is removed once the run is recorded (the verifier runs in its task environment), whether or not the harness failed; `raw/` keeps the harness's records.

Each run has its own folder in `outputs/`, named by its attributes:
`task-<t>--task-code-hash-<8>--benchmark-version-<v>--case-<NNN>--harness-<h>--harness-version-<v>--model-<m>--started-at-<YYYYMMDDTHHMMSSffffff>`

The task code hash covers `tasks/<category>/<t>/`, its paths relative to that folder; the benchmark version is `pyproject.toml`'s version; bump it when a change can alter a run's result, which retires the runs of the old version. Only runs of the current task code hash and benchmark version count. A run folder holds:

```
result.json       run, given, result, workspace and efficiency (run.Result)
transcript.json   every entry in time order, typed by run.ENTRY_TYPES, built from raw/
                  (tool_result_modified_by_harness: a tool result the harness changed, e.g. truncated, as it sent it)
workspace/        what the harness wrote
raw/model/        every model request and response as the proxy saw them
raw/<harness>/    the harness's own output and session files, untouched
setup_error.txt   only when setup failed before the harness ran
```

Each harness's runner relays what the harness reports into the transcript, and knows every kind of event or record it can report at its locked version, listed from the harness's own source or schema (in `benchmark/harnesses.py` and `benchmark/pi-runner/`, each list naming the file it came from): Claude Code's stream-json schema in its binary, with the Messages API stream events it passes through from the Anthropic SDK it bundles, Codex's `exec --json` events and session records at its release tag, Hermes's agent callbacks, dsh's `--json` events and session catalog, and pi's event types. Each kind is relayed with its meaning or ignored for a stated reason; a kind outside the list fails the run, which only a new harness version can bring, and its list is then made again from that version's source.

## Adding or improving a harness

A student's harness runs through the same `./run.sh` commands as the provided ones, under the same model, proxy, sandbox, system prompt and transcript rules, so it compares fairly with them on the same cases. Claude Code writes one with the project skill `/write-harness <name>` (`.claude/skills/write-harness/`), which has a worked example of each path:

- **A variant** improves a provided harness (claude, codex, hermes, pi or dsh): `harnesses/<name>/harness.yaml` names its `base` and adds tools as `mcp_servers`, MCP servers the harness starts in the run's sandbox, or a `system_prompt` added after the benchmark's (`run.variant`). It holds nothing else. Changing a provided harness's code or settings is a new harness, a fork. A variant's version is its base's release and the code hash of its folder (`<release>+<8 hex>`), its `result.json` holds its `harness.yaml` as `given.harness`, and its base's records are in `raw/<base>/`.
- **hermes-lean** (`harnesses.run_hermes_lean`) is Hermes at the release pyproject.toml pins with its settings changed for one-shot tasks: the memory, session_search, clarify, todo, tts and skills toolsets off, the skill preloaded into its SOUL.md, skill review off, one more turn asking for the answer in the skill's output format when the final reply lacks the tag block it names, and the sandbox's proxy variables passed to execute_code's scripts (`terminal.env_passthrough`). It gets the system prompt, the date, the context window and its skill as Hermes does, and reports Hermes's events; its release is hermes-agent's with `+lean.<n>`.
- **A new harness** is a CLI, the student's own or a fork, pinned like the others (`benchmark/harnesses-npm/` or `pyproject.toml`), with its runner in `benchmark/harnesses.py`: it hands over the prompt verbatim, sends every model call through the proxy, streamed, runs a single agent loop, relays every kind of event the CLI reports from a list cited to its source, and checks its version.

Its pull request holds `harnesses/<name>/` (or the pin and the runner) and its comparison with its baseline on the same model and cases. The benchmark's version stays as it is: the harness has a name and version of its own.

## Windows (WSL2)

The benchmark runs every harness in a Linux sandbox (bubblewrap), so on Windows it runs in Ubuntu under WSL2, never in PowerShell or Git Bash. Once:

1. **Install WSL2 and Ubuntu.** In PowerShell as administrator: `wsl --install -d Ubuntu`. Restart Windows when it asks. After the restart, check with `wsl -l -v`: Ubuntu must be listed with VERSION 2. If no distribution is listed, run `wsl --install -d Ubuntu` again; if it says VERSION 1, run `wsl --set-version Ubuntu 2`.
2. **Create your Linux user.** Open Ubuntu from the Start menu once, and pick a username and password when it asks. Everything after this runs as that user, never as root: a setup done as root puts the tools and the checkout in `/root`, where your user can't find them.
3. **Install the system packages.** In Ubuntu:

   ```bash
   sudo apt update && sudo apt install -y bubblewrap git curl build-essential
   ```

4. **Install Node and uv at the versions the repo pins** (Node 26.12.1, uv 0.13.10), then open a new Ubuntu window so they are on your PATH:

   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
   source ~/.nvm/nvm.sh && nvm install 26.12.1
   curl -LsSf https://astral.sh/uv/0.13.10/install.sh | sh
   ```

5. **Get the benchmark, install it and add your key** in Ubuntu, with the commands of Step 1 of `announcement/final-project.md`. They clone your fork into Linux's home (`~/student-benchmark`); keep it there, not in `/mnt/c`, which is slow and breaks the sandbox's paths. If `install.sh` says AppArmor refuses the sandbox its namespaces (Ubuntu 23.10 and later), run the `sysctl` command it prints and run it again.
6. **Check it works:** `./run.sh check task=<any task in tasks/>` must end with "passes every check".

From then on, run every `./run.sh` command in Ubuntu, from `~/student-benchmark`. `./run.sh view` prints a URL your Windows browser opens directly (WSL2 forwards localhost). You can open the folder from Windows as `\\wsl$\Ubuntu\home\<user>\student-benchmark`, or with VS Code's WSL extension, but run the benchmark and any coding agent inside Ubuntu.

## Reproducible setup

`install.sh` installs everything from lock files: claude, codex and dsh from `benchmark/harnesses-npm/package-lock.json`, pi from `benchmark/pi-runner/package-lock.json`, hermes and the Python packages from `uv.lock`, at the exact Node, Python and uv versions the repo pins. A run fails if its harness reports another version than the one it is named for.
