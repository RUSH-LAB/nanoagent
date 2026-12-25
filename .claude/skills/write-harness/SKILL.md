---
name: write-harness
description: Add a coding harness to the benchmark (its pinned CLI and its runner), or improve a provided one as a variant with more tools or a system prompt addition. Use when asked to add, write, improve or fork a harness.
---

# Write a harness

The argument is the harness name `<name>`: lowercase letters, digits and `-`, never `--`, and not the name of a harness the benchmark already has.

## 1. What a harness is, and what stays fixed

A harness is the agent program around the model: its loop, its tools, its prompts. The benchmark runs every harness the same way (README.md, "A run"), so that two harnesses on the same model and cases differ only in themselves:

- the same model, through `benchmark/proxy.py`, with one provider, reasoning effort and output limit for every call;
- the same sandbox: its workspace, its own home and temp folders, no network but the model proxy and the case's hosts;
- the system prompt `You are a helpful assistant.`, the case's prompt verbatim and the task's skill installed where the harness reads skills;
- a single agent loop, its subagent tools off;
- a transcript built from what the harness reports, every kind of event it can report listed from its source at its pinned version.

A harness's name and version are in every run folder's name and `result.json`, so its runs never mix with another's. Change the harness and its version changes, which starts its runs afresh.

There are two paths:

- **B. Improve a provided harness** (claude, codex, hermes, pi or dsh) by giving it more tools, as MCP servers, or adding to its system prompt. You write a variant: one folder, `harnesses/<name>/`, and no code in `benchmark/`. Section 2.
- **A. Add a harness** with its own CLI: a CLI of your own, a fork of an open-source one, or a fork of a provided harness. Choose this path for any change to a provided harness's code (its loop, its context handling, its built-in tools) or its settings. You pin the CLI and write its runner. Section 3.

## 2. Path B: a variant

```
harnesses/<name>/
  harness.yaml      base, and maybe system_prompt and mcp_servers
  ...               the files its MCP servers run (optional)
```

`harness.yaml` holds `base`, the provided harness it improves, and either or both of:

- `system_prompt`: text added after the benchmark's system prompt, after a blank line.
- `mcp_servers`: the tools it adds, each an MCP server the harness starts over stdio: `<server>: {command: <program>, args: [<arg>, ...]}`. A server's name is 1 to 32 letters, digits, `_` or `-`. An argument (or command) starting with `./` names a file in this folder.

No other key is allowed. That keeps a variant to adding tools and prompt text, which every harness takes the same way. Example (`examples/pi-calc/`, beside this file): pi with an exact-arithmetic tool.

```yaml
base: pi
system_prompt: Use the calc tool for every calculation instead of doing arithmetic in your head.
mcp_servers:
  calc: {command: python3, args: [./calc_server.py]}
```

**The MCP server** is a program speaking MCP over stdio: JSON-RPC 2.0, one message per line. It answers `initialize`, `tools/list` and `tools/call` (and `ping`), and ignores notifications. `examples/pi-calc/calc_server.py` does all of that in about 80 lines of standard-library Python, so copy it and change the tool. The harness starts it inside the run's sandbox, so it sees only what the harness sees: it writes only the workspace and the run's home and temp folders, and it reaches no network but the case's hosts. `python3` there is the task's Python environment, which holds only the task's packages, so a Python server uses the standard library alone. `node` (Node 26) is there too. Keep everything a server needs in this folder.

**How each base offers the tools**, each in its own way, which is part of that harness:

| base | how it starts the servers | what the model sees |
|---|---|---|
| claude | `--mcp-config` and `--strict-mcp-config` | `mcp__<server>__<tool>`, found first through its ToolSearch tool (Claude Code defers MCP tools) |
| codex | `mcp_servers.<server>`, `required` | `<tool>` in namespace `mcp__<server>`, found first through its tool_search (Codex 0.167.0 always defers MCP tools) |
| hermes | `mcp_servers` in its config.yaml | `mcp__<server>__<tool>` |
| dsh | one `@deepseek-ai/dsh-mcp-client` plugin per server | `mcp__<server>__<tool>` |
| pi | pi's own MCP client (`@earendil-works/pi-mcp`) in its runner | `mcp__<server>__<tool>` |

A server that fails to start fails the run, whatever the base.

On claude and codex a variant with MCP tools pays for them on every run: a tool_search call before the model can use a tool, and the extra tool definitions in every model call, even when the tool is never called. Weigh an efficiency idea built as an MCP tool against that cost, or build it on pi, hermes or dsh, which don't defer.

**Run it.** The variant's version is its base's release and the code hash of its folder's git-tracked files, e.g. `1.8.0+e080b5ce`. So `git add harnesses/<name>` before running (an untracked folder fails, naming the reason), and every edit to it makes a new version:

```bash
git add harnesses/<name>
./run.sh run task=bill-split "case='001'" harness=<name> model=deepseek/deepseek-v4.1-flash-1017
```

Its run folder is named `harness-<name>--harness-version-<release>+<hash>`. Its `result.json` holds `run.harness` and `run.harness_version`, and `given.harness` holds its `harness.yaml` as written. The base's own records are in `raw/<base>/`.

## 3. Path A: a new harness

**The CLI** must:

- run headless from one command, taking the prompt on stdin or as an argument;
- take the model's base URL and the name of its key's variable (or the key in a variable), for an API OpenRouter serves (chat completions, Responses or Messages);
- take a system prompt, replacing its own or added to it;
- stream every model response: the proxy reads each call's tokens and cost from the stream, and a run whose response reports no usage fails;
- report what it does as it goes, as JSON lines on stdout, or in a session record it keeps: every model call, tool call and tool result;
- read skills from a folder in its home;
- run as a single agent loop, or let its subagents be turned off.

**Steps:**

1. **Pin it.** An npm CLI goes in `benchmark/harnesses-npm/package.json` at an exact version (`npm install` there updates the lock), with its package named in `harnesses.NPM_PACKAGES`. A Python CLI goes in `pyproject.toml`'s `dependencies`, at an exact version or as a git source pinned to a commit (`"<cli> @ git+https://github.com/<you>/<cli>@<commit>"`); `uv lock`. Then `bash install.sh`. A fork is your own fork of the harness's repository, public in your GitHub account, pinned at an exact commit; a pull request to the harness's own project is separate and not required.
2. **Write its runner**, `run_<name>(workspace, prompt, options)` in `benchmark/harnesses.py`, and add it to `RUNNERS`. It:
   - emits `{"type": "prompt", "text": prompt}` with the prompt verbatim, then starts the CLI with `stream_child` in `workspace` (the run's sandbox is already around it);
   - gives the CLI `options`' `model`, `base_url`, `api_key_env` and `system_prompt`, plus `context_window` and `input_modalities` wherever the CLI has a setting for them, gives each server of `mcp_servers` `tool_timeout` as the seconds one tool call may take, and turns its subagents off;
   - lists in a set every kind of event or record the CLI can report at its pinned version, naming the source file it came from, and fails the run on any other kind;
   - relays each kind as the runner protocol's events (`harnesses.py`'s header): `call` and `delta` for a model call, `tool_start` and `tool` for a tool call, `note` for an error, retry or compaction. It profiles them with `StreamProfiler` (model start and end with the call's usage, tool start and end, `emit_step` for each step);
   - keeps the CLI's own output and session files in `options["raw"]` (`stream_child`'s `tee`, `keep`);
   - checks that the version the CLI reports is the pinned one, and returns `done(version, answer, profile, error, reported)`.

   `examples/minicli/` is a whole Path A: `minicli.py`, a coding agent CLI of about 110 lines (one bash tool, streamed chat completions, JSON-line events), its `pyproject.toml`, and `runner.py`, its runner as it goes in `harnesses.py`.
3. **Register it**: a member of `run.Harness`, a branch of `run.harness_version` giving its pinned release, and its `harness_options` entry in `benchmark/config.yaml`, with `skills:` the folder of its home it reads skills from. Name it in README.md's "A run" wherever the provided harnesses are listed (how it gets the system prompt, the date, the context window, where its event list comes from).
4. **A fork of a provided harness** reports the same events as its base, so its runner is the base's `run_<base>` with its own binary and version. Its event lists hold only while the fork leaves its event format unchanged; list them again from your fork's source if you change it.

Then run it on 2 cases as in section 2, `harness=<name>`.

## 4. Prove it, then compare

1. Run 2 cases. Read each run's `transcript.json`: your tool calls (by name, with their results), the model calls, and `result.json`'s tokens, cost and result. For a variant, see that the model actually calls your tool, not only that it is offered.
2. Compare with the base (Path B) or the provided harness you started from (Path A) on the same model and the same cases: `./run.sh sweep 'tasks=[<task>, ...]' 'harnesses=[<base>,<name>]'`, then `./run.sh view`. Only the harness differs.

The benchmark's version stays as it is: your harness has its own name and version, and the reference harnesses' runs stay current.

## 5. The pull request

Push a branch of your fork of the benchmark repository and open the pull request from it against `student-benchmark` (`appendix/announcement/final-project.md`, Step 5), separate from any task fixes. It holds:

- **Path B**: the folder `harnesses/<name>/`, and nothing in `benchmark/`.
- **Path A**: the pin (`package.json` and its lock, or `pyproject.toml` and `uv.lock`), the runner and its registration, and README.md's mention of it.
- **The comparison**, in its description: for your harness and its baseline, on the same model and cases, each case's result and the totals of right answers, tokens, cost and seconds, from the runs' `result.json`, with the commands that made them.

It holds no run folders (`outputs/`), no `.env`, and no change to how a provided harness runs.

## 6. Checklist

- [ ] `<name>` is new, lowercase, without `--`.
- [ ] Path B: `harnesses/<name>/harness.yaml` holds `base` and only `system_prompt` and `mcp_servers`; every `./` file is in the folder; the folder is git-tracked.
- [ ] Path B: each MCP server runs with what the sandbox has (the standard library of the task's `python3`, or `node`) and answers `initialize`, `tools/list` and `tools/call`.
- [ ] Path A: the CLI is pinned to an exact version or commit, and `bash install.sh` installs it.
- [ ] Path A: the runner hands over the prompt verbatim, sends every model call through `options`' `base_url`, uses the system prompt, turns subagents off, relays every event kind from a list cited to the CLI's source and fails on any other, keeps the CLI's records in `raw`, and checks the version.
- [ ] 2 cases ran to a result, and their transcripts show your tools called and their results.
- [ ] The comparison with the baseline uses the same model and cases.
- [ ] `uv run ruff check .` passes.
