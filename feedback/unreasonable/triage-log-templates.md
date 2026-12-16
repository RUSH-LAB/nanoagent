# [ ] triage-log-templates

**Decision: Drop. Same as the other triage tasks: IT-only on-call work that log tools already do (Datadog, Splunk and Elastic group log lines into patterns and show which spiked); the answer depends on the author's own masking rules and halves split, so another reasonable grouping gives a different answer**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, application logs

Skill summary: It finds which kind of error message in an application log grew the most from the first half of the log to the second, by grouping messages that differ only in their variable parts

Background (non-technical general description): Applications write log files recording events and errors, and engineers reading them during an incident need to see which kind of error is getting worse. Because the same error appears with different ids, names or numbers each time, log tools group lines into message templates by masking those variable parts. The on-call engineer uses the result to spot what started spiking

## [ ] Task prompt

- Example: Checkout fell over around noon UTC on Halloween and I pulled the app log for that stretch, it's attached. Everything looks normal at the top and goes bad partway down. Which error took off?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the project's own masking rules for the log lines and its own halves definition
    - Why bundle: Anyone looking at an application log can use it, and it can work together with other triage skills
- Unique and specific to the task prompt: No
  - Reason: It works for any application log in this line format
- Reasonable: No
  - Reason: IT-only work that log tools already do, with the author's own grouping rules
- Why this specific skill: The masking order and the split of the log in halves decide which lines count as the same error
- Could other common skills do it: No
  - Reason: The six masking rules, the halves rule and the tie rule are only in the skill, so other skills would group the errors differently

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the error template that grew most with both counts. The expected answer is computed from the case's log by the masking code in triage.py, and the three-line format is in the skill. The prompts do not ask for the template format, but the skill covers it
- Too vague, what it would miss: Not too vague; it compares the template text and both counts exactly
- Corner cases: The mask lookarounds (triage.py:15) do not match an IP followed by a period, so such an IP would turn into <NUM> where the skill says <IP>, and the skill does not mention this. Words of 8 or more hex letters with no digit stay unmasked, which the skill states. Ties go to the template that sorts first, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #90 (vxanonymous, vtn6): vtn6: use cases 006-010 for the five triage tasks
- Merged: no: the PR only adds use cases to the five triage tasks, all dropped by the staff review (feedback/unreasonable/), and does not address the drop reason (IT-only on-call work that log and incident tools already do)
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged; the data comes from seeded generators kept outside the repository. Each case attaches a service log (payments, search, shop, notify, media). Traps the PR lists: the spike on line 501 of 1,001; a WARN template growing faster than any ERROR; a tie decided by text order; quoted subjects; a hex id that masks to <HEX>
- Review points it touches: Decision (Drop: log tools already group lines into patterns; the answer depends on the author's own masking rules and halves split): not addressed; the new cases are of the same kind. Task prompt: five more prompts
- Your update:

### PR #107 (vxanonymous, vtn6): data-query: a pi variant with one exact query tool, and a v2 prompt follow-up (depends on #90)
- Merged: no: it is built on PR #90 and carries its commit d4a75f056 (cases 006-010 for the five dropped triage tasks), which was not merged, so merging #107 would bring those cases in; its harness work is only measured on these dropped tasks. The PR also adds harnesses/data-query and harnesses/data-query-v2 (pi variants with an MCP server query_server.py, one exact-count query tool over CSV, JSONL or text files), the model qwen/qwen3.7-flash in benchmark/run.py and benchmark/config.yaml, and reports/vtn6/
- What changed: no task change beyond PR #90: it carries #90's cases 006-010 for this task, identical to #90
- Review points it touches: none beyond PR #90's
- Your update:
