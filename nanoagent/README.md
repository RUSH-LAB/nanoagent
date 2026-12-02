# nanoagent

Install:

```bash
uv sync
```

Run:

```bash
uv run nanoagent --help
```

## Plugins

Every plugin declares the plugin format it follows, its spec, in `nanoagent.yaml`:
`spec: nanoagent.plugin/v0001`. Each spec is a folder of its own,
`src/nanoagent/plugin/v0001/`, holding the whole of it: its rules, the classes a
plugin's files name (`_ > nanoagent.plugin.v0001.ManifestConfig:`) and the page the
plugin is shown in, `page/` (`index.html` and the UI kit `kit/`). NanoAgent runs
every spec in `nanoagent.plugin.manifest.SPECS`, and a released spec's folder never
changes but to close a security hole, so a plugin keeps loading, running and
looking the same on every NanoAgent that runs its spec, whatever else a release
changes. A change a plugin could break on (its rules, the contract, the verifier
or the UI kit) is a new spec, the next folder (`v0002`), and NanoAgent keeps the
last for at least three minor releases; it refuses a plugin whose spec it does not
run, saying which it runs. A plugin made for NanoAgent 0.6 or earlier, which named
the NanoAgent it was made for (`nanoagent: ~=0.6.0`), moves onto
`nanoagent.plugin/v0001` with `nanoagent plugin migrate <folder>`.

A plugin is a folder with this standard layout
(`nanoagent.plugin.authoring.STANDARD_FILES` / `STANDARD_FOLDERS`):

```text
nanoagent.yaml   # manifest (a slimconfig ManifestConfig): spec, id, runtime, permissions, tools, tasks
contract.py      # each tool's and task's typed input and output: slimconfig Output classes
README.md
LICENSE
pyproject.toml
uv.lock
.gitignore
.env             # environment variable NAMEs the plugin needs, never values
src/             # the plugin's code, organized as it likes
tests/           # the plugin's tests, including test_verifier.py
verifier/        # deterministic verifier package, .py files only
ui/              # how the page draws task outputs: renderers.js and renderers.css
product/         # the product page: product.yaml and icon.svg
```

The rules come in two sets. A spec's rules, in the docstring of its package
(`nanoagent.plugin.v0001`), are what running and listing a plugin rely on: a
`.env` holding names only, a `contract.py` of declarations only (snake_case
tools, kebab-case tasks, classes named `...Input` and `...Output`), a
`nanoagent.yaml` that fills the spec's `ManifestConfig` under slimconfig's
rules (tables keyed by the contract's `Tool` and `Task`, the standard
`runtime.command` `[uv, run, --frozen, python, -m, plugin]`, a PEP 440
`version`), a deterministic verifier, a `ui/` and a `product/` (below).
`load_manifest` loads a plugin under them, and so does every install and
every tool call, which checks them again, so a plugin edited after it loaded
is refused too.

The template's rules, in the docstring of `nanoagent.plugin.authoring`, follow
what `nanoagent plugin new` writes (`nanoagent/plugin/template/`) and change
with it, so they hold only where a plugin is made and published
(`nanoagent plugin new`, `inspect` and `pack`, `check_plugin`), never where a
published one is installed or run: the layout above and nothing else at the
top level (but what tools create in a checkout: `.git`, `.venv`, `__pycache__`,
`.pytest_cache`, `.ruff_cache`, `.mypy_cache`, `.DS_Store`, and the coding
agents' instructions: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `TOOL_ARTIFACTS`,
none of them ever packed), its MIT `LICENSE` naming whoever built it, its
`.gitignore` entries, a `README.md` opening with `# <name>` with the sections
Tools, Layout and Develop and run and every tool and task named under Tools,
and a `pyproject.toml` naming the project `nanoagent-<id>` at the manifest's
version, with the template's `requires-python`, dependencies and `slimconfig`
source and every other dependency bounded both ways. A `ready` plugin's
`product.yaml` is its own, not the template's placeholder. Either way
`PluginError` lists every violation at once (`nanoagent plugin inspect <path>`
prints them).

Each release is a git tag, `nanoagent-v<version>`, and
[CHANGELOG.md](CHANGELOG.md) says what it changes for plugins.

Before each launch NanoAgent checks the plugin's environment: `NANOAGENT_WORKSPACE` plus each `.env`
name taken from NanoAgent's own environment, which must be set, and a `uv.lock` that matches `pyproject.toml`.
It refuses to launch otherwise. It then starts the declared MCP runtime with that same
environment, builds every input and output into its contract class
(`slimconfig.build_output`), and runs the verifier, which gets the same typed
values, before and after each tool call. Every JSON Schema NanoAgent shows (to
MCP, the agent and the web) is `slimconfig.output_schema` of a contract class.
A tool that fails raises; NanoAgent sees an MCP error, never an `ok: false`.

Every task in `nanoagent.yaml` declares its `runner` and a `reference`; its
input and output classes are the contract's `TASKS` entry. A run config's
`arguments` is the path of a JSON file holding that input, a slimconfig record
naming its class under `"_"` (`{"_": "contract.<InputClass>", ...}`):

- **`runner`:** `tool` means one tool called directly with the task's input;
  the task's classes are the tool's, and its output is the tool's. `agent`
  means an agent works the task with the task's tools and ends by calling
  `submit`, a tool NanoAgent adds that takes the task's output class: the last
  submission is the task's output, and an agent that never submits fails the
  task. No plugin tool is named `submit`. `decide` means a model only decides:
  NanoAgent calls the task's tools and builds its output, every value an Enum
  or bool the model chose, or one of exactly its type copied from the task's
  input or an earlier tool output (never the reference tool's). A slot with one
  option is copied with no question; NanoAgent refuses a decide task with a
  field it cannot fill that way.
- **`reference`:** either `null` or a tool outside the task's tools that takes
  the task's input. NanoAgent runs it before the task and pins its output as
  the ground truth. This is how a verifier checks against arXiv without
  network access.

The verifier is plain code, never an LLM judge. `verifier/__init__.py` defines
three functions:

- `verify_input(tool, value)` and
  `verify_output(tool, input_value, output_value, workspace)`, run on every
  tool call;
- `verify_task(task, arguments, output, reference, workspace)`, run once on
  the task's output, with the pinned reference.

Each returns `valid`, `score` (0 to 1), `message` and `details`. Other modules
in `verifier/` are imported relatively. NanoAgent enforces determinism
(`nanoagent.plugin.verifier`):

- **Static check when the plugin loads.** Each verifier module may import only pure
  standard-library modules (`re`, `json`, `pathlib`, `math`, `hashlib`, ...).
  No `eval`/`exec`/`open`/`getattr`, no private attributes, no file writes.
- **Sandboxed run.** Each call runs in a fresh `python -I` with networking and
  process launching disabled and new imports blocked.
- **Called twice.** The two verdicts must match, or the run fails.

### The reference plugin and starting a new one

NanoAgent ships no plugin. Each lives in its own repository and is published to
RUSH's marketplace from it, as
[arxiv-source](https://github.com/zeyuyang8/arxiv-source) is.
arxiv-source is the reference every plugin follows. It searches arXiv, then
fetches and saves papers' LaTeX source. It has an MCP server with a `TOOLS`
table, one module per tool in `src/plugin/`, a schema pair per tool, and one
verifier module per tool. Start a new plugin with the same structure (the
folder name is the plugin id):

```bash
uv run nanoagent plugin new ../my-plugin
```

This copies the template (`nanoagent/plugin/template/`) with one working
`write_note` tool and writes `uv.lock`. The new plugin already passes every
rule. The plugin's README says how to add a tool. Each plugin is its own uv
project with its own tests: `uv run pytest` in its folder.

Inspect a plugin:

```bash
uv run nanoagent plugin inspect ../my-plugin
```

Two commands run a plugin's task, both slimconfig runs (`config=<run.yaml> home=<run folder>`).
Their config names the plugin, the task, and the task's `key=value` arguments.

- **`nanoagent plugin run`** (`PluginRunConfig`) runs `tool` tasks.
- **`nanoagent plugin agent`** (`PluginAgentConfig`) runs `agent` and `decide`
  tasks. It adds `llm` (Bedrock, or OpenRouter in a
  `PluginOpenRouterAgentConfig`) and `harness` (the loop's limits) to the
  config, and `reference.json` and `messages.json` (ATIF) to the run folder.

Every run folder holds `workspace/`, `result.json` (the task's output) and
`verdict.json` (the `verify_task` verdict), and the run exits 1 unless the verdict is valid. A plugin may write
only to its workspace, which NanoAgent passes as `NANOAGENT_WORKSPACE`.

- **Input files.** A config's `inputs:` lists files the task reads. They are
  copied to `workspace/inputs/<file name>` before the task starts, and into
  the reference tool's scratch workspace too, so arguments name them as
  `inputs/<name>`.
- **One plugin process per run.** An agent run keeps one plugin process
  (`nanoagent.plugin.PluginSession`) for the whole task, so a plugin can hold
  state, such as a browser, between calls. The environment is checked once. Every call is
  still checked against the rules, both contract classes and the verifier.
- **Images.** A tool response's `images` field (a list of
  `{"media_type": "image/png", "data": <base64>}`) is shown to the model as
  images, not text. Only the Bedrock backend supports this; the OpenAI-
  compatible backends refuse it.

### Plugin front ends

What people see of a plugin lives in two folders, and nowhere else.

`product/` is the plugin's product page, what a catalog such as RUSH's
marketplace shows before anyone downloads it. It holds exactly two files.
`product.yaml` fills `ProductConfig`: a `tagline`, a `summary`, 2 to 4
`highlights` and 2 to 5 `steps`, written for the people who use the plugin
rather than for developers. `icon.svg` is the app icon, at most 64 KB, and
it may only draw: no scripts, event handlers, embedded content, or links
outside itself. A plugin's catalog entry (`GET /v1/packages`, `GET /v1/installs/<sha256>`) has both as its `product`,
with the icon as a `data:` URL for an `<img>`. Where the plugin may connect
and write comes from its manifest's `permissions`, so the page never restates
them.

Every plugin's page is NanoAgent's: a chat with the plugin's agent. A person
says what they need; the agent, whose only tools are the plugin's tasks (one
per task, named by its id and taking its input), runs the task that does it
the verified way, and answers in a sentence or two. Each task it ran shows in
the chat as a chip, and its result card (the task's output, with its verdict as
a badge) beside the chat, on the right. RUSH shows the
page in a sandboxed iframe, in the kit's frame of two tabs. **Dashboard**,
where the app always opens, lists the member's sessions with the plugin,
newest first, with what each ran and cost, to resume one or start a new one.
**Session** is the chat: the open session or, with none open, a new one, which
is only kept once it first chats. The host keeps each session's conversation,
task results included, so a resumed session shows it again.
NanoAgent serves an installed plugin's page at `GET /v1/installs/<sha256>/ui/<uiVersion>/<path>`, where
`uiVersion` is the catalog's digest of the page and the files are cached forever, under a
Content-Security-Policy with `connect-src 'none'`, so the page can't reach the
network and talks to NanoAgent only through the host's `postMessage` bridge,
protocol `nanoagent.ui/v1`. The bridge's methods are `describe`, `prompt`,
`cancel`, `sessions.list`, and `session.get` / `start` / `resume` / `archive`
([docs/plans/plugin-ui.md](docs/plans/plugin-ui.md)).

A plugin's `ui/` says how to draw its outputs, and nothing else: an output is
drawn from its JSON Schema (an object as labelled fields, a list of objects as
a table, a list as a list, text, links, numbers, yes or no) unless
`ui/renderers.js` draws its class. NanoAgent serves the page from the plugin's
spec, `src/nanoagent/plugin/v0001/page/` (`index.html` and the UI kit `kit/`),
so every plugin gets the kit of the spec it was made for, and refuses a plugin
unless:

- `ui/renderers.js` and `ui/renderers.css` exist, and `ui/` holds no
  `index.html`, `kit/`, `app.js` or `app.css`;
- `renderers.js`'s default export is an object literal of renderers keyed by
  the output classes of the plugin's tasks, each
  `(value, {task, verdict, send}) => Element` (`{}` in the template);
- every script imports only by a literal `./` or `../` path, of the kit's
  modules (`./kit/components.js`) or the plugin's own files in `ui/`: no URLs,
  no package names, no computed `import()`;
- no script names `document`, `window`, `parent`, `fetch` or another page,
  host or network global (`UI_GLOBALS`), or reaches for `.ownerDocument`,
  `.parentNode`, `.host` or another way out of its output (`UI_PROPERTIES`).

The kit draws each renderer's output in a closed shadow root of its own, the
only place `renderers.css` applies, so a plugin's scripts and styles never
reach the page's layout; the page's Content-Security-Policy refuses them the
network.

Renderers build from `./kit/components.js` (`h`, `icon`, `plural`,
`dataTable`, `statusPill`, `disclosure`, `markdown`, `schemaView`) and
`kit.css`'s look, in light and dark. The full API is in
[docs/plans/plugin-ui.md](docs/plans/plugin-ui.md).

The chat's task tools run a task the verified way (reference, tools, agent or
decider, then `verify_task`) in the caller's workspace with the same runner,
`nanoagent.plugin.tasks.run_task`, as `nanoagent plugin run` and `agent`.

Each declared plugin tool is also available as a regular NanoAgent `Tool`
through `nanoagent.plugin.plugin_tools(manifest, workspace, names)`.

The web service runs only plugins it installed, each from a package (below)
and known by the package's sha256 (`nanoagent.plugin.install`). RUSH Lab
installs the plugins each workspace added from its marketplace, and shows them
as apps:

- `PUT /v1/installs/{sha256}` installs the package in the body, whose sha256
  it must be: it is checked against every plugin rule, opened under the
  `installs` folder in `WebConfig`, and its environment built with
  `uv sync --frozen`. The reply is the plugin's catalog entry with its
  `uiVersion`, or 422 with every broken rule. Installing it again returns it.
- `GET /v1/installs/{sha256}` returns that entry, or 404 for a package not
  installed. A finished install is kept on disk, so the caller that installs
  again after a restart gets it without a sync.
- `POST /v1/workspaces/{workspace}/installs/{sha256}/runs` runs a prompt on an
  agent that has the plugin's tools. The body is a run request and the reply is
  a run stream.

Every process a plugin brings (its MCP server, verifier, and the
`uv sync` that installs it) runs in the sandbox `WebConfig.sandbox` names
(`nanoagent.plugin.sandbox`). `bwrap` gives it new namespaces, an
empty environment, the system and the plugin's own folder read-only, and only
the run's workspace to write. Its only network is an HTTPS proxy
(`nanoagent.plugin.egress`) that reaches the hosts the plugin declares in
`permissions.network.hosts`, and only public addresses; installing also
reaches the package index and GitHub. A sandboxed plugin gets no environment
variables, so one that declares any is refused. The server proves the sandbox
holds before it serves anything, and refuses to start if it does not.
`sandbox: none` runs plugins as plain processes. Railway runs `none` for now,
because its containers refuse bwrap the namespaces it needs, so add only the
plugins you trust; what to build instead is in
[docs/plans/plugin-sandbox.md](docs/plans/plugin-sandbox.md).

The workspace is a scratch folder for one run, named by the caller, under the
`workspaces` root in `WebConfig`. The caller fills it before the run, reads it
back after, and then removes it, through these endpoints under
`/v1/workspaces/{workspace}`:

- `GET files` lists every file and folder.
- `GET` and `PUT` on `files/{path}` read or save one file. `PUT ?create=1`
  refuses to replace an existing file. Saves are capped at `max_file_bytes`.
- `DELETE` on the workspace itself removes it and everything in it.

Paths stay inside the workspace and never cross a symlink. A name already
taken returns 409. NanoAgent keeps nothing between runs, so no volume is needed.

### Plugin packages and the marketplace

A package is a plugin in one file, for RUSH's marketplace (`/marketplace`),
where people download plugins and share their own. `nanoagent plugin pack
<folder> <file.tar.gz>` writes one: the plugin, which must follow every rule,
under a single `<id>/` folder, without what its `.gitignore` ignores, packed
the same way every time (`nanoagent.plugin.package`). To use a downloaded one,
unpack it with `tar xzf` and run it like any plugin folder. The web service
serves packages, and runs one only once it is installed (above):

- `GET /v1/packages` lists the plugin directories under `packages` in its
  `WebConfig` (on Railway, none) with their catalog entries.
- `GET /v1/packages/{id}` downloads one.
- `POST /v1/packages/inspect` checks an uploaded package without running any
  of it. The package must unpack to plain files under one folder named by the
  plugin id, within the limits in `nanoagent.plugin.package`. The plugin is then
  loaded in a separate Python process with an empty environment, so a manifest
  cannot interpolate the host's secrets. The reply is the plugin's catalog
  entry, or 422 with every broken rule.
- `GET /v1/packages/inspect/{sha256}` answers as that check did for the package
  with that sha256, kept while NanoAgent runs, or 404 until it is checked.
- `POST /v1/packages/source?path=<folder>` packs a plugin from its source: the
  body is a repository archive (GitHub's `.tar.gz` of one commit, its files
  under one top folder), and `path` the plugin's folder in it. Only that folder
  is unpacked, under the same limits, and it is packed in the same isolated
  process, then checked as above. The reply is `{"package": <catalog entry>,
  "data": <the package, base64>}`, or 422 with every broken rule. RUSH
  publishes plugins to its marketplace this way, from a GitHub URL.

### Plugin environments

Plugins are independent packages. Each plugin owns its `pyproject.toml`,
dependency declarations, source tree and tests; plugins do not depend on a
shared workspace environment.

When a set of plugins is loaded, NanoAgent should resolve them together and
group them into the fewest dependency-compatible runtime environments. All
plugins whose requirements can be resolved together share one cached
environment. A separate environment is created only when dependency conflicts
make sharing impossible.

Runtime environments should be keyed by the selected plugin versions,
dependency requirements, Python version, platform and resolver settings so an
equivalent plugin set can reuse an existing environment. This preserves package
independence and conflict isolation while avoiding one environment per plugin.

## Harnesses and trajectories

`nanoagent.harness` is the stable interface shared by the NanoAgent harness and
out-of-process harnesses. It normalizes requests, progress events,
capabilities, availability and results while keeping model- and
harness-specific code behind adapters.

NanoAgent keeps its detailed native trajectory format and can also export an
`AgentResult` to the portable ATIF format with `nanoagent.trajectory.to_atif`.

### Amazon Bedrock

Bedrock is the default: `mgen` runs Claude Opus 5.5 (`us.anthropic.claude-opus-5-5`) in
`us-west-2` through the Bedrock Converse API, using the standard AWS credential chain. The
NanoAgent harness configures it as:

```yaml
model > nanoagent.runtime.config.ModelConfig:
  model: <bedrock-model-or-inference-profile-id>
  provider: bedrock
  base_url: null
  api_key: null
  aws_region: us-west-2
  aws_profile: null
  temperature: null
  max_tokens: 8192
  request_timeout: 900.0
  max_retries: 4
  extra_body: []
  input_price: 0.0
  output_price: 0.0
```

Third-party harnesses own their model transport, so their profile options configure Bedrock at
the CLI boundary. Model names are harness-specific and should be verified for each profile:

```yaml
# Claude Code
harness:
  type: claude
  options: [provider=bedrock, aws_region=us-west-2, aws_profile=my-profile]

# Codex (Amazon Bedrock's Codex-compatible provider)
harness:
  type: codex
  options: [provider=bedrock, aws_region=us-east-2, aws_profile=my-profile]

# PI
harness:
  type: pi
  options: [provider=amazon-bedrock, aws_region=us-west-2, aws_profile=my-profile]
```

Each `HarnessProfileConfig` is therefore a concrete, operator-approved model–harness pairing.
NanoAgent passes the profile's `model` through to that harness and does not silently substitute
another model when a pairing is unsupported.

The same profile registry is available to interactive and print modes. Add the profile files and
selection to an `InteractiveConfig`, then use that config for either command:

```yaml
profiles:
  - configs/profiles/claude-bedrock.yaml
  - configs/profiles/pi-bedrock.yaml
profile: claude-bedrock
```

```bash
nanoagent chat chat_cfg=my-chat.yaml
mgen --config my-chat.yaml -p "inspect this repository"
```

Native profiles retain NanoAgent's confirm/yolo/human tool modes. External harnesses own their
tool approval and execution behavior; interactive mode keeps their conversation history and sends
each follow-up through the selected harness.

## Read once, then recall

The agent loop re-sends every earlier tool result in full with each model request, although the
agent usually reads a large result once and afterwards uses only a few of its records. With
`recall: true`, each JSON tool result of at least 4,000 characters is shown in full once. After
the model's next reply, it is folded in every later request to its plain fields and the records
that reply referred to, and a `recall` tool shows the folded result, or any of its records, again.
Every shipped configuration sets `recall: false`, which leaves the loop unchanged.

```yaml
agent > nanoagent.runtime.config.AgentConfig:
  recall: true   # false: every tool result in full on every request
```

- `core/recall.py` splits a JSON result into records (list elements and long strings), builds the
  folded view and provides the `recall` tool. A folded view keeps the records the reply named only
  in its text or reasoning, and those it passed to a tool, latest first, up to a quarter of the
  result's length.
- `core/agent.py` adds the tool and, at the end of each step, folds the results the last request
  showed in full.
- `recall` is a required field of `AgentConfig` and `NanoAgentConfig`.
- `test/test_recall.py` covers records, folding, the view's contents, recall, results that are not
  folded, and the switch turned off.

**Evaluation.** Five RUSH Lab plugin tasks (finance-table-qa, lending-db-rewind, mate-in-n,
jwlieb-ci-repair, and wash-sale-lot-auditor as a control whose results are too small to fold),
45 cases run 3 times per harness, with the app's settings: temperature 0, at most 2,048 output
tokens per reply, 6 steps and 65,536 tokens per run. The baseline is `production` at `18945471`;
each model is compared only with itself.

| | DeepSeek V4 Flash | Claude Haiku 5.5 |
|---|---|---|
| Average input tokens per run | −19% | −20% |
| Same, on the tasks with large results | −22% to −31% | −20% to −32% |
| Successful runs (of 135) | 107 → 106 | 99 → 87 |
| Estimated cost per run, at OpenRouter's list price | −11% | −15% |

- **Prompt cache.** Folding changes earlier messages, so the provider's prompt cache can miss, and
  cost falls less than tokens: −5% for DeepSeek at a provider whose cached input is cheaper.
- **Step budget.** Re-reading a folded result takes a step. Claude Haiku 5.5 re-reads often
  (69 `recall` calls in 135 runs, against 11 for DeepSeek); on lending-db-rewind it then ran out of
  its 6 steps before submitting, and success fell from 29 to 15 of 30.

## Source layout

- `core`: the NanoAgent agent loop and tool primitives
- `harness`: normalized harness contracts, implementations and adapters
- `plugin`: reproducible MCP plugin packages
- `inference`: model clients, routing and serving
- `execution`: batch runs, events, task selection and logging
- `trajectory`: native and ATIF trajectory formats
- `benchmark`: evaluation protocols and scoring
- `cli` and `web`: user-facing interfaces
- `runtime`: configuration and compatibility imports for older module paths
- `js`: separately published Node.js client and harness packages

## Railway service

The repository includes a production container and private Railway service
configuration for RUSH Lab.

Required variables:

```dotenv
PORT=8787
OPENROUTER_API_KEY=...
NANOAGENT_API_TOKEN=...
```

Deploy the service without a public domain. RUSH connects over Railway's
private network using the same `NANOAGENT_API_TOKEN`.

Local development does not use this deployment unless `NANOAGENT_URL` is
explicitly set. RUSH's `npm start` uses the adjacent NanoAgent checkout.
