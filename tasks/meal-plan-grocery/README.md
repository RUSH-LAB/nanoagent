# Grocery Scaler

A `nanoagent.plugin/v0001` plugin. Its task, `shop-week`, has an agent turn a
week's meal plan into one shopping list: given a bundled week (meals with
planned servings, and a pantry), the bundled recipes and the bundled unit
table, it scales every recipe, converts every amount to ml, g or count, sums
each ingredient across the week, subtracts the pantry and rounds up, and flags
the ingredients that cannot be combined. No network. Every number is a
decimal string, and every computation is exact (`Fraction`, never floats).
The verifier recomputes the list in its own code and judges every entry.

## Tools

| Tool | Does | Code |
|---|---|---|
| `load_week` | The answer key: the week, the recipes it plans, the whole unit table, and the shopping list and flags under the rules. The agent never sees it | `src/plugin/grocery.py`, `src/plugin/rules.py` |
| `read_week` | A week's meals (recipe and planned servings) and pantry, exactly as written | `src/plugin/grocery.py` |
| `read_recipes` | Each named recipe's base servings and ingredient lines (name, amount, unit), as written | `src/plugin/grocery.py` |
| `read_units` | Each named unit's family and its exact factor to the family's standard unit | `src/plugin/grocery.py` |
| `convert_any` | A distractor: converts amounts between any two units, rounded to 6 decimals. True about itself, but between volume and weight it assumes water (1 ml = 1 g), which rule 3 forbids | `src/plugin/grocery.py` |

No tool scales, sums, subtracts or rounds: the agent applies the rules itself.
Its plan is `read_week`, `read_recipes` with every planned recipe,
`read_units` with every unit used, then `submit`: four tool calls.

### Tasks

| Task | Does | Runner |
|---|---|---|
| `shop-week` | Builds a bundled week's shopping list in ml, g and count, with the ingredients that cannot be combined flagged | `agent`, with `read_week`, `read_recipes`, `read_units` and `convert_any`; reference `load_week` |

## The rules

1. **Scaling.** Each ingredient amount is multiplied by (planned servings ÷
   the recipe's base servings), exactly.
2. **Units.** Units belong to three families: volume (tsp, tbsp, cup, ml,
   l), weight (g, kg, oz, lb) and count. The conversion table in
   `src/plugin/data/units.json` is authoritative: tsp = 5 ml, tbsp = 15 ml,
   cup = 250 ml (metric), l = 1000 ml; kg = 1000 g, oz = 28.349523125 g,
   lb = 453.59237 g. The standard units are ml, g and count.
3. **No crossing families.** Never convert between families: no volume to
   weight, no densities.
4. **Names.** Ingredients match only by exact name after lowercasing and
   trimming (`" Milk "` is `milk`). Recipes use one canonical singular name
   per ingredient; there is no plural or fuzzy matching (`carrots` is not
   `carrot`).
5. **Mixed families.** An ingredient that appears in more than one family
   across the week (e.g. `2 count egg` and `100 g egg`) is flagged with its
   amounts per family and left off the shopping list.
6. **Pantry.** Pantry amounts, in any unit of the same family, are
   subtracted from the weekly total. If the pantry covers the need fully
   (nothing or less is left), the item is left off the list. A pantry item in
   a different family than the need is flagged the same way as rule 5.
7. **Rounding.** After the pantry subtraction, ml and g round up to the next
   whole number, and count rounds up to the next whole item (1.5 eggs → 2).
   An exact whole number stays as it is.
8. **Order of operations.** Scale each line, convert it to its standard unit,
   sum per ingredient and family, subtract the pantry, then round once.
   Nothing is rounded before that.
9. **A meal for 0 servings** contributes nothing: its ingredients cannot
   cause a flag either.
10. **A pantry item no planned meal needs** is ignored: neither listed nor
    flagged.
11. **A flag** holds `needed`, the week's total in each family it is needed
    in, and `pantry`, the pantry's stock in each family it holds (`[]` when
    none), each in standard units and rounded up as in rule 7, with nothing
    subtracted.
12. **The submission.** Order does not matter anywhere, but each ingredient
    appears once, as an item or a flag. Names are lowercased and trimmed.
    Amounts are canonical whole-number strings, at least 1: `"33"`, not
    `"33.0"`, `"3.3e1"` or `" 33"`.

## Weeks

The bundled weeks, in `src/plugin/data/weeks/`, each built around traps. The
expectations were derived by hand (`tests/expected.py`) and both
implementations are tested against them.

**week-1:** pancakes for 6 (serves 4), omelette for 1, tomato soup for 0;
pantry milk 0.5 l, egg 6 count, oil 1.5 tsp, cheese 20 g, rice 500 g,
tomato 2 count.

| Ingredient | Working | Result |
|---|---|---|
| flour | 1.5 cup × 6/4 = 2.25 cup = 562.5 ml | 563 ml |
| milk | 468.75 ml + 30 ml = 498.75 ml; pantry 500 ml | covered, off the list |
| egg | 3 + 3 = 6 count; pantry 6 count | exactly covered, off the list |
| sugar | 3 tbsp = 45 ml | 45 ml (already whole) |
| oil | 1.5 tbsp + 2 tsp = 32.5 ml; pantry 1.5 tsp = 7.5 ml | 25 ml (rounding before the pantry gives 26) |
| butter | 45 g | 45 g |
| cheese | 1 oz = 28.349523125 g; pantry 20 g | 9 g |
| tomato, onion, stock | tomato soup for 0 | ignored |
| rice | no meal needs it | ignored |

**week-2:** custard for 2, pancakes for 2, lentil stew for 1 (serves 2);
pantry `" Milk "` 1 cup, butter 1 count, lentil 0.25 kg, carrots 5 count.

| Ingredient | Working | Result |
|---|---|---|
| flour | 187.5 ml | 188 ml |
| milk | 250 ml + 156.25 ml = 406.25 ml; pantry 250 ml | 157 ml |
| oil | 7.5 ml | 8 ml |
| stock | 250 ml | 250 ml |
| onion | 1 count | 1 count (already whole) |
| carrot | 1.5 count; `carrots` is not `carrot` | 2 count |
| lentil | 75 g; pantry 250 g | covered, off the list |
| egg | 75 g and 1 count | flagged: needed 75 g, 1 count |
| sugar | 15 ml and 40 g | flagged: needed 15 ml, 40 g |
| butter | 15 g needed; the pantry holds 1 count | flagged: needed 15 g; pantry 1 count |

## Constraints

`verifier/task.py` judges the submission against 8 constraints, in order.
Every entry of the verdict's `details.constraints` has the keys
`{id, constraint, ok, expected, actual, message}`; `ok` is `true`, `false`, or
`null` when a check it needs did not hold.

| # | id | What it checks | Example failure message |
|---|---|---|---|
| 1 | `answer-key` | The answer key is this week's and well formed: canonical numbers, known units, every planned recipe present | the pantry uses the unknown unit 'pint' |
| 2 | `answer-key-rules` | The key's list and flags equal the verifier's own recomputation | the answer key's list or flags differ from the rules' recomputation |
| 3 | `submitted-week` | The submission is for this week | the submission is for 'week-2.json', not 'week-1.json' |
| 4 | `entries-shaped` | Names lowercased and trimmed, each ingredient once, amounts canonical whole numbers of at least 1 | oil has the amount '25.0': a whole number of at least 1, such as '33' |
| 5 | `items-complete` | Every item the rules put on the list is listed | carrot is not listed: the rules give 2 count (1.5 count needed, then rounded up) |
| 6 | `no-extra-items` | Nothing is listed that the rules leave off or flag | milk is listed, but the pantry covers it (498.75 ml needed, 500 ml in the pantry) |
| 7 | `amounts-exact` | Each listed item's amount and unit are right | oil is reported 26 ml, but the rules give 25 ml (32.5 ml needed − 7.5 ml in the pantry) |
| 8 | `flags-exact` | The flagged ingredients and each flag's amounts are right | butter must be flagged (needed 15 g; pantry 1 count) |

How it is scored:

- **Valid** only when all 8 hold; the score is then 1.0.
- **Score 0** when any of 1 to 4 fails: they guard the answer key and the submission's integrity.
- **Otherwise** the score is the share of ingredients (expected or submitted) whose entry is exactly right, at most 0.99.
- **The message** names the first failing constraint, why, and how many more fail.

`verifier/rules.py` is a second implementation of the rules that shares no
code with `src/plugin/rules.py`: it reads numbers through `Decimal`, gathers
every scaled line before summing, and rounds with `math.ceil`, where the
plugin sums as it goes and rounds with integer division. Constraint 2 checks
that the answer key agrees with it, so a wrong rule would have to be written
the same wrong way twice to pass. Every tool call is checked as well:
`verify_input` refuses a malformed week name, an empty or oversized name list
and a non-canonical amount, and `verify_output` holds each tool's output to
what it promises.

## Limitations

- **Only the bundled weeks.** The task input names one of the weeks in
  `src/plugin/data/weeks/`; a person cannot bring a plan of their own.
- **No provenance gate.** The plugin writes no files, so the verifier cannot
  prove the agent called the tools. The answer depends on data only the tools
  give, so a correct answer without them would be a guess.
- **The metric cup.** The table's cup is 250 ml, not the US 236.5882365 ml;
  the table is authoritative, so the rules follow it.
- **Whole-unit shopping.** Rounding up to the next ml, g or item is the rule,
  not how a shop sells things (no packs or package sizes).

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (none), tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable names this plugin needs (none)
├── src/plugin/      # the MCP server (__main__.py), the tools (grocery.py), the rules (rules.py)
│   └── data/        # units.json, recipes.json and weeks/, the bundled data
├── tests/           # hand-derived answers (expected.py), both rule implementations, the tools, the verifier
├── ui/              # how the page draws outputs: drawn from the JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: one module per tool, rules.py, and the task's 8 constraints in task.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
```

With the `nanoagent` CLI installed in a separate environment:

```bash
nanoagent plugin inspect .                        # every plugin rule
nanoagent plugin agent config=run.yaml home=out   # the agent task; needs OPENROUTER_API_KEY
```

A `run.yaml` for one week (`args.json` holds the task input, e.g.
`{"week": "week-1.json"}`; give `plugin` and `arguments` as absolute paths).
The run folder gets `result.json`, `reference.json`, `messages.json` and
`verdict.json`, and the command exits 1 unless the verdict is valid:

```yaml
_ > nanoagent.cli.plugin.PluginOpenRouterAgentConfig:
plugin: /path/to/meal-plan-grocery
task: shop-week
arguments: /path/to/args.json
inputs: []
timeout: 60
llm > nanoagent.llm.openrouter.OpenRouterConfig:
  model: deepseek/deepseek-v4-flash-0731
  max_tokens: null
  temperature: null
  max_attempts: 3
  read_timeout: 180
  input_price: 0.0
  output_price: 0.0
harness > nanoagent.harness.nanoagent.NanoAgentConfig:
  max_steps: 8
  cost_limit: null
  token_limit: null
  context_window: null
  hooks: []
  skills: null
  context_files: []
  events: null
```
