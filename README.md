# The rule for a task

Every task is self-contained, in `tasks/<plugin>/`, and `tasks/` holds nothing else:

```
tasks/<plugin>/
  skill/<name>/SKILL.md      how to do the task
  skill/<name>/<file>        a resource: the task's data too big for a prompt (optional)
  use-cases/NNN.json         one case each
  use-cases/files/NNN/...    the files case NNN's workspace starts with (optional)
  verifiers/verifier_NNN.py  one per case
```

A task is made from two things outside it, used only at make time:

```
submissions/<plugin>/        the student's original code, byte for byte
submissions/sources.json     where each submission came from
submissions/invalid.json     the submissions that are not valid tasks, and why
cases/<plugin>.json          our working data for the plugin: its case inputs and context
```

**submissions/<plugin>/** is the student's code, unchanged. It is used only to make a task: to compute EXPECTED and to learn the rules. It is never used at run or judge time. The skill, use cases and verifiers assume nothing inside it exists.

**cases/<plugin>.json** is the input for making the task. It is removed once the task is made. An invalid submission has no cases file and no `tasks/<plugin>/`: it is recorded only in submissions/invalid.json.

**SKILL.md** has frontmatter with `name` and `description`, valid YAML (written with `yaml.safe_dump`, checked by `plugins.skill_frontmatter`): one line of what the skill does and when to use it, at most 200 characters, with no repetition. The body gives the general rules in plain English, then the shape of `answer.json`, with placeholders such as `<dollars with two decimals>` (a number's, a boolean's or a nullable value's written without quotes, its type first: `<a whole number: usable addresses>`), the canonical form of the answer wherever the task allows several (such as "List `shares` sorted by `person`, A to Z"), and, only for a task with a case to decline, when and how to decline. It holds no case data, no answer values, and no plugin file, tool or path names.

**Skill resources.** When the task's data is too big for a prompt or a SKILL.md (over 20 KB, such as a whole flight network), it is a file in the skill's folder, exported verbatim from the student's data by code (a Python data module as its constants in JSON); SKILL.md names it and says how to read it, the prompt gives only the question, and a run installs the whole skill folder. A verifier may read it, only as `Path(__file__).parents[1] / "skill" / ...`.

**use-cases/NNN.json** is exactly `{"prompt": ..., "verifier": ...}`, with `"files"` too when the case has workspace files. The prompt is what a real user would type: plain English with all the case's data, no JSON. It names the skill and `answer.json`. The verifier is the path of its verifier file, relative to the task's folder (`verifiers/verifier_NNN.py`).

**Workspace files.** When the task works on files already in the workspace (a log a seeded generator writes, a fixture its input names by path), the use case has a third key, `"files": {<workspace path>: "use-cases/files/NNN/<path>"}`. Code makes the files at make time, by the plugin's own tools with the case's seed or by copying the submission's files verbatim, the same way every time; a run copies them into the agent's workspace before it starts, with their modification times from `use-cases/files/NNN.mtimes.json` (a task whose rules read a file's mtime), and `plugins.use_cases` keeps both paths inside the workspace and the task. When the files hold a uv project (`pyproject.toml` and `uv.lock`), it is the case's prepared environment: `use-cases/files/NNN.env.json` is `{"project": <its folder in the workspace>}`, install.sh fetches its packages into `.cache/uv-env`, and a run builds `<project>/.venv` with `uv sync --offline --frozen` before the agent starts, off the clock and the same for every harness; a check of code may run the tests with that environment's Python.

**Network.** A run reaches no network but its model, the same for every harness, unless its use case lists the hosts it genuinely needs to fetch live data, `"hosts": [<hostname>, ...]` (names, no wildcards or IP addresses, checked by `plugins.use_cases`): the sandbox allows only localhost, and `plugins.egress` lets the agent reach exactly those hosts, over HTTPS, and refuses any other with a 403.

**verifiers/verifier_NNN.py** is standard-library Python that defines only `EXPECTED` and `def check(workspace):`. At module level it holds nothing but a docstring, standard-library imports, the one `EXPECTED` assignment, the one `def check(workspace):` and `if __name__ == "__main__":`, which prints the verdict and exits 0 or 1: no other constants and no helper functions. `check` returns `{"correct": bool, "reason": str}`.

By default `check` is exact equality: `answer == EXPECTED`, where EXPECTED is the answer's fields only and true or false is never taken for a number. When the agent also writes files beside `answer.json` (such as a `result.json` the answer names), EXPECTED maps each file's path, `answer.json` among them, to its content (a `.json` file's parsed JSON, a `.jsonl` file's lines each parsed, a binary file's `{"sha256": <hex>}`, any other file's exact text, and `None` for an input file the agent must remove), and every file must equal it. On failure the reason names the first differing field or path, worked out inside `check`. To make exact equality fair, the skill fixes a canonical form wherever the task allows several, and EXPECTED is stored in that form: where the student's verifier accepts a list in another order, the skill gets the sort rule and EXPECTED is sorted by it. Only when a task truly has several correct answers (such as several equally short sets of coins) may `check` hold task logic, written inside `check`; EXPECTED is then one correct answer. A check of SQL the agent writes may run it with the standard library's `sqlite3` on the case's database (its workspace files). A check of code is proven on at least one other implementation the student's verifier accepts, so it accepts correct code other than EXPECTED's. The one place a check may launch a process is a check of code the agent writes: it runs the task's tests on that code with `subprocess` (`python3 -I`, a timeout, a temporary working folder, an empty environment), and is proven to pass EXPECTED's code and to fail its mutations, the function's body replaced by `pass` among them. `python3 tasks/<plugin>/verifiers/verifier_NNN.py <workspace>` prints the verdict and exits 0 or 1.

**A case is proven when it is made.** The student's verifier accepts the expected answer (and its files), the verifier file passes ruff, and `check` accepts `EXPECTED` and rejects every copy of it with one value changed (a number both plus one and doubled plus one, beyond any tolerance). A `check` with task logic must also agree with the student's verifier on every other answer tried, and may accept a copy with one value changed only when the student's verifier accepts it too.

**A single agent loop.** Every harness runs as one agent: its tools that start, message or orchestrate other agents are off, each through its own setting (claude's `--disallowedTools`, codex's `--disable multi_agent`, dsh's disabled plugins, hermes's `agent.disabled_toolsets`; pi has none), and a run whose harness starts a subagent anyway fails.

**A run** gives the harness the system prompt `You are a helpful assistant.`, the use case's prompt as the user prompt, and the skill installed where the harness reads skills. It judges the workspace with the verifier's `check`. Each run has its own folder, named by its attributes, each written as `<attribute name>-<value>` and separated by `--`, in this order: `outputs/task-<plugin>--task-code-hash-<8 hex>--benchmark-code-hash-<8 hex>--case-<NNN>--harness-<harness>--harness-version-<its release>--model-<model, / as _>--started-at-<YYYYMMDDTHHMMSSffffff>/` (its start, to the microsecond). No value holds `--`, so the name always splits back into its attributes. The task_code_hash is the first 8 hex digits of a SHA-256 over the git-tracked files of `tasks/<plugin>/`, each as its relative path and its bytes, sorted; the benchmark_code_hash is the same over the git-tracked files a run executes (`plugins.RUN_CODE`: `run.py` and what it imports, `config.yaml`, `pi-runner/`, `pyproject.toml` and `uv.lock`, which pin hermes); the dashboard, the sweep and the task generator are not among them, so changing them retires no run. The harness version is the release a run uses, known before it starts (config.yaml's npm pins, pyproject.toml's hermes-agent, the PI release pi-runner bundles); a run whose harness reports another release fails. A case's finished runs are those of both current hashes, and the dashboard shows only those. A run whose setup fails (the plugin, the reference, launching the harness) has no result: its folder holds `setup_error.txt`, the error. `outputs/` holds only run folders; what install.sh fetches and runs share (the npm packages, the cases' Python packages, the upload slots) is in `.cache/`.

A run's folder holds exactly what `run.RunFolder` declares:

```
result.json       every value stated once, in five groups (run.Result): run (task, case, task_code_hash,
                  benchmark_code_hash, harness, its version, model, start), given (user prompt, skill),
                  result (check's return, error, EXPECTED, answer.json, final message),
                  workspace (given, judged and other files) and efficiency (seconds, tokens, cost, calls;
                  model time, first token and generation on the proxy's clock, the same for every harness)
transcript.json   the trace: one list of entries in time order, each one thing that happened, holding one
                  content, each with its time and its model call (run.Transcript), in one of the types of
                  run.ENTRY_TYPES, by group:
                    setup (first, at t 0): system_prompt and user_prompt (as the benchmark gives them),
                      system_prompt_modified_by_harness and user_prompt_modified_by_harness (only when the
                      harness sent something different), tool_definitions;
                    model: assistant_reasoning, assistant_message, assistant_tool_call;
                    tool: tool_result;
                    injected: injected_system_message_by_harness, injected_user_message_by_harness,
                      injected_developer_message_by_harness (whole turns), injected_text_in_user_message_by_harness
                      and injected_text_in_tool_result_by_harness (text inside a user message or a tool result);
                    event: harness_error, harness_retry, context_compaction;
                  every version of the system prompt, tools or user prompt and every injection is recorded
                  once, when first sent
workspace/        what the harness wrote, its working directory
raw/              the ground truth, byte for byte, in exactly two folders:
  model/            what the proxy saw, the same for every harness:
    calls.jsonl       each model request as sent (without the conversation, tools and instructions), its status
    NNN.request.json  each request's whole body, and NNN.response, its response as it arrived
  <harness>/        what the harness itself produced, untouched and under its own names: its stdout and
                    stderr, and its session files (claude's projects/, codex's rollouts, hermes's messages and
                    state.db, dsh's sessions/, pi's pi-session/, pi.events.jsonl and pi.model.json); runner.stderr is the
                    Python runner's own stderr for the harnesses it drives
```

`transcript.json` is built from `raw/`.

**No absolute paths** appear anywhere: not in a task's files, not in what the benchmark gives a harness, and not in anything committed. A harness's own prompt names its working directory and its skill's location, as every harness does natively (pi's runner adds them just as pi does).

## What code enforces

- `plugins.load_verifier`, run by `make_cases.py` and by every run, checks each verifier file by its syntax tree. It imports only the standard library, with no relative import and no `sys.path`. At module level it holds only a docstring, imports, one `EXPECTED` assignment, one `def check(workspace):` and the `__main__` guard. It names `__file__` only as `Path(__file__).parents[1] / "skill"` (its task's skill resources), and holds no machine path (/Users, /var, /private, /tmp, /home, /Volumes, /etc) and no `..`; a URL path such as `/v1/observations` is data. `plugins.run_check` requires check to return exactly `{"correct": bool, "reason": str}`.
- A submission's uv.lock must match its pyproject.toml; one stale only in the plugin's own version entry is relocked in the copy readied for making, never in the submission, and that is printed.
- The host's older plugin formats are read by name and nothing else: its older manifest (`plugins.OLDER_TAG`), and its older `verify_task(task, arguments, reference, workspace)` and `verify_task(task, arguments, reference, workspace, action_trace)` (`plugins.OLDER_TASK`, `plugins.TRACED_TASK`), which judge the agent's workspace files and may return a verdict string, PASS or FAIL. Its older contract may map a task to its input class alone: such a task's answer is `plugins.NoAnswer`, an empty `answer.json`, and EXPECTED is the agent's files. Its older `verify_input(tool, inputs)` takes the input as plain JSON. Its older value checks (`verify_input`, `verify_output`) return None when the value is valid, else the problem as text.
- `make_cases.py reshape=true` re-renders every made task's answer shape from its contract's types, and its working-directory wording, touching nothing else of a skill.
- `plugins.use_cases` requires each use case to be exactly `{"prompt", "verifier"}`, maybe with `"files"`, whose workspace paths are relative and whose stored files are under the task's `use-cases/files/`.
- `make_cases.py 'move=[<plugin>,...]' workers=N` makes each plugin's `tasks/<plugin>/` from `submissions/<plugin>/` and `cases/<plugin>.json`, N at once. Nothing is written for a plugin unless every file is made and proven; then its cases file is removed. A plugin that fails is reported with its reason, and the others are still made.
  - A case's data calls run in order in one session of the plugin's server (a connection a call opens is there for the next).
  - A data call may name any tool of the plugin but the task's reference, when it is a pure read: it leaves no file in its workspace (its own log under a hidden folder, or its byproducts under a run-id folder such as reports/<16 hex>/, aside) (a log under a hidden folder, such as .ledger/calls.jsonl, ships as the case's input file, since a student's verifier may read it) and gives the same output when made again. Calls, and runs, may chain: an argument `{"$from": [i, "field"]}` is earlier call (or run) i's output field.
  - When a prompt keeps leaving out only a few short values, code adds one plain sentence for each ("The planning unit is INF.") and checks it again.
  - A live use case, whose agent must fetch what the case does not give (no data calls, no input files, a plugin that declares network hosts), lists those hosts (`"hosts"`), the only network its agent may reach; a case whose data is in its prompt gets none. In a task that reaches the network, a data call whose output already holds an answer text of four words or more is refused: the agent fetches it.
  - It keeps the model's prompt only if it gives every value of the case's data (numbers matched numerically, text over several lines line by line, a code's underscore also as a space or hyphen, a date and time also said apart), and it or the skill gives every value-like word of the case's rules (a word with a digit or an @, such as a coordinate, a record's id or an address, and a capitalized word that does not start a sentence, such as a name or a title; not a formula fragment such as rsi_period+1, and not an answer's value), no computed answer value (a value the case's input, data or rules or the task's instructions hold, whatever its case, is no leak), no plugin file, path or tool name, no code block, no braces (allowed too when the task's input holds free-form JSON) and no word saying whether the case can be done, such as "invalid" or "cannot" (each unless the case's data holds it), and no machine path, and names the skill and `answer.json`.
  - The expected answer is the reference tool's output when the task's reference gives the task's output. Otherwise the model proposes the answer and the files beside it, kept only when the student's verifier accepts them in a fresh workspace and rejects a copy with one value changed.
  - The model also names other answers it thinks are as correct. When the student's verifier accepts one that is not EXPECTED in canonical form, the case has several correct answers: the model writes `check` with the task's logic, kept only when it agrees with the student's verifier on EXPECTED, those answers and every copy of EXPECTED with one value changed. With files beside `answer.json`, each other answer may carry its own files (such as a receipt under another run id), and `check` reads and judges the files too.
  - What the skill must name (an answer's field, a required term, a file's key) is never banned from it, even a tool or field name.
  - A text of four words or more in the reference's answer that a plugin data file holds and the case's data does not rejects the proposal (any other text is computed by rules the skill states), so the model adds the data calls that give it. In EXPECTED, such a text must be stated verbatim by the task's instructions or rules (and the skill then gives it), else the task is refused; a text that is itself JSON (a receipt, a hashed record) is built by rules instead, and the skill must name every key of it. A text whose every word is a word of the case's input or data (a repaired record) is computed from the case, and is neither. Nor is the whole text of a file a tool downloaded in the case's runs, in a task that declares network hosts: the agent downloads it too (a file the model wrote gets no such pass).
  - A task whose reference the plugin's server does not serve as declared is made as one without a reference: the student's verifier judges the proposed answer by itself.
  - A pinned answer that the student's verifier rejects for want of files the reference does not write goes to the proposed-answer path: the model proposes the answer and its files, and the student's verifier proves them.
  - A proposal's runs are made again after the reference is pinned (a student's verifier may require their files saved after it, as an anti-replay check), the answer moved onto their values; move proves against that same reference.
  - A proposal's runs are made in one session of the plugin's server, so state a set-up call leaves there (a run start_upgrade begins) is there for the next call (its judge).
  - A proposal's file may be `{"copy": <an input file>}` (an input the agent moves or copies, binary too) or null (an input it removes). For a task whose answer is the agent's files alone and whose reference pins `{sha256, path}` rows, code makes those files itself: each input of that sha256 at its path, every other input under the same root removed.
  - When the runs take an answer field whole (run_tests {code}, save_reconciliation {matches}), what they write is the plugin's tool record, which no agent can write: it leaves EXPECTED and the skill, `check` judges the answer by the task's rules itself (for code, running its tests), and for every candidate answer of the proof code makes that record again (its own fields put in the runs) before the student's verifier judges it.
  - A value the runs give differently each making (a run id, a path holding it) is volatile: the case takes the several-answers path, and its prompt is never required to give it, as a background fact or a file path.
  - Runs that give other values when made a second time (a run id, a digest) make the second making another correct answer: its answer is the first with each differing value swapped, its files the second making's, and the case takes the several-answers path when the student's verifier accepts it.
  - Code also tries copies of EXPECTED with each field that takes one of a set of values (an enum) set to each other value, and copies with every float moved a hair (by 1e-9 of it) and rounded to 4 places: a student's verifier that accepts one judges within a tolerance, so the case has several correct answers and `check` holds the tolerance.
  - A list the student's verifier accepts reversed but not sorted (a tour) keeps its order, and its reversal is another correct answer.
  - The skill is named after the task, or, when the task is named after the plugin, after the first words of its job.
  - A field, or a file beside answer.json, the student's verifier accepts with any one value changed is not judged: it leaves EXPECTED and the skill (it is printed), so `check` never demands what the student's verifier ignores.
  - It finds each answer list whose order the student's verifier ignores (it accepts the list reversed and sorted), states its sort rule in the skill, and stores EXPECTED sorted; the student's verifier must accept the sorted answer.
  - The skill model is shown the source of every plugin function the reference reaches on the cases' inputs (traced), and asked to state each rule the answer depends on exactly (what is hashed, the order, separators, encoding, rounding, masking).
  - It keeps the model's skill description and body only if it has no case value, no plugin name, no data field name and no top-level heading, and the whole skill names every answer field, how each file the agent writes is named, with every key of a JSON one (a file path the skill does not give, the prompt must), and every constant of the task's rules an answer uses (a word or number of the task's instructions, or a lowercase word or small whole number of the case's rules, such as a reason code or a status code), exactly as written; such a constant is never a case value. The words of the task's instructions, the words of the cases' rules that are no value of a case's data, and the files' paths are not case values. A plugin file name that is a plain word of the task's instructions or rules may be written, and so may a one-word tool name the task's description or rules use as an ordinary word; a tool name with _ or - never. A schema description naming a plugin file or tool, or holding an answer's value, is left out of the answer's shape, and the body describes that field.
  - `plugins.check_description` rejects a description under 30 or over 200 characters, on more than one line, a markdown heading, or one that repeats a run of four words.
  - It proves each verifier as above.
  - It refuses to finish a task with a file git ignores (`git check-ignore`); `.gitignore` keeps every task's skill and workspace files tracked.
- A run reads only `tasks/<plugin>/`: `plugins.task_folder` refuses a folder without `use-cases/`, and nothing on the run path names `submissions/` or `cases/`.
- Not enforced by code: absolute paths outside a prompt.
