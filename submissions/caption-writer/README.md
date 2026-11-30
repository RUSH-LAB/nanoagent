# Caption Writer

A `nanoagent.plugin/v0001` plugin for visual reasoning by a text-only agent: writing a caption that
tells two pictures apart. Its input is two small pictures, and the agent must write a short caption
that is true of the first and false of the second. The agent writes the caption itself rather than
picking one, and many captions are right, so the verifier reads the agent's caption and checks every
fact in it against both pictures, with no model.

A picture is 6 rows of 6 pixels, one color letter per pixel: `K` black, `W` white, `R` red, `G`
green, `B` blue, `Y` yellow, `O` orange, `P` purple.

```json
{
  "first":  ["RRWWWW", "RRWWWW", "WWWWWW", "WWWWWW", "WWWWWW", "GGGGGG"],
  "second": ["WWWWRR", "WWWWRR", "WWWWWW", "WWWWWW", "WWWWWW", "GGGGGG"]
}
```

The red sun is top-left in the first picture and top-right in the second, so `red in top-left`
tells them apart, and so do `no red in top-right`, `red in column 1` and `red in left half and green
in row 6`. `green in row 6` does not: it is true of both.

A caption is 1 to 3 facts joined by `and` or commas, each one of:

- `<color> in <region>`: at least one pixel of that color is in the region;
- `no <color> in <region>`: no pixel of that color is in the region;
- `<color> anywhere` or `no <color> anywhere`, for the whole picture.

Colors are written as words (or as their letters). The regions are `top-left`, `top-right`,
`bottom-left` and `bottom-right` (3 by 3 quarters), `top half`, `bottom half`, `left half`, `right
half`, `row 1` to `row 6` (from the top), `column 1` to `column 6` (from the left) and `middle` (the
center 2 by 2). Case, an optional "the" and extra spaces do not matter. A caption is right when every
fact holds in the first picture and at least one fails in the second.

The input is refused unless both pictures are 6 rows of 6 pixels of those letters, they differ, and
some caption tells them apart. A caption with several facts tells them apart only if one of its facts
does, so it is enough to try every single fact. Pictures are kept this small so that DeepSeek V4
Flash's reasoning fits inside RUSH Lab's 2048-token output limit.

## Tools

| Tool | Does | Code |
|---|---|---|
| `view_pictures` | Returns both pictures, the colors they use, the regions a fact may name and the question, and saves them as `pictures.json` in the workspace; it writes no caption | `src/plugin/captions.py` |
| `check_caption` | Says whether a caption is true of each picture, whether it tells them apart, which of its facts fail in which picture, or why it cannot be read | `src/plugin/captions.py` |
| `find_caption` | Finds one single-fact caption that tells the pictures apart; the `caption-the-difference` task's pinned reference | `src/plugin/captions.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `caption-the-difference` | Writes a caption that is true of the first picture and false of the second | `agent`, with `view_pictures` and `check_caption`; reference `find_caption` |

The task's input is the two pictures, as above. Its output is `{"caption": "..."}`.

The verifier (`verifier/`) reads captions and looks at pictures on its own, apart from
`src/plugin/`, and checks:

- `verify_input`: both pictures keep the rules above, and some single fact tells them apart.
- `verify_output` of `view_pictures`: the returned view is the `pictures.json` saved in the
  workspace, the question is the task's, and the pictures, colors and regions are the input's.
- `verify_output` of `check_caption`: every part of the check is what the caption's facts say of the
  pictures.
- `verify_output` of `find_caption`: its caption tells the pictures apart.
- `verify_task`: the input and the pinned caption again, then the agent's caption, with its own
  message for each way to be wrong: an empty caption, more than 3 facts, a fact that cannot be read
  (named, with its place), a caption not true of the first picture (`details` list the facts that
  fail there), or one also true of the second. Any caption that tells the pictures apart is right,
  scored 1.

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
├── .env             # environment variable NAMEs this plugin needs, never values (none)
├── src/plugin/      # the MCP server (__main__.py) and the regions, captions and tools (captions.py)
├── tests/           # test_captions.py (the tools), test_verifier.py (the verifier), evals/ (model runs)
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package: view.py, check.py, caption.py and checks.py
```

`contract.py` is the one place a value's shape is declared. Its `Output` classes are the JSON
Schemas the server offers and the agent sees, and every input and output is built into its class
on the way in and out. A tool that fails raises; NanoAgent sees an MCP error. The plugin needs no
network, no API key, no data files and no randomness: every answer follows from the pictures alone.

## Develop and run

Prerequisites: Git, Python 3.12 or later, and `uv`.

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

To see an input's view and a caption that works without an agent:

```bash
uv run python -c "
import json
from pathlib import Path
from slimconfig import build_output
from contract import PicturesInput
from plugin.captions import find_caption, view_pictures
given = build_output(json.loads(Path('tests/evals/inputs/01-moved-sideways.json').read_text()), PicturesInput)
print(view_pictures(given, Path('.')))
print(find_caption(given, Path('.')))
"
```

This writes `pictures.json`, the view, to the current folder.

## Evaluating with a model

`tests/evals/` runs the `caption-the-difference` task end to end with the model and limits RUSH Lab
uses (DeepSeek V4 Flash through OpenRouter, `tests/evals/agent.yaml`) on the 15 pairs in
`tests/evals/inputs/`, each named for how the second picture differs from the first: an object moved
sideways or down, recolored, removed or added (which only a `no` fact catches), one pixel changed, a
change in one row or in the middle, a mirror image, the same colors rearranged, two colors swapped, a
busy many-colored pair, a two-color pair, several changes, and a line shifted by one column.
`tests/test_captions.py` checks each one's reference caption. It is its own uv project, which
installs NanoAgent pinned to a commit of github.com/RUSH-LAB/nanoagent, so it needs only Git, `uv`
and an OpenRouter API key:

```bash
export OPENROUTER_API_KEY=...   # your own key; never commit it
uv run --project tests/evals python tests/evals/run.py
```

Each pair gets a folder `tests/evals/runs/<name>/` holding `result.json` (the agent's caption),
`reference.json` (one caption that works), `verdict.json` (the verifier's verdict), `messages.json`
(the conversation) and `run.log`. `tests/evals/runs/summary.md` tabulates them, and
`all_inputs.json`, `all_verdicts.json` and `all_run_logs.log` gather every run's input, verdict and
log. A folder that already exists is not rerun, so delete `tests/evals/runs/` to start over. The
references and verdicts are deterministic, but the model's captions can differ from run to run.

Publishing checks every plugin rule: push the plugin to a public GitHub repository and submit its
URL in the RUSH Lab marketplace. In the plugin's chat, paste two pictures such as the ones above, and
the result card shows the verifier's verdict.
