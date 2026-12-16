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
