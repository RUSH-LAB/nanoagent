# Mystery Cipher

A `nanoagent.plugin/v0001` plugin, created by `nanoagent plugin new` with the
structure of NanoAgent's reference plugin,
[arxiv-source](https://github.com/zeyuyang8/arxiv-source).

## Tools

A puzzle is an English message encoded with a classical cipher: affine,
random substitution, Vigenère or a progressive shift (the shift grows each
letter). The agent is not told which: it must find the method and recover the
exact original text with general tools, within 12 tool calls per puzzle. All
puzzles and keys are fixed in `src/plugin/puzzles.py`; ciphertexts are
computed from them, so a run is reproducible with no network.

| Tool | Does | Code |
|---|---|---|
| `get_message` | Returns a puzzle's encoded message | `src/plugin/puzzles.py` |
| `letter_frequencies` | Counts each letter in a text, optionally every step-th letter | `src/plugin/cipher.py` |
| `substitute` | Replaces each letter by a 26-letter mapping | `src/plugin/cipher.py` |
| `shift_by_pattern` | Shifts each letter by a repeating list of amounts | `src/plugin/cipher.py` |
| `answer_key` | Returns the puzzle's true method, key and text; only the verifier's reference | `src/plugin/puzzles.py` |

`src/plugin/budget.py` caps the agent at 12 tool calls per puzzle; after that
every tool fails and asks it to submit.

### Tasks

| Task | Does | Runner |
|---|---|---|
| `get-message` | Shows a puzzle's encoded message | `tool`, with `get_message` |
| `crack-message` | Works out the cipher and recovers the message | `agent`, with `get_message`, `letter_frequencies`, `substitute`, `shift_by_pattern`; reference `answer_key` |

`crack-message` is valid only when the method and plaintext match the answer
key exactly (`substitution` also counts for an affine cipher, which is one). Its score is 0.2 for the method plus 0.8 times the share of
characters in the right place. The verifier first re-encodes the answer key's
plaintext with its own cipher code to check the key itself.

A submission with `gave_up: true` always fails (invalid, score 0); its attempt's own score is kept
in the verdict details as `attempt_score`.

## Layout

```text
.
├── nanoagent.yaml   # manifest (a slimconfig ManifestConfig): id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable NAMEs this plugin needs, never values
├── src/plugin/      # the MCP server: __main__.py, its IMPLEMENTATIONS, and the plugin's own modules
├── tests/
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

`contract.py` is the one place a value's shape is declared. Its `Output`
classes are the JSON Schemas the server offers and the agent sees, and every
input and output is built into its class on the way in and out: the server,
NanoAgent and the verifier all get typed values, never loose dicts. A tool
that fails raises; NanoAgent sees an MCP error.

To add a tool: add a `Tool` member, its input and output classes and its
`TOOLS` entry to `contract.py` (a snake_case name, classes named `...Input`
and `...Output`); write its implementation in `src/plugin/`, taking its input
and the workspace and returning its output; write its `verify_input` /
`verify_output` in `verifier/`, and tests for both. Then register it in
`src/plugin/__main__.py` (`IMPLEMENTATIONS`), `verifier/__init__.py` (`TOOLS`),
`nanoagent.yaml` (`tools`) and this README's Tools table; a task goes in its
Tasks table.

`LICENSE` stays the template's MIT license under your name, `.gitignore`
keeps its entries, and this README keeps its title and sections: NanoAgent refuses a plugin
that changes them (rule 10 of `nanoagent.plugin.manifest`). Renaming the
plugin means renaming it in `nanoagent.yaml` and this title together.

To add a task, add a `Task` member (a kebab-case id) and its `TASKS` input and
output classes to `contract.py`, and declare it in `nanoagent.yaml` with its `runner` (`tool`,
`agent` or `decide`) and a `reference` tool, or `null` if it has none. A `tool`
task's classes are its tool's; an `agent` task's agent ends by calling `submit`
with the task's output; a `decide` task's model only chooses, and every tool
argument and output field is an Enum or bool, or copied from a value of exactly
its type in the task's input or an earlier tool output. Then add the check of
its output, `verify_task(arguments, output, reference, workspace)`, to `TASKS`
in `verifier/__init__.py`. People use the plugin by chatting with its agent,
which runs its tasks and shows each output on the page (see `ui/`).

## Develop and run

```bash
uv sync --extra dev
uv run pytest
```

Publishing checks every plugin rule: push the plugin to a public GitHub
repository and run `rush publish <server> <github-url>`.
