# The rule for a task

Every task is self-contained, in `tasks/<plugin>/`:

```
tasks/<plugin>/
  plugin/                    the student's source
  skill/<name>/SKILL.md      how to do the task
  use-cases/NNN.json         one case each
  verifiers/verifier_NNN.py  one per case
```

**plugin/** is the student's source. It is used only to make a case: to compute EXPECTED and to learn the rules. It is never used at run or judge time. The skill, use cases and verifiers assume nothing inside it exists.

**SKILL.md** has frontmatter with `name` and `description`: one sentence of what the skill does and when to use it, at most 200 characters, with no repetition. The body gives the general rules in plain English, then the shape of `answer.json`, with placeholders such as `<dollars with two decimals>`, and how to decline. It holds no case data, no answer values, and no plugin file, tool or path names.

**use-cases/NNN.json** is exactly `{"prompt": ..., "verifier": ...}`. The prompt is what a real user would type: plain English with all the case's data, no JSON. It names the skill and `answer.json`. The verifier is the path of its verifier file, relative to the task's folder (`verifiers/verifier_NNN.py`).

**verifiers/verifier_NNN.py** is standard-library Python. It has a module-level `EXPECTED` (the answer's fields only) and `def check(workspace)`, which returns `{"correct": bool, "reason": str}`. It compares `workspace/answer.json` to `EXPECTED` under rules it states: exactly EXPECTED's fields, each value equal (text compared exactly as written), and any list it names as unordered matched by the field that names each entry. The reason names the first mismatch. `python3 tasks/<plugin>/verifiers/verifier_NNN.py <workspace>` prints the verdict and exits 0 or 1.

**A case is proven when it is made.** The student's verifier accepts the reference answer, and `check` accepts `EXPECTED` and rejects every copy of it with one value changed.

**A run** gives the harness the system prompt `You are a helpful assistant.`, the use case's prompt as the user prompt, and the skill installed where the harness reads skills. It judges the workspace with the verifier's `check`. Each run has its own folder, `outputs/<plugin>-<codehash>-<NNN>-<harness>-<model>-<YYYYMMDDTHHMMSS>/`. The codehash is the first 8 hex digits of a SHA-256 over the git-tracked files of `tasks/<plugin>/` except `plugin/`, which a run never reads.

**No absolute paths** appear anywhere: not in a task's files, not in what a harness is given, and not in anything committed.

## What code enforces

- `plugins.load_verifier`, run by `make_cases.py` and by every run, checks each verifier file. It imports only the standard library, with no relative import and no `sys.path`. It defines a module-level `EXPECTED` and exactly `def check(workspace)`. `plugins.run_check` requires check to return exactly `{"correct": bool, "reason": str}`.
- `plugins.use_cases` requires each use case to be exactly `{"prompt", "verifier"}`.
- `make_cases.py move=[<plugin>]` makes the three files from a task's cases.
  - It keeps the model's prompt only if it gives every value of the case's data (numbers matched numerically), no answer value, no plugin file, path or tool name, no code block, braces or machine path, and names the skill and `answer.json`.
  - It keeps the model's skill body only if it has no case value, no plugin name, no data field name and no top-level heading, and the whole skill names every answer field.
  - `plugins.skill_description` rejects a description over 200 characters or one that repeats a run of four words.
  - It proves each verifier as above.
- Not enforced by code: that a run reads nothing of `plugin/`. The run path for these tasks never opens it, and a run with `plugin/` renamed away still works. Also not enforced: absolute paths outside a prompt.
