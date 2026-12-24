# Argument Validity

**Does the conclusion follow from the premises?** Describe an argument in ordinary
language, including long chains and nested conditions. The plugin checks its
classical propositional formalization, returns a concrete counterexample when
invalid, and flags contradictory premises separately.

A valid argument can have false premises. An invalid argument can have a true
conclusion. This plugin checks logical consequence, not factual truth, persuasive
writing, causal explanation, or the reliability of a source.

## Tools

| Tool | Input → output | Purpose |
|---|---|---|
| `evaluate_argument` | `ArgumentInput` → `ArgumentOutput` | Check entailment and consistency, producing checked assignments or refutations. |

| Task | Runner | Purpose |
|---|---|---|
| `argument-validity` | `tool`, calling `evaluate_argument` | Evaluate the user's formalized argument deterministically. |

The host chat interprets ordinary language and builds the tool input. You do not
have to write JSON. The Python task and verifier use no API key, LLM, network,
randomness, clock, or workspace files. RUSH chat uses its configured model/key.

### Try it in chat

```text
Does this argument logically follow?

If I studied, I passed the exam.
I passed the exam.
Therefore, I studied.

Check the inference, not whether those statements are factually true.
```

This is **invalid** (affirming the consequent). A counterexample has "I studied"
false and "I passed" true. Every premise is then true but the conclusion is false.

For a more complex argument:

```text
Check whether this conclusion follows. Treat these as assumptions:

If I am approved and trained, and I have either a badge or an escort, I can enter.
Entering implies that the visit is logged and lockdown is not in effect.
If there is an emergency and I am on duty, I have an escort and either a badge or an override.
I am approved. I am trained. There is an emergency and I am on duty.

Conclusion: my visit is logged and lockdown is not in effect.
```

The conclusion follows under that formalization. The card shows the atom meanings,
original statements, and formulas so you can check the chat's interpretation.

Try a contradictory case too: "Assume P and assume not P. Does Q follow?"
Classical logic entails any conclusion from inconsistent premises. The result is
valid **with a prominent inconsistency warning**, not a claim that Q is factual
or that the argument is sound. This is an intentional mathematical distinction.

### What “complex” means here

The engine supports:

- Up to **256 atomic propositions** and **512 premises**.
- Arbitrarily combined negations, conjunctions, disjunctions, exclusive OR,
  material implications, and biconditionals, within **64 logical nesting levels**.
- Up to 4,096 tokens and 8,192 characters per formula, and 32,768 formula tokens
  across the whole argument. Parentheses can nest 64 levels.
- Long deduction chains and branching reasoning, without constructing a complete
  truth table. The fixtures include a 128-proposition chain; tests cover 256.

It uses a linear-size Tseitin circuit encoding and DPLL SAT search. Entailment
holds exactly when the premises together with the negated conclusion are
unsatisfiable. Premise consistency is a separate SAT query. These are standard
[propositional decision methods](https://avigad.github.io/lamr/decision_procedures_for_propositional_logic.html).

SAT search can be exponentially hard. Each query is capped at **2,047 search
nodes**. If the search exceeds that bound, the task raises a clear resource-limit
error and makes **no validity judgement**. Input-size support is not a promise
that every difficult argument near the size limit will be solved. No timeout or
search failure is relabeled "invalid."

### Input and formula language

`ArgumentInput` contains `propositions` (identifier and meaning), `premises`
(original text and formula), and `conclusion` (original text and formula).
Identifiers are case-sensitive ASCII letters followed by letters, digits or
underscores, at most 32 characters. Logical keywords are reserved. All formula
identifiers must be declared; unused declarations are allowed.

| Connective | Accepted spellings | Meaning |
|---|---|---|
| Negation | `not`, `!`, `~`, `¬` | Not P |
| Conjunction | `and`, `&`, `∧` | Both P and Q |
| Exclusive disjunction | `xor`, `^`, `⊕` | Exactly one of P and Q |
| Inclusive disjunction | `or`, `\|`, `∨` | At least one of P and Q |
| Implication | `->`, `=>`, `→`, `implies`, `imp` | If P then Q |
| Biconditional | `<->`, `<=>`, `↔`, `iff` | P if and only if Q |
| Constants | `TRUE`, `FALSE` | Logical truth and falsehood |

Precedence is `not > and > xor > or > implication > biconditional`.
Implication associates right: `P -> Q -> R` means `P -> (Q -> R)`.
Other binary operators associate left. Parenthesize complex formulas to make
scope explicit. Keywords are case-insensitive; identifier names are not.

For English, "P only if Q" means `P -> Q`, while "P if Q" means `Q -> P`.
A necessary condition for Q gives `Q -> condition`; a sufficient condition gives
`condition -> Q`. "P unless Q" is interpreted inclusively as `not Q -> P`
unless the user explicitly states an exclusive reading. Ambiguities should be
clarified. The task instructions prohibit silently adding missing premises.

### Output and verification

`ArgumentOutput` echoes `argument`, reports `validity` and
`premises_consistent`, and supplies `counterexample`, `consistency_witness`,
`validity_certificate`, and `inconsistency_certificate`.

For an invalid argument, the verifier directly evaluates a complete assignment
against every premise and checks that the conclusion is false. For consistent
premises, it separately checks a complete satisfying assignment. Any correct
assignment is accepted; list order and the solver's preferred assignment do not
matter.

For a valid argument, the verifier checks a complete refutation tree for
premises AND NOT conclusion. For inconsistent premises, it checks another
refutation for the premises alone. It reads the formula syntax independently,
rebuilds the circuit constraints, and replays both branches of every split using
its own unit propagation. It never imports or invokes the runtime SAT solver.

Certificate nodes are a prefix list of integers: `0` marks an actual propagated
contradiction; positive `i` splits original proposition `i` (one-based legend
position), followed by the false and true subtrees. This numeric encoding is a
machine certificate, not a priority or evaluation order. Missing, invented,
truncated, or trailing branches are rejected. Different correct certificates
are accepted. Scores are 1 for correct evidence and 0 for incorrect evidence.
The host validates schema types before semantic checking.

### Limitations

The mathematical verdict is conditional on the **displayed formalization**.
The chat model can mistranslate English, choose the wrong scope, conflate two
claims, or miss a premise. The independent verifier cannot prove that arbitrary
English was faithfully interpreted. Review the echoed statements and proposition
legend; ask for clarification when needed. Logical validity does not establish
that the premises are true or that the conclusion describes the real world.

This version handles **classical propositional logic**. General quantifiers
("all people", "some person"), predicate logic, arithmetic inference, modal or
temporal logics, probabilities, and causal truth are outside scope. Treating such
claims as indivisible atoms does not establish inferences that depend on their
internal structure. The chat should explain this limitation, not silently issue
a misleading propositional judgement for an essentially quantified argument.

Resource caps are explicit. A hard SAT instance can fail to finish even with few
propositions. Original statement text is limited to 4,000 characters each;
proposition meanings must be nonblank printable text up to 1,000 characters.
Neither local Python tests nor packaging establishes that a live hosted model
will always interpret and route arguments correctly.

## Layout

```text
argument-validity/
├── nanoagent.yaml
├── contract.py
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env                  # comments only; no credentials
├── src/plugin/           # MCP server, parser, SAT solver and certificate producer
├── verifier/             # independent parser, model evaluator and proof checker
├── tests/
│   ├── cases/            # hand-classified arguments
│   └── test_verifier.py
├── ui/                   # result, counterexample and formalization cards
└── product/              # marketplace description and original logic icon
```

This folder is its own Git repository and uv project. It imports nothing from
Survivor or the milestone parent. Evidence and build archives belong outside it.

## Develop and run

```bash
uv sync --frozen --extra dev
uv run --frozen --extra dev pytest
uv run --frozen --extra dev ruff check .
uv run --frozen --extra dev ruff format --check .
```

Install the separately pinned NanoAgent CLI if needed:

```bash
uv tool install 'nanoagent @ git+https://github.com/RUSH-LAB/nanoagent.git@57714f62880eee11319765854e398af61e67b7b7#subdirectory=nanoagent'
nanoagent plugin inspect .
```

Save a YAML config **outside the repository**, replacing these absolute paths:

```yaml
_ > nanoagent.cli.plugin.PluginRunConfig:
plugin: /absolute/path/to/argument-validity
task: argument-validity
arguments: /absolute/path/to/argument-validity/tests/cases/affirming-consequent.input.json
inputs: []
timeout: 60.0
```

Run the task and package the complete plugin:

```bash
nanoagent plugin run config=/absolute/path/to/run.yaml home=/absolute/path/to/evidence/run
nanoagent plugin pack . /absolute/path/to/evidence/argument-validity.tar.gz
```

These local commands do not call a model and need no OpenRouter key. A Python
wheel from `uv build` is not the complete marketplace plugin archive.

The independent repository is initialized on `main`. After creating its own
GitHub repository, commit and push this folder and publish it through RUSH's
marketplace. Keep its report logs outside the repository. No GitHub remote,
push, marketplace publication, or paid chat test is performed by local building.
