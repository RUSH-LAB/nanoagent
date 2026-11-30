# Issue Repro

A `nanoagent.plugin/v1` plugin (NanoAgent 0.5) whose task, `reproduce-issue`,
hands an agent a real bug report from SWE-bench Verified and the repository at
the commit that had the bug, and asks for a minimal test that fails because of
that bug, passes once the project's actual fix is applied, and leaves the
existing tests unaffected. The member names any issue the catalog offers (by
its id, such as `django__django-16485`, its GitHub pull request URL (or its `.diff`/`.patch` form), or
`owner/repo#16485`). The bug report ships with the plugin; the repository is
fetched at set-up and the hidden fix only when judging, each checked against
the digests the build recorded. The fix never enters the agent's workspace or
the plugin's package: the trusted `judge` tool fetches it, applies it in place
and reverts it, and the verifier reads only what the judge recorded.

## Tools

| Tool | Does | Code |
|---|---|---|
| `pin_instance` | The task's reference, never the agent's, and offline: pins the catalog's sha256 of the bug report and the fix (set-up refuses a bundled report, and the judge a fetched fix, unless they match), where the judge may take the fix from (`fix_sources`), the judge's key (derived from the fix's digest), the checkout's hashes, the limits, and the digest of any judgement the workspace held before the run | `src/plugin/repo.py` |
| `start_instance` | Sets the instance up for this run with no dataset request, in two threads: the bundled bug report (checked by sha256), the archive from codeload (its file list and protected tree checked against the catalog) and a git baseline; and the pinned CPython build (downloaded from releases.astral.sh, checked by sha256) with the hashed lock installed into a virtual environment. Set-up keeps running between calls: a call past its 140 s answers `complete: false` and the next call waits for it. Returns the bug report (4 000 characters; the whole of it is in `issue.md`), where the names it mentions are defined, related test modules and the first lines of one, the test folders, how tests are named, and the fit tag | `src/plugin/repo.py` |
| `list_files` | One folder of the repository, up to 500 entries | `src/plugin/files.py` |
| `read_file` | Up to 200 lines (8 KB) of one file | `src/plugin/files.py` |
| `search` | A regular expression over the files a glob selects, up to 50 hits | `src/plugin/files.py` |
| `write_test` | Creates, appends to or replaces a test module inside a test folder (`test*.py`, `tests.py`, or the repository's own test globs such as pytest's `testing/python/*.py`), at most 64 KB; refuses `conftest.py`, `__init__.py`, configuration and anything outside the test folders. Lists the file's new test functions and, with `run`, runs them on the buggy checkout, naming any the test runner does not collect (`not_collected`: a module-level `def test_*` under Django's runner, a test method in a class pytest does not collect) and putting back any file the run changed outside the test folders (`restored`) | `src/plugin/files.py` |
| `run_tests` | Runs up to 20 test files or tests on the buggy checkout, 120 s at most, and returns the counts, the failing tests and the last lines of output | `src/plugin/testing.py` |
| `judge` | Records what changed and how the changed tests behave, in stages (`.judge/progress.json`; a call past its budget answers `complete: false`): the changed modules as committed (baseline); the agent's on the buggy checkout, then its new tests alone with another hash seed in reverse order; the new tests twice the same two ways with the fix applied from memory (fetched in a step of its own before the first of these runs, bounded by what is left of the call, from the dataset server, else from the pull request's diff where the build proved it gives the same fix, and checked by sha256; when neither answers, the call records nothing and asks to be called again); and two decoys, the buggy files with the fix's added lines appended as comments and the fixed files with its removed lines appended as comments, where a test that calls the code behaves as on its side and one that reads the source text does not. It scans the added code (unconditional skip and xfail marks, reading source instead of calling it, the plugin's data hosts), hashes the protected files after every stage and puts back what a run changed or left outside the test folders (recorded with the stage's name), leaves out new functions the runner did not collect in the first buggy run (`not_collected`), writes the signed `.judge/judgement.json`, the judged copies under `reproduction/` and their committed versions under `.judge/pristine/`, and tells the agent which files changed and which new tests it judged: never an outcome. A run of whole test files gets 60 s and a run of the new tests 45 s; when one times out, the answer says so and suggests a smaller or new test file. A run cut short by the call's budget (not by its own cap) is left for the next call, never recorded as timed out. Called again with nothing changed, it answers from its record | `src/plugin/judge.py` |

### Tasks

The task, `reproduce-issue` (agent runner, with `start_instance`, `list_files`, `read_file`, `search`,
`write_test`, `run_tests` and `judge`; reference `pin_instance`), takes one input, the instance, and ends
with `submit` and a `ReproductionOutput`: the instance, the new tests, the changed files and a 20-600
character claim of what the test asserts and how the bug makes it fail.

## The task

The member names any issue the catalog offers. Before the agent starts, NanoAgent runs `pin_instance`
(offline) and pins the answer key. The task's instructions fit a hosted run's six steps:

1. `start_instance` (again while it answers `complete: false`).
2. Read the code the report is about and the related test module, in one step.
3. `write_test` with `run`: the new test, run on the buggy checkout.
4. One more `write_test` if the test passed or failed for another reason (a typo, an import error).
5. `judge` (again while it answers `complete: false`), then `submit`; both in one step when steps are short.

The agent never sees an outcome from the judge, only which files changed and which new tests it judged.

## Ground truth

- **Bug reports**: [SWE-bench Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified)
  (MIT), bundled in `src/plugin/data/issues.json` (the offered instances' problem
  statements, about 0.4 MB). Each equals by sha256 the published copy and the
  Hugging Face row the build read; set-up checks it against the catalog again.
  They ship because the dataset server's `/rows` API has outages (see Limitations)
  and set-up should not depend on it; a bug report is what the agent reads anyway.
- **Fixes**: never bundled, so the answer stays out of the package. The judge
  fetches the fix before its first run with the fix: from the dataset server's
  `/rows` API (one row by its offset), else, for the instances whose
  `fix_fallback` the build proved, from the pull request's diff
  (`github.com/<repo>/pull/<n>.diff`, which redirects to
  `patch-diff.githubusercontent.com`) cut to the dataset's form: the sections of
  the fix's files in its order, without the `index` lines. Either way it is
  checked by sha256 and kept in the judge's memory only.
- **Repositories**: `codeload.github.com` at each instance's buggy commit,
  checked against the file list and protected tree the build recorded. Licences
  are each project's own, listed per instance in the catalog; nothing from the
  repositories ships in this plugin.
- **CPython**: python-build-standalone builds from `releases.astral.sh` (the
  host uv itself uses), sha256-pinned per platform in `src/plugin/data/pythons.json`.
- **Packages**: `pypi.org` and `files.pythonhosted.org`, wheels only, every file
  checked against the hashed locks in `src/plugin/data/envs.json`.

### The catalog

<!-- catalog-numbers -->
This build offers **288 of the dataset's 500 instances**, 284 of them tagged `hosted` and 4 `local`; for 288 of them the judge can also take the fix from the pull request's diff:

| Repository | Offered | Hosted |
|---|---|---|
| django/django | 172 | 172 |
| sympy/sympy | 52 | 51 |
| sphinx-doc/sphinx | 24 | 24 |
| pydata/xarray | 20 | 19 |
| pytest-dev/pytest | 12 | 12 |
| psf/requests | 3 | 3 |
| mwaskom/seaborn | 2 | 0 |
| pylint-dev/pylint | 2 | 2 |
| pallets/flask | 1 | 1 |

Not offered, by reason: its repository builds C extensions, which these environments do not compile (88), the upstream test could not be rewritten as an added test that passes every check (64), its upstream test does not fail on the buggy commit in this environment (25), its upstream test names could not be matched to tests in the repository (9), its upstream test gives different results from run to run (9), set-up and judging take longer than a tool call allows (9), its environment does not install from wheels on macOS and Linux (6), its upstream test does not pass with the upstream fix in this environment (2).
<!-- /catalog-numbers -->

Each offered instance carries a **fit** tag measured from a scripted run under
the macOS sandbox from a cold cache: `hosted` when the answer key, set-up, a
test run and judging take at most 60 s of tool time (set-up at most 45 s,
judging at most 40 s, each in one call), so a hosted run's 180 s leaves room
for the model; `local` otherwise (run it with a longer per-call timeout,
`nanoagent plugin agent ... timeout=600`). `start_instance` says which in plain
words.

An instance is offered only when the build-time oracle (`src/plugin/tools_dev/`)
proved all of:

| | Check |
|---|---|
| V1 | The dataset server's row is byte for byte the published dataset's (its bug report is bundled; whether its pull request's diff gives the same fix is recorded as `fix_fallback`); the repository archive at the buggy commit fits, and its file list and protected tree are hashed |
| V2 | Its environment installs from wheels only: a CPython build pinned by sha256 and a hashed lock, resolved for macOS arm64, macOS x86-64 and Linux x86-64 |
| V3 | With SWE-bench's own test patch, its FAIL_TO_PASS tests fail on the buggy commit and pass with the upstream fix, twice each (hash seed 0 in order, hash seed 1 reversed) |
| V4 | SWE-bench's test, rewritten as an added test (the gold), is approved by the real tools and verifier through NanoAgent's task runner, under the sandbox |
| V5 | Its test modules ran in at most 45 s in the oracle (three quarters of the judge's 60 s for a run of whole test files), and no run timed out while judging the gold |
| V6 | The gold's decoy runs and static scan are clean |

The rest of the dataset is listed in `src/plugin/data/catalog.json` under
`rejected`, each with the plain reason a member sees when asking for it (the
repository builds C extensions, its test needs non-test files changed, ...).

## Constraints

The unit is the test function (or method): `write_test` and `judge` list functions, `minimal` counts
them, and a parametrized function is judged as a whole. It reproduces the bug when, in both runs on
the buggy commit, the same non-empty set of its cases fails or errors and none is skipped (cases that
already pass on the buggy commit are controls), and every case passes in both runs with the fix. A
function may have at most 50 cases.

`verifier/constraints.py` checks twenty constraints in order. Every entry of the verdict's
`details.constraints` has the same keys: `{id, constraint, ok, expected, actual, message}`. `ok` is `true`
(holds), `false` (fails) or `null` (not checked, because an earlier constraint it rests on did not hold);
`message` says why a check failed or what it waited on (`"Not checked: judged did not hold."`), and is
`""` when it holds. The constraint ids are not part of the judge's signed record. The example messages
are the verifier's own, from the offline tests on the plugin's synthetic instance (`example__calc-1`, a
calculator whose `add` subtracts).

| # | id | What it checks | Example failure message |
|---|---|---|---|
| 1 | `instance-offered` | The input names an offered instance and the reference is its pin (fix, report, checkout and commit digests, and the fix's sources, equal the catalog's) | example__calc-99 is not a SWE-bench Verified issue this plugin offers; closest offered: example__calc-1 |
| 2 | `submitted-instance` | The submission names the task's instance | The submission names example__calc-2; the task is example__calc-1 |
| 3 | `claim-written` | The claim has 20 to 600 characters | The claim must say in 20 to 600 characters what the test asserts and how the bug makes it fail (it has 5) |
| 4 | `judged` | A complete version-2 judgement of the changed test files exists; what is checked from here on is its judged copies (a `write_test` after the last `judge` changes nothing that is checked) | No judgement: call judge after your last change |
| 5 | `judged-this-run` | It differs from any judgement the workspace held before the run, and carries this run's set-up token | The judgement is from an earlier run: call start_instance and judge in this run |
| 6 | `judgement-authentic` | Its signature matches the key the reference derived from the fix; its instance, fix, commit and hashes are the pin's; and the fix it ran with came from one of the pin's sources | The judgement was not written by this plugin's judge for this instance and fix (signature mismatch) |
| 7 | `files-as-judged` | Every judged test file under `reproduction/`, every committed copy under `.judge/pristine/` and `tests.diff` hash as recorded; nothing else is under `reproduction/`; no file changed while judging | tests/test_calc.py changed after the judge ran: call judge again after your last change |
| 8 | `submission-matches` | The submission lists exactly the judged new tests and changed files | The submission lists tests the judge did not find: tests/test_calc.py::test_ghost |
| 9 | `only-test-files` | Only test modules inside the test folders changed; nothing was deleted | Not test modules: tests/helper.py: a test file is named test*.py or tests.py |
| 10 | `source-untouched` | The protected tree hashed as the pin after every judged stage, and no judged run changed or left a file outside the test folders (the judge puts such files back after the stage, and `run_tests`/`write_test` after their runs, so later calls start from the buggy commit; only judged runs fail this check) | The test runs changed the repository's code (buggy_1: calc/helper.py; buggy_2: calc/helper.py; …); the judge put it back |
| 11 | `existing-tests-kept` | Existing test code only gained statements (the judge's AST check) and lines (the verifier's own check of the copies), and no addition binds an existing test's name again in its scope (a redefinition, an assignment or an import of that name replaces the test), nor rebinds names or runs code from text at run time, which a passing no-op could hide behind: writes through `globals()`, `vars()`, `locals()`, a `__dict__` or `sys.modules` (any at import time; inside a function, with a computed key or a test's name), `setattr`/`delattr` on the module or an existing test, attribute assignments to an existing test, `exec`/`eval`/`compile` at import time or of text naming a test, and `reload` (the judge's scan of the added code, recorded under `static.dynamic`) | Existing tests are defined again, which replaces them: tests/test_calc.py::test_mul |
| 12 | `minimal` | 1-5 new test functions (cases of a parametrized function are not counted; at most 50 per function), at most 150 added lines, at most 2 files; a function the runner does not collect is not a test | 6 new tests (at most 5) |
| 13 | `not-skipped` | No unconditional skip or expected-failure mark (`pytest.mark.skip`, `unittest.skip`, `pytest.mark.xfail` without a condition, `expectedFailure`, a module's `pytestmark`), and no skipped, xfailed or xpassed outcome in any run: a conditional skip that does not fire is judged by its outcome | A new test is marked or ran as skip/xfail: tests/test_calc.py:15: skip |
| 14 | `tests-behaviour` | The added code does not read source (`inspect.getsource`, `linecache`, a fix file's repository path or its `<folder>/<file>` tail, never a bare file name such as `__init__.py`) or name the plugin's data | The test reads instead of calling: tests/test_calc.py:14: getsource |
| 15 | `runs-complete` | Every needed run recorded, none timed out or skipped | Runs did not finish: buggy_1 (timed out) |
| 16 | `stable` | Each new test had the same outcome and exception type in both runs on each side | tests/test_calc.py::test_seeded is flaky: on the buggy commit failed then failed, with the fix failed then passed |
| 17 | `fails-on-buggy` | Each new test function failed or errored on the buggy commit in the same non-empty set of cases in both runs, its other cases passed (controls), none was skipped, never as a collection error | tests/test_calc.py::test_mul_again does not fail on the buggy commit (passed) |
| 18 | `passes-with-fix` | Every case of each new test passed with the fix in both runs, and the cases are the ones run on the buggy commit (a different set is named as such) | tests/test_calc.py::test_never does not pass with the upstream fix (failed, AssertionError) |
| 19 | `decoy-unchanged` | Each new test behaved as on its side when the files the fix changes only gained comments: the buggy files with the fix's added lines, the fixed files with its removed lines (a test reading the source text instead of calling the code flips) | A new test behaves differently when the fixed files only gain comments, so it reads the source instead of calling the code: tests/test_calc.py::test_sniffs |
| 20 | `existing-unaffected` | Every existing test of the changed modules kept its outcome | Existing tests changed outcome: tests/test_calc.py::test_mul (passed -> failed) |

How it is scored:

- **Valid** only when all 20 hold, and then the score is 1.0.
- **Otherwise** the score is the share of the 20 that held, at most 0.99.
- **The message** names the first failing constraint, why it fails, and how many more fail, e.g.
  `not-skipped: A new test is marked or ran as skip/xfail: tests/test_calc.py:15: skip (+2 more)`.
  A valid verdict says `All 20 checks hold: 1 new test fails on the buggy commit and passes with the
  upstream fix in both runs; 2 existing tests unaffected.`
- **`details`** also carry the instance, the provenance (dataset revision, buggy commit, pull request,
  the fix's and the report's sha256, where the fix came from), the fit tag, each new test's outcome in
  every judged run (`tests`), the test diff, the changed files, how many existing tests were re-run,
  and any function the runner did not collect. The result card draws the claim, the checks, the runs
  and the diff.

`verify_input` refuses an instance the catalog does not offer (with the
reason, or the closest offered ids); `verify_output` holds every tool's answer
to its bounds and the judge's answer to its record. The verifier reads only
the workspace and the plugin's own catalog: it runs nothing and has no clock.

## Limitations

- The judge is trusted code that runs the agent's tests; the checkout lives
  outside the workspace (a Django checkout has more files than the host writes
  back), so the verifier relies on the judge's protected-tree hashes, taken
  after every stage, and cannot re-hash the source itself. The judgement's
  signature is tamper evidence, not secrecy: the key derives from a public fix
  and a salt in the package. Integrity against code the agent runs rests on
  that code being unable to write the workspace after the judge: anything the
  judge can read, a test can too. A judgement agent-run code cannot produce
  needs a per-run secret from the host (the reference handing the judge a key
  the agent's processes never see, or the host recording the digest of the
  judgement the judge tool returned); this plugin cannot provide one alone.
- A test runs inside the same sandbox as the judge and may reach the same
  hosts; the static scan, the two decoy runs and the fix kept out of the
  workspace make reading the source or the fix instead of reproducing the bug
  fail, but a test written to evade all three is out of scope.
- Existing tests are re-run for the modules the agent changed; a new test
  module's import-time side effects on other modules' tests are not observed.
- The fix is read when judging from the Hugging Face dataset server's `/rows`
  API, which has outages: during the build it twice refused every request for
  about ten minutes, and otherwise answered 503 or 502 to roughly 2 % of
  requests. With a proven fallback the judge tries the dataset three times, then
  the pull request's diff; without one it retries for about a minute. When no
  source answers, `judge` records nothing and says so, and calling it again
  retries: no verdict rests on a run without the fix. Set-up no longer contacts
  the dataset server.
- Tests that need the network fail under the sandbox, so instances whose
  upstream test does (linkcheck, httpbin) are rejected.
- Environments are validated by running on macOS arm64 only; the macOS x86-64
  and Linux x86-64 locks are resolved for their platforms (wheels exist and
  hash-pin) but have not been run there.
  Python versions older than 3.8 are raised to 3.8 or 3.9, so a few instances
  behave differently than in SWE-bench's own images and are rejected.
- The hosted runner ends a whole chat run at 180 s; `local` instances need a
  longer per-call timeout. Steps are few (six), so the instructions keep the
  flow to five tool steps.

## Layout

- `contract.py`, `nanoagent.yaml`: the tools' and the task's typed inputs and outputs, and the manifest.
- `src/plugin/`: the MCP server (`__main__.py`); `repo.py` (pin, set-up, layout), `files.py`, `testing.py`,
  `judge.py`; `catalog.py`, `ids.py` (instance ids, byte-identical in `verifier/ids.py`), `pythons.py`,
  `upstream.py` (every fetch), `pyast.py`; `runners/` (the pytest JSON plugin and the Django runner copied into
  each environment); `data/` (`catalog.json`, `envs.json`, `pythons.json`, `issues.json`).
- `src/plugin/tools_dev/`: the build pipeline (`dataset`, `pythons`, `recipes`, `envs`, `names`, `gold`, `oracle`,
  `sources`, `make_catalog`, `harness_runs`, and `scan_added`, which runs the judge's static rules over every gold
  rewrite and any known-good tests), development only.
- `verifier/`: `constraints.py` (the twenty), `instance.py`, `judge.py`, `files.py`, `write.py`, `runs.py`, `checks.py`,
  `catalog.py`, `ids.py`.
- `ui/renderers.js`, `ui/renderers.css`: the result card (the claim, the checks, every run's outcomes, the diff).
- `tests/`: offline tests on a synthetic instance (`synthetic.py` fakes the dataset server, the pull request's
  diff and codeload), the card's checks list drawn under Node (`test_ui.py`), the network tests of a real
  instance, the runners' fixtures, and the harness cases (`cases/`).

**Where files go.** The workspace holds `issue-repro/<instance>/issue.md`,
`reproduction/` and `.judge/` (`ready.json`, `judgement.json`, `tests.diff`,
`pristine/`). The checkout, its CPython, virtual environment, subprocess home
and run records live in `<temp dir>/nanoagent-issue-repro-<sha256 of the
workspace path>/` for the run's process only (the sandbox gives each launch its
own temp folder); a new run sets up again.

## Develop and run

```bash
uv sync --extra dev
uv run pytest                          # offline: a synthetic instance end to end
NANOAGENT_NETWORK=1 uv run pytest -m network   # a real instance over the network
```

Rebuild the catalog (development only; everything it downloads goes under
`~/mochi-dev/runs/issue-repro/build/`):

```bash
uv run --frozen python -m plugin.tools_dev.dataset
uv run --frozen python -m plugin.tools_dev.pythons
uv run --frozen python -m plugin.tools_dev.envs
uv run --frozen python -m plugin.tools_dev.oracle --jobs 6
uv run --frozen python -m plugin.tools_dev.sources          # the bundled reports' rows, the pull request fallbacks
uv run --frozen python -m plugin.tools_dev.make_catalog --provisional
uv run --frozen python -m plugin.tools_dev.harness_runs gold --jobs 4
uv run --frozen python -m plugin.tools_dev.harness_runs adversarial --instances pallets__flask-5014 django__django-16485
uv run --frozen python -m plugin.tools_dev.harness_runs timing
uv run --frozen python -m plugin.tools_dev.make_catalog
```

The harness runs need NanoAgent and its scripted runner (`scripted_task.py`,
`run_cases.py`); each case plays the agent's steps through the real tools under
the macOS sandbox, and NanoAgent's own `verify_task` judges it.

### Reproduce the verification without an LLM

The offline suite above already checks every constraint on the synthetic instance. Each case under
`tests/cases/` scripts the agent's steps instead of a model and states the verdict it expects (`expect`),
naming the constraint that must fail where its message starts with fixed words: two gold cases (`gold-*`:
the upstream test of `django__django-16485` and of `pallets__flask-5014`, rewritten as an added test;
valid at 1.0) and seventeen wrong rows on each (`wrong-*`: a test that passes everywhere or fails
everywhere, a flaky one, a skip mark, too many tests, `conftest.py`, an edit of the source, a forged or
stale judgement, an edit after judging, no judge, a test reading the source, a test checking the fixed
file's text, an unjudged test submitted, an unknown instance, a weakened existing test, a short claim).
They are generated by `src/plugin/tools_dev/harness_runs.py` and kept as files. No model runs anywhere.

They run through NanoAgent's own task runner (the course harness in `~/mochi-dev/harness`, run with the
Python NanoAgent 0.5 is installed in), under the macOS sandbox. The cases fetch the repositories, CPython
and packages; each run writes its `verdict.json` under `~/mochi-dev/runs/issue-repro/`:

```bash
NANOAGENT_PYTHON=~/mochi-dev/rushlab/nanoagent/.venv/bin/python
$NANOAGENT_PYTHON ~/mochi-dev/harness/scripted_task.py . tests/cases/gold-pallets__flask-5014.json --sandbox seatbelt
$NANOAGENT_PYTHON ~/mochi-dev/harness/run_cases.py . tests/cases --sandbox seatbelt --jobs 2   # all 36
```
