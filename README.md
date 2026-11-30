# The rule for a task

Every task is self-contained, in `tasks/<plugin>/`, and `tasks/` holds nothing else:

```
tasks/<plugin>/
  skill/<name>/SKILL.md      how to do the task
  use-cases/NNN.json         one case each
  verifiers/verifier_NNN.py  one per case
```

A task is made from two things outside it, used only at make time:

```
submissions/<plugin>/        the student's original code, byte for byte
submissions/sources.json     where each submission came from
cases/<plugin>.json          our working data for the plugin: its case inputs and context, or its bug
```

**submissions/<plugin>/** is the student's code, unchanged. It is used only to make a task: to compute EXPECTED and to learn the rules. It is never used at run or judge time. The skill, use cases and verifiers assume nothing inside it exists.

**cases/<plugin>.json** is the input for making the task. It is removed once the task is made. A plugin entered as having a bug (`bug` set) keeps its reason there and gets no `tasks/<plugin>/`.

**SKILL.md** has frontmatter with `name` and `description`: one line of what the skill does and when to use it, at most 200 characters, with no repetition. The body gives the general rules in plain English, then the shape of `answer.json`, with placeholders such as `<dollars with two decimals>`, the canonical form of the answer wherever the task allows several (such as "List `shares` sorted by `person`, A to Z"), and how to decline. It holds no case data, no answer values, and no plugin file, tool or path names.

**use-cases/NNN.json** is exactly `{"prompt": ..., "verifier": ...}`. The prompt is what a real user would type: plain English with all the case's data, no JSON. It names the skill and `answer.json`. The verifier is the path of its verifier file, relative to the task's folder (`verifiers/verifier_NNN.py`).

**verifiers/verifier_NNN.py** is standard-library Python that defines only `EXPECTED` and `def check(workspace):`. At module level it holds nothing but a docstring, standard-library imports, the one `EXPECTED` assignment, the one `def check(workspace):` and `if __name__ == "__main__":`, which prints the verdict and exits 0 or 1: no other constants and no helper functions. `check` returns `{"correct": bool, "reason": str}`.

By default `check` is exact equality: `answer == EXPECTED`, where EXPECTED is the answer's fields only and true or false is never taken for a number. On failure the reason names the first differing field or path, worked out inside `check`. To make exact equality fair, the skill fixes a canonical form wherever the task allows several, and EXPECTED is stored in that form: where the student's verifier accepts a list in another order, the skill gets the sort rule and EXPECTED is sorted by it. Only when a task truly has several correct answers (such as several equally short sets of coins) may `check` hold task logic, written inside `check`. `python3 tasks/<plugin>/verifiers/verifier_NNN.py <workspace>` prints the verdict and exits 0 or 1.

**A case is proven when it is made.** The student's verifier accepts the reference answer, and `check` accepts `EXPECTED` and rejects every copy of it with one value changed.

**A run** gives the harness the system prompt `You are a helpful assistant.`, the use case's prompt as the user prompt, and the skill installed where the harness reads skills. It judges the workspace with the verifier's `check`. Each run has its own folder, `outputs/<plugin>-<codehash>-<NNN>-<harness>-<model>-<YYYYMMDDTHHMMSS>/`. The codehash is the first 8 hex digits of a SHA-256 over the git-tracked files of `tasks/<plugin>/`.

**No absolute paths** appear anywhere: not in a task's files, not in what a harness is given, and not in anything committed.

## What code enforces

- `plugins.load_verifier`, run by `make_cases.py` and by every run, checks each verifier file by its syntax tree. It imports only the standard library, with no relative import and no `sys.path`. At module level it holds only a docstring, imports, one `EXPECTED` assignment, one `def check(workspace):` and the `__main__` guard. `plugins.run_check` requires check to return exactly `{"correct": bool, "reason": str}`.
- `plugins.use_cases` requires each use case to be exactly `{"prompt", "verifier"}`.
- `make_cases.py 'move=[<plugin>,...]' workers=N` makes each plugin's `tasks/<plugin>/` from `submissions/<plugin>/` and `cases/<plugin>.json`, N at once. Nothing is written for a plugin unless every file is made and proven; then its cases file is removed. A plugin that fails is reported with its reason, and the others are still made.
  - It keeps the model's prompt only if it gives every value of the case's data (numbers matched numerically), no answer value, no plugin file, path or tool name, no code block, braces or machine path, and names the skill and `answer.json`.
  - It finds each answer list whose order the student's verifier ignores (it accepts the list reversed), states its sort rule in the skill, and stores EXPECTED sorted; the student's verifier must accept the sorted answer.
  - It keeps the model's skill description and body only if it has no case value, no plugin name, no data field name and no top-level heading, and the whole skill names every answer field.
  - `plugins.check_description` rejects a description over 200 characters, on more than one line, or one that repeats a run of four words.
  - It proves each verifier as above.
- A run reads only `tasks/<plugin>/`: `plugins.task_folder` refuses a folder without `use-cases/`, and nothing on the run path names `submissions/` or `cases/`.
- Not enforced by code: absolute paths outside a prompt.
