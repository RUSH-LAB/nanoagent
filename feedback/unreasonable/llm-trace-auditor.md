# [ ] llm-trace-auditor

**Decision: Drop. Summarizing an AI app's recorded run (time, calls, failures, cost, slowest step) is a developer job that the tracing tools themselves already show on screen, and adding up numbers and walking a tree of steps is a general coding exercise any model can do without the skill**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, LLM observability

Skill summary: It audits the recorded run of an LLM application, working out its total time, model calls, failures, token use and cost, the slowest call and the longest chain of dependent steps

Background (non-technical general description): Applications built on large language models, such as chains and agents built with LangChain-style frameworks, are often monitored with tracing tools that record each step of a request as a tree of runs. Developers and operators review these traces to see where time, money and failures come from

## [ ] Task prompt

- Example: Our code-explainer agent had one really slow request this morning, trace export attached. Can you audit it for me? Latency, LLM calls, failures, tokens, cost, the slowest call, the critical path and how deep the tree goes. It runs on Qwen2.5-Coder-1.5B-Instruct, which our provider bills at 50 cents per million input tokens and $1.50 per million output tokens.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads one tracer's runs.json export (run ids, parent ids, run types, token counts, ISO times) and defines its own critical path and failed-run rules
    - Why bundle: Anyone running an LLM application can use it, and it can work together with cost and monitoring skills
- Unique and specific to the task prompt: No
  - Reason: It works for any trace export in this format and any prices
- Reasonable: No
  - Reason: The tracing tools already show these numbers, and only AI app developers would ask
- Why this specific skill: The critical path follows the child that ends last, failed runs include chains, and the cost is rounded to 6 decimals; these are the skill's own definitions
- Could other common skills do it: No
  - Reason: The export fields and these definitions exist only in the skill, and a general approach would take the longest child as the critical path

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks all eleven values the prompts ask for. The expected lines come from audit() in runs.py run on the case's runs.json with the prices typed from the prompt. The eleven lines and their format are in the skill's Output format, but the cost is accepted within 0.0000005 and any digits, not exactly 6 decimals
- Too vague, what it would miss: Not too vague; all eleven lines are compared exactly (the cost within half a millionth of a dollar)
- Corner cases: Cost: 0.0013684 passes though the skill says exactly 6 decimals. Times are read with datetime.fromisoformat, which needs Python 3.11 or later for the Z suffix, and case 4 (every call fails, the root ends in error) is covered by the skill's rule that chains count as failed

Feedback from human on verifiers:

TBA
