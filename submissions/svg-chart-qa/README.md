# SVG Chart QA

A `nanoagent.plugin/v0001` plugin for chart question answering by a text-only agent. From a seed,
`draw_chart` draws a vertical bar chart as SVG with no value labels and states one question about it.
The agent cannot see images, so it reads the SVG: each bar's value follows only from its geometry
against the y-axis ticks. A reference tool, `answer_key`, computes the answer from the same seed
before the agent starts, out of its sight, and the verifier compares the two with no model.

Question kinds (`question` in the task input):

| Kind | Question | Answer | Accepted |
|---|---|---|---|
| `value_of` | What is the value of "X"? | `number` | within 5% of the true value, and always within 0.5 |
| `largest` | Which category has the largest value? | `category` | the right label, ignoring case and surrounding spaces |
| `smallest` | Which category has the smallest value? | `category` | as for `largest` |
| `difference` | How much larger is the value of "X" than the value of "Y"? | `number` | as for `value_of` |
| `count_above` | How many categories have a value greater than T? | `number` | exactly, a whole number |

Every chart has 4 to 8 bars with whole-number values, a y-axis topped at 50, 80, 100, 200 or 250
with 5 labelled intervals, and a plot height of 240 to 360 pixels, so a unit is rarely a whole
number of pixels. The generator rejects any chart whose answer is close to a rival: the two most
extreme bars, a difference's two bars, and every bar and a threshold are at least 5% of the axis
apart. So reading each bar to within the tolerance always gives the right answer.

## Tools

| Tool | Does | Code |
|---|---|---|
| `draw_chart` | Draws the seeded chart, saves it as `chart.svg` in the workspace, and returns the SVG and its question | `src/plugin/chart.py` |
| `answer_key` | Computes the chart's data and the question's answer; the `answer-chart-question` task's pinned reference | `src/plugin/chart.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `answer-chart-question` | Answers a question about a bar chart by reading its SVG | `agent`, with `draw_chart`; reference `answer_key` |

The task's input is `{"seed": <0 to 999999>, "question": <kind>}`, for example
`{"seed": 42, "question": "largest"}`. Its output is `{"category": ..., "number": ...}`: exactly
one is set, as the table above says.

The verifier (`verifier/`) checks:

- `verify_input`: the seed is from 0 to 999999.
- `verify_output` of `draw_chart`: the returned SVG is the `chart.svg` saved in the workspace, is
  one SVG document, holds no `<title>`, `<desc>`, `<metadata>` or `data-` attribute that could give
  a value away, and its question is a question.
- `verify_output` of `answer_key`: it recomputes the answer from the key's own categories and values,
  and checks the chart's guarantees (4 to 8 unique categories, values in range, the 5% margins).
- `verify_task`: the same checks of the pinned key, then the agent's answer. A missing answer, the
  wrong field for the kind, both fields, a number that is not finite, a count that is not whole, or
  a label not on the chart is refused with its own message; otherwise the answer is scored 1 or 0
  as the table above says, and `details` hold the expected and given answers.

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
├── src/plugin/      # the MCP server (__main__.py) and the chart generator and tools (chart.py)
├── tests/           # test_chart.py (the generator), test_verifier.py (the verifier), evals/ (model runs)
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package: draw.py, key.py and checks.py
```

`contract.py` is the one place a value's shape is declared. Its `Output` classes are the JSON
Schemas the server offers and the agent sees, and every input and output is built into its class
on the way in and out. A tool that fails raises; NanoAgent sees an MCP error. The plugin needs no
network, no API key and no data files: every chart is computed from its seed with Python's
`random.Random`, seeded by the seed and question kind, so the same input draws the same chart on
every machine.

## Develop and run

Prerequisites: Git, Python 3.12 or later, and `uv`.

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

To see a chart and its answer key without an agent:

```bash
uv run python -c "
from pathlib import Path
from contract import ChartInput, QuestionKind
from plugin.chart import answer_key, draw_chart
given = ChartInput(seed=42, question=QuestionKind.LARGEST)
print(draw_chart(given, Path('.')).question)
print(answer_key(given, Path('.')))
"
```

This writes `chart.svg` to the current folder; open it in a browser to see the chart.

## Evaluating with a model

`tests/evals/` runs the `answer-chart-question` task end to end with the model and limits RUSH Lab uses
(DeepSeek V4 Flash through OpenRouter, `tests/evals/agent.yaml`) on the 15 inputs in `tests/evals/inputs/`:
seeds 0, 42 and 999999 with each question kind. It is its own uv project, which installs NanoAgent
pinned to a commit of github.com/RUSH-LAB/nanoagent, so it needs only Git, `uv` and an OpenRouter
API key:

```bash
export OPENROUTER_API_KEY=...   # your own key; never commit it
uv run --project tests/evals python tests/evals/run.py
```

Each input gets a folder `tests/evals/runs/<seed>-<kind>/` holding `result.json` (the agent's answer),
`reference.json` (the answer key), `verdict.json` (the verifier's verdict), `messages.json` (the
conversation) and `run.log`; `tests/evals/runs/summary.md` tabulates them. A folder that already exists is
not rerun, so delete `tests/evals/runs/` to start over. The charts, answer keys and verdicts are
deterministic, but the model's answers can differ from run to run.

Publishing checks every plugin rule: push the plugin to a public GitHub repository and submit its
URL in the RUSH Lab marketplace. In the plugin's chat, ask for example "Answer chart question
seed 42, kind largest", and the result card shows the verifier's verdict.
