# Nutrition Facts Label

A `nanoagent.plugin/v0001` plugin. Its task, `make-nutrition-label`, gives an
agent a recipe (a name, a number of servings and 1 to 10 ingredient lines such
as `1.5 cup all_purpose_flour`) and asks for the per-serving US Nutrition Facts
panel: serving size, calories and ten nutrient rows, each rounded by the FDA
rules of 21 CFR 101.9(c) and given its % Daily Value. All the numbers come
from a bundled table of 42 ingredients, so the task is offline and has exactly
one right answer, which an answer key computes with exact fractions and a
verifier re-derives independently.

## Tools

| Tool | Does | Code |
|---|---|---|
| `list_ingredients` | Lists the bundled table's ingredient ids and names, in its order, with the table's sha256 | `src/plugin/ingredients.py` |
| `get_ingredient` | One ingredient's 11 nutrient values per 100 g, the grams in each household unit it has (cup, tbsp, tsp, piece), what a piece is, and a note on how the portions are measured | `src/plugin/ingredients.py` |
| `measure_recipe` | Weighs 1 to 10 ingredient lines and totals the whole recipe: each line's grams, the total grams and the 11 nutrient totals. Exact arithmetic, each returned number rounded half up to 6 decimals; nothing is divided by servings or rounded by the FDA rules | `src/plugin/measure.py` |
| `save_label` | Checks a label's shape (the 10 rows in order, `less_than` and `dv` only where allowed), writes it to `labels/<slug of the name>.json` in the workspace and returns it with that `path`. It computes nothing | `src/plugin/save.py` |
| `pin_label` | The answer key (reference tool, never given to the agent): the recipe's exact per-serving amounts and the panel the rules declare, with the table's sha256 | `src/plugin/label.py` |

`src/plugin/table.py` reads the table and converts units for all of them.

### Tasks

| Task | Does | Runner |
|---|---|---|
| `make-nutrition-label` | Makes a recipe's per-serving Nutrition Facts panel and saves it | `agent`, with `list_ingredients`, `get_ingredient`, `measure_recipe` and `save_label`; reference `pin_label` |
| `look-up-ingredient` | Looks up an ingredient's nutrients and portion weights | `tool`, with `get_ingredient` |

## The task

**Input** (`RecipeInput`): `name` (not blank, at most 100 characters),
`servings` (1 to 100) and `ingredients`, 1 to 10 lines of `{ingredient,
amount, unit}`. An ingredient may appear on several lines. `amount` is a
number above 0. `unit` is `g`, `kg` (1000 g), `oz` (28.349523125 g exactly),
`lb` (453.59237 g exactly), or `cup`, `tbsp`, `tsp`, `piece`, which take the
ingredient's own portion weight from the table. The recipe may weigh at most
100 kg. Before any agent starts, `pin_label`'s input check refuses an
unknown ingredient id, a unit the ingredient has no portion for (ground beef
in cups), an amount that is 0, negative, NaN, infinite or over the weight
limit, servings out of range, an empty or over-long ingredient list, and a
blank name, each with a message naming the problem.

**Plan** the instructions prescribe. The hosted runner allows 6 model turns of
at most 2,048 tokens each, so the plan is three tool turns:

1. `measure_recipe` once, with all the lines as given.
2. Divide `total_grams` and the 11 totals by `servings` (keeping 8 decimals),
   declare each value by the rules below, and call `save_label`.
3. `submit` exactly what `save_label` returned.

**Output** (`LabelOutput`, what `save_label` returns): `name` and `servings`
as given, `serving_size_g`, `calories`, `rows` and `path`. Each row is
`{nutrient, amount, less_than, dv}`; the nutrient's name ends in its unit
(`_g` or `_mg`), and the rows come in this order: `total_fat_g`,
`saturated_fat_g`, `trans_fat_g`, `cholesterol_mg`, `sodium_mg`,
`total_carbohydrate_g`, `dietary_fiber_g`, `total_sugars_g`, `added_sugars_g`,
`protein_g`.

**Success**: the verdict is valid only when all 20 checks below hold.

### The rules

All arithmetic is exact. A table value or an amount is read as the decimal it
is written as (an amount of `0.1` is 1/10, never the binary float), and each
quantity per serving is

    sum over the lines of (line grams x amount per 100 g / 100) / servings

with line grams = amount x grams per unit. "Nearest N" rounds this unrounded
per-serving amount to a multiple of N, a tie going up (half up), and each
bound below is compared with the unrounded amount.

| Value | Declared |
|---|---|
| `serving_size_g` | grams per serving, nearest 1 g |
| `calories` | under 5: 0; 5 to 50: nearest 5; above 50: nearest 10 |
| `total_fat_g`, `saturated_fat_g`, `trans_fat_g` | under 0.5 g: 0; 0.5 g to under 5 g: nearest 0.5 g; 5 g or more: nearest 1 g |
| `cholesterol_mg` | under 2 mg: 0; 2 mg to 5 mg: "less than 5 mg" (`amount` 5, `less_than` true); above 5 mg: nearest 5 mg |
| `sodium_mg` | under 5 mg: 0; 5 mg to 140 mg: nearest 5 mg; above 140 mg: nearest 10 mg |
| `total_carbohydrate_g`, `dietary_fiber_g`, `total_sugars_g`, `added_sugars_g`, `protein_g` | under 0.5 g: 0; 0.5 g to under 1 g: "less than 1 g" (`amount` 1, `less_than` true); 1 g or more: nearest 1 g |

`less_than` is false in every other case. `dv` is the declared amount over
the Daily Value, times 100, to the nearest whole percent (half up), a "less
than" declaration counting as 0. The Daily Values are total fat 78 g,
saturated fat 20 g, cholesterol 300 mg, sodium 2,300 mg, total carbohydrate
275 g, dietary fiber 28 g and added sugars 50 g; `dv` is `null` for trans fat,
total sugars and protein. Examples: fat 2.25 g → 2.5 g; 4.75 g → 5 g;
carbohydrate 12.5 g → 13 g; 0.5 g → less than 1 g; sodium 137.5 mg → 140 mg;
142.5 mg → 140 mg; calories 47.5 → 50, 52.5 → 50, 55 → 60; saturated fat
0.7 g → 0.5 g with `dv` 3 (2.5 %; from the unrounded 0.7 g it would wrongly be
4).

The agent sees `measure_recipe`'s totals rounded to 6 decimals. `pin_label`
therefore also declares the panel from those rounded totals divided by
`servings`, and refuses the recipe if any value differs from the exact panel
(an amount within a millionth of a boundary, such as 0.4999999 g of oil): every
task it accepts can be answered exactly from what the agent is shown.
Rounding the quotient to 8 decimals never crosses a boundary either: a total
with 6 decimals divided by at most 100 servings is either on a boundary or at
least 10⁻⁸ from it.

## Data

`src/plugin/data/ingredients.json` holds 42 common ingredients (flours,
sugars, honey, butter, oils, egg, dairy, cheeses, salt, leaveners, yeast,
vanilla, cocoa, chocolate chips, peanut butter, almonds, oats, rice, pasta,
bread, chicken, beef, salmon, fruit, vegetables, lemon juice, water). Each has
a snake_case `id`, a `name`, 11 values `per_100g` (`calories_kcal`,
`total_fat_g`, `saturated_fat_g`, `trans_fat_g`, `cholesterol_mg`,
`sodium_mg`, `total_carbohydrate_g`, `dietary_fiber_g`, `total_sugars_g`,
`added_sugars_g`, `protein_g`), `portions` in grams for whichever of cup,
tbsp, tsp and piece make sense (ground beef and salmon have none), `piece`
(what a piece is, e.g. `1 large egg`) and `note` (e.g. `cup, tbsp and tsp
packed`). Every number has at most 2 decimals.

The values are adapted from USDA FoodData Central's SR Legacy foods (public
domain), rounded to at most 2 decimals and simplified: trans fat is 0 where SR
Legacy reports none; total sugars are capped at total carbohydrate where SR
Legacy lists more (whole milk, heavy cream); added sugars, which SR Legacy does
not report, are set to the total sugars for the sweeteners and the products
made of them (sugars, honey, vanilla extract, chocolate chips), to 5 g for
peanut butter and 4 g for bread, and to 0 elsewhere; portion weights are
typical household measures, rounded. **The bundled table, not USDA, is the
task's authority**: a value that differs from today's FoodData Central is not
an error of the task. The file was written by hand (there is no generator);
any edit changes its sha256, which every `list_ingredients` and `pin_label`
output carries and `tests/test_tools.py` checks against this README.

    sha256  0d61178e74311479c8db5a460652ff8265511bb46e68ed3d9804eb24a63a747a  src/plugin/data/ingredients.json

## Verifier

`verifier/` imports none of the plugin's code. It reads the bundled table
itself (`verifier/data.py`, the same file through `Path(__file__)`), sums
recipes with its own code, and applies its own implementation of the rules
(`verifier/fda.py`, a table of bands rather than the reference's if-chains),
so a slip in either the reference or the verifier shows as a disagreement.

**Each tool call.** `verify_input` refuses what the types cannot: an unknown
ingredient id (`get_ingredient`, `measure_recipe`), a recipe that breaks the
input rules above (`measure_recipe`, `pin_label`, which also refuses the
6-decimal ambiguity), and a label of the wrong shape (`save_label`: rows not
the 10 nutrients in order, `less_than` on a fat or sodium row or with an
amount other than 5 mg or 1 g, a missing `dv` where there is a Daily Value or
a `dv` where there is none, a negative or non-finite amount). `verify_output`
holds `list_ingredients` and `get_ingredient` to the table, `measure_recipe`
to the verifier's exact sums rounded half up to 6 decimals, `save_label`'s
file to the label it was given, and `pin_label` to the same four reference
checks the task verdict opens with. The `look-up-ingredient` task is judged as
`get_ingredient`'s output is.

**The task verdict** (`verifier/label.py`) is a list of 20 named checks in
`details.checks`, each `{id, ok, expected, actual, message}`. `ok` is true,
false, or null when a check it depends on failed (for example every value
check when there is no reference). The verdict's `message` is the first
failing check's id and message, then `(+N more)`; a valid verdict reads
`All 20 checks hold: Honey milk, 2 servings of 238 g, 240 calories, every row
as the FDA rules declare it`. `details.expected` is the panel the verifier's
rules declare.

| # | id | Holds when | Example failure message |
|---|---|---|---|
| 1 | `reference` | `pin_label`'s answer key is present, pinned for this name, servings and lines, and its per-serving amounts are exact numbers | `No reference: pin_label's answer key is missing, so the label cannot be checked` |
| 2 | `reference-data` | the answer key's `data_sha256` is the bundled table's | `Reference error: the reference was computed from another ingredient table (sha256 ffffffffffff...)` |
| 3 | `reference-amounts` | the answer key's line grams and 12 per-serving amounts equal the verifier's own exact sums | `Reference error: its per-serving sodium_mg is 600, the verifier's own sum over the bundled table gives 686.90175` |
| 4 | `reference-rounding` | the answer key's declared panel equals `verifier/fda.py`'s rounding of its amounts | `Reference error: it declares total_fat_g 11.5 g (dv 14), the rules give 11 g (dv 14): the verifier's rules (verifier/fda.py) disagree with the reference's` |
| 5 | `echo` | `name` and `servings` are the task's, exactly | `servings is 8, the task's is 4: name and servings must be the task's, exactly as given` |
| 6 | `saved-file` | `path` is `labels/<slug of the task's name>.json`, the file is inside the workspace (no link out), at most 64 KB, JSON, and shaped as `save_label` writes it | `no file at labels/buttermilk-free-pancakes.json: call save_label before submitting` |
| 7 | `file-matches` | the file holds exactly the submitted label | `the submission differs from labels/buttermilk-free-pancakes.json in calories: submit exactly what save_label returned` |
| 8 | `rows-shape` | the rows are the 10 nutrients, once each, in order | `rows must be the 10 nutrients once each, in order: total_fat_g, saturated_fat_g, ...` |
| 9 | `serving-size` | `serving_size_g` is as declared by the rules | `serving_size_g is 162, expected 163: 162.75 g per serving, nearest 1 g` |
| 10 | `calories` | `calories` is as declared | `calories is 310, expected 320: 318.0215 kcal per serving is above 50: nearest 10` |
| 11-20 | `row:<nutrient>` | that row's `amount`, `less_than` and `dv` are as declared (one check per nutrient) | `total_carbohydrate_g is declared 0 g, expected less than 1 g: 0.5 g per serving is 0.5 g to under 1 g: less than 1 g`; `saturated_fat_g dv is 4, expected 3: dv = 0.5 / 20 x 100 = 2.5, nearest 1` |

Checks 1 to 8 are gates: if any of them does not hold the score is 0. With all
eight holding, the score is the share of checks 9 to 20 that hold (one wrong
row scores 11/12 ≈ 0.917). Expected values are exact: the declared amounts
are multiples of 0.5, so a submitted float compares exactly, with no
tolerance. The verifier never raises on a value that fits the contract: a
missing reference, a missing, garbled, oversized or linked-out file, a path
with `..` or an absolute path, NaN or infinite amounts, missing, extra or
reordered rows each give an invalid verdict with a message.

## Limitations

- **Not real labeling.** The table is adapted and simplified (see Data), and
  the panel leaves out what a real label needs: vitamin D, calcium, iron and
  potassium, the "insignificant amount" footnote, serving sizes from the
  FDA's reference amounts (RACC) and household measures, and calorie rounding
  from Atwater factors. Calories here are the table's.
- **Typical portions.** A cup of flour or a medium banana weighs what the table
  says; real ones vary.
- **The agent's arithmetic.** `measure_recipe` spares unit conversion and
  summing, not the division by servings and the rounding: a model that
  divides inexactly near a boundary declares the wrong value, which is the
  skill the task measures. Servings such as 12 give no finite decimals.
- **6-decimal guard.** A recipe whose exact panel differs from the panel of the
  6-decimal totals is refused rather than judged (it needs an amount within a
  millionth of a boundary, which natural recipes almost never hit).
- **One label per name.** Two task calls in one workspace whose names give the
  same slug write the same file; the later one wins.
- **The verifier reads the plugin's data file** at verify time. If the file
  changed after the answer key was pinned, `reference-data` fails rather
  than judging against the new data.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no network), tools, tasks and the task's instructions
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # needed environment variable names (none)
├── src/plugin/      # the MCP server (__main__.py) and the tools: table.py (the table, units), ingredients.py,
│                    #   measure.py, save.py, label.py (pin_label and the FDA rules); data/ingredients.json
├── tests/           # test_label.py (rules and answer key against hand-worked values), test_tools.py (tools,
│                    #   their checks, the table), test_verifier.py (the task verdict); recipes.py (shared recipes)
├── ui/              # renderers.js draws a saved label as a Nutrition Facts panel; renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: data.py (own table reading and sums), fda.py (own rules),
                     #   files.py (saved labels), one module per tool (catalog, lookup, measure, save, pin)
                     #   and label.py (the task's 20 checks)
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest            # tests named test_correct_*, test_incorrect_*, test_missing_*, test_malformed_*, test_boundary_*
uv run ruff check .
```

With a NanoAgent checkout (`$NA`), check the plugin against every rule and
run the tool task:

```bash
cd $NA && uv run nanoagent plugin inspect <this folder>
# run.yaml:
#   _ > nanoagent.cli.plugin.PluginRunConfig:
#   plugin: <this folder>
#   task: look-up-ingredient
#   arguments: <args.json, e.g. {"id": "egg"}>
#   inputs: []
#   timeout: 120.0
cd $NA && uv run nanoagent plugin run config=run.yaml home=<run folder>
```

`nanoagent plugin agent` runs `make-nutrition-label` with a model
(`PluginOpenRouterAgentConfig`, the same keys plus `llm` and `harness`); its
`arguments` file is a `RecipeInput`, e.g.
`{"name": "Honey milk", "servings": 2, "ingredients": [{"ingredient": "whole_milk", "amount": 400, "unit": "g"}, {"ingredient": "honey", "amount": 75, "unit": "g"}]}`.

Scripted runs without a model replay a case's tool calls through the real MCP
server, the answer key and the sandboxed verifier. The course harness's
`replay.py` takes a folder of cases (16 for this plugin: correct, incorrect,
missing, malformed and boundary):

```bash
$NA/.venv/bin/python evidence/replay.py plugins/nutrition-facts-label evidence/cases/nutrition-facts-label
```
