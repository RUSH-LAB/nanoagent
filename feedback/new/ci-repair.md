# [ ] ci-repair

**Decision (suggested by AI): technical. Repairing a GitHub Actions workflow from a contribution guide and a failed run log is real work, but it is a developer's job, not an everyday need; the verifier parses the edited YAML against the case's own guide and runs nothing, so it is decidable**

Author: Jacob Lieb (jwlieb, jwl10)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: configuration repair, developer tooling

Difficulty: Easy
  - Reason: The failed run log names the fault in almost every case (a missing directory, unpinned actions, a swallowed lint error, a missing trigger), and the guide lists every command to copy; only 001 hides a second fault the log does not show (`pytest test` for `tests`). The PR's Codex pilot got 10/10

Skill summary: A developer whose CI went red or stopped checking (after a package move, an action-pinning policy, a rewrite) asks to fix the workflow; it reads CONTRIBUTING.md for the events, runner, pinned actions and per-package commands, finds each package's folder from its pyproject.toml name, and rewrites .github/workflows/ci.yml so every job checks out, sets up uv, installs and runs each listed check exactly once in the package folder, with read-only permissions and no ignored failures or skipped steps; for example, after telemetry-rollups moved to services/metrics, the job's working directory still pointed at packages/metrics

Background (non-technical general description): Software teams have a robot (continuous integration, here GitHub Actions) run the tests and checks on every change before it is merged. Its instructions are a small settings file in the project. When a folder moves, a security rule changes or someone edits the file carelessly, the checks either fail for the wrong reason or quietly stop checking. The developer then fixes the settings file to match the team's written rules, using the error from the failed run

## [ ] Task prompt

- Example: CI for telemetry has been red since we moved the package. Please fix the workflow in this checkout so we can merge the move. I saved the failed run log.
- Natural or too structured: Natural
  - Reason: Short requests a developer would send a colleague, with the log and guide as attached files; no rules restated. Some lean on the guide's terms ("put the setup and checks back into the supported sequence" in 007), but read as real requests

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It is tied to one repository policy shape (a CONTRIBUTING.md with a "CI events" line, a runner, two pinned actions and an Install/Test/Lint/Build table, uv projects) and spells out the exact YAML subset the verifier accepts
    - Why bundle: N/A
- Unique and specific to the task prompt: Yes
  - Reason: It only covers uv Python packages under this guide format and a single ci.yml
- Reasonable: Partly
  - Reason: Following the team's guide when fixing CI is real practice, but the Output format reads as the verifier's grammar ("ordinary whitespace between words", "an event mapping with an empty body", "an omitted working directory is fine"), not as guidance a team would write
- Why this specific skill: It fixes what a correct workflow is (exact events with no filters, contents: read only, checkout then setup-uv then install then checks, each check once in the package folder, no continue-on-error, if, || true or extra options), so every answer is judged the same way
- Could other common skills do it: Partly
  - Reason: A general "fix my GitHub Actions" skill would repair the named fault, but would not forbid branch filters, extra steps or options the policy rejects

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/workflow.py reads the case's original CONTRIBUTING.md and pyproject.toml names (policy(), :36-54) and checks the edited ci.yml structurally: events, permissions, runner, the two pinned actions as steps 1-2, install as step 3, each listed check once in the package directory (:79-146), and that every other supplied file is unchanged byte for byte (:149-164). It runs nothing. Each rule it checks is stated in SKILL.md
- Too vague, what it would miss: Not too vague; it whitelists keys at every level, so extra options, filters, conditions, `|| true` (the command must match exactly) and continue-on-error are all rejected. It does not check that the workflow would actually pass on GitHub (e.g. a real package's tests), by design
- Corner cases: Strict where the skill is loose: a `${{ github.workspace }}/reports` or absolute working directory, a trailing comment on a run line, `shell:` or `env:` on a step, or `workflow_dispatch` added for convenience are all rejected; the skill's "other workflow options are outside the policy" covers them, but only implicitly. A job whose install is not exactly step 3 is rejected; the skill says "runs the listed install command before its checks", which implies but does not say "right after setup". YAML 1.1 booleans are disabled so `on:` parses as a key (:13-33)

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task. Skill fix-ci-workflow (repair a GitHub Actions workflow after a CI failure, using the repository's CONTRIBUTING.md, its package locations and the failed run log: root permissions contents: read, the listed events, the guide's runner, the two pinned actions, the install command and the listed checks); env/ with pyyaml 6.0.3; 10 cases, each a small repository checkout (.github/workflows/ci.yml, CONTRIBUTING.md, ci-failure.log and one or two Python packages); the answer is the edited ci.yml; solver verifiers/workflow.py parses the YAML and checks it, and runs nothing. Per the PR's Codex pilot: 7.4 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, one fault each, mostly named by the log: 001 package moved (stale working directory, plus a silent `pytest test` typo), 002 trigger narrowed to push on main, 003 unpinned actions, 004 continue-on-error and `if: false`, 005 integration suite dropped, 006 one step's directory points at the other package (two packages), 007 install before checkout and without `--frozen`, 008 missing merge_group trigger and old runner, 009 `|| true` and contents: write, 010 second job builds from an old folder. The faults differ, but the fixtures are one template: every case has the same two action SHAs, the same four commands, the same CONTRIBUTING.md wording and a toy package with an `average` function and the same two tests. Overlaps: 001, 006 and 010 are all a wrong working directory; 004 and 009 are both swallowed failures. Weakest: 010 and 001 (same fault, different job shape)
- New problems: the skill's Output format is written as the verifier's accepted grammar (e.g. "Use one event string, an event list, or an event mapping with an empty body", SKILL.md:24-25) rather than as a team's CI policy; the fixtures are hand-made from one template, not real repositories. `./run.sh check task=ci-repair` fails only on the expected "exactly 001.json ... 005.json" line
- **Suggested decision: technical** — move from new to technical: the verifier is sound and code-computed, but CI workflow repair is a developer's job, the cases are easy single-fault fixes from one template, and the skill restates the verifier's grammar.
