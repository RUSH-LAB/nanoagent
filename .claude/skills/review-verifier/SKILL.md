---
name: review-verifier
description: Fill the "Deterministic verifier judged by LLMs" part of one task's review in feedback/<verdict>/<task>.md, once a human has filled the rest. Use when asked to review or judge a task's verifier.
---

# Review a task's verifier

The argument is a task's review file `feedback/<verdict>/<task>.md`, given by its `@feedback/<verdict>/<task>.md` path or by `<verdict> <task>`. The file starts at `# [ ] <task>`. Its task is `tasks/<verdict>/<task>/`. If the verdict is technical, unreasonable or visual-game, its task is in `appendix/stale/tasks/`, no longer worked on and out of `./run.sh check`'s reach: stop, say so, and change nothing.

This skill helps a human reviewer. It does not judge whether a run is right; that is still the job of the deterministic verifier.

## 1. The human goes first

Run this skill only after a human has filled every field before `Deterministic verifier judged by LLMs:`: in `## [ ] Task prompt`, Example, Natural or too structured and its Reason; in `## [ ] Skills`, every field and Reason; in `## [ ] Verifier`, the `No LLM involved in the verifier` check mark, ticked `[x]`. `N/A` counts as filled. Tool bundle or custom's Reason is filled when both `Why custom:` and `Why bundle:` under it are. If any is empty, stop, name the empty fields, and change nothing.

## 2. Read the task

Read the skill (`skill/*/SKILL.md`, especially `## Output format`), every `use-cases/NNN.json` and its files, and every file in `verifiers/`. Run `./run.sh check task=<task>` from the project root. It confirms that each verifier passes a run that gives EXPECTED and fails the same run with one value changed. If it fails, say so in the review and quote its first problem.

## 3. Judge

Answer each question with evidence, either a `path:line` or what a command printed. Never claim a check you did not run. A hand-worked example is evidence only when it is small enough for the human to repeat it.

- **Reasonable**: `Yes`, `Partly` or `No`, then a Reason that covers three points:
  - It checks what the prompt asks for, no less and no more.
  - Where EXPECTED comes from. If it comes from the same code the skill gives the agent (a solver in `verifiers/` copied from the skill's tools, for example), the skill and the verifier share one answer key, and a bug in it is never caught. Say so.
  - Every format rule it enforces (file names, columns, order, case, number format) is stated in the skill's `## Output format`. Name any rule the skill does not state.
- **Too vague, what it would miss**: name the wrong answers it would accept, as concrete runs (for example, "a decisions.csv with the right rows but a wrong reason column passes, because …"). If it compares everything, say `Not too vague` and what it compares.
- **Corner cases**: inputs in the cases' data, or ones a real user would send, that it gets wrong: a right answer it rejects, or a wrong one it accepts. Look for sorting (case-sensitive or locale), ties, empty inputs, cycles, duplicates, whitespace, number rounding and dates.

## 4. Write

Fill only the three fields under `Deterministic verifier judged by LLMs:`, in the format the file already uses: one line per field, a `  - Reason:` line under Reasonable, plain sentences without trailing full stops. Leave `Feedback from human on verifiers:`, every checkbox and every other section unchanged. Then tell the human, in a few lines, what you found and which claims they should check by hand.
