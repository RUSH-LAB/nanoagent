# [ ] zl166-balanced-batch-planner

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, job scheduling

Difficulty: Medium
  - Reason: The best split must be found by trying combinations, since giving the biggest job to the least-loaded person often ends a few minutes worse; any split reaching the smallest possible heaviest load is right, and fewer jobs than people has no answer

Skill summary: Someone splits a set of jobs among a fixed number of people or machines (exam questions among graders, audiobook chapters between narrators, clips among render machines), each job going whole to one of them and everyone getting at least one, so that whoever has the most work finishes as early as possible; for example, four graders sharing seven questions of 35, 20, 50, 25, 40, 15 and 30 minutes can each finish within 55 minutes (Q1 and Q2, Q3, Q4 and Q7, Q5 and Q6), and four students cannot split three presentation sections so that everyone presents

Background (non-technical general description): Teams often need to split a set of jobs, such as tests, tasks or chapters of different lengths, across a fixed number of workers or time slots so that the busiest one finishes as early as possible. This is a classic scheduling and load-balancing problem. A project planner or engineer would use it to share work fairly

## [ ] Task prompt

- Example: Our CI has 3 parallel runners and I want to shard the integration suites so the pipeline finishes as early as possible. Last week's run times in minutes: test_auth 14, test_billing 22, test_search 9, test_api 17, test_ui 11, test_export 6, test_sync 19, test_admin 8, test_reports 13. A suite can't be split across runners. How should I group them?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who splits jobs, chapters or questions among workers can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any weighted items and any number of batches
- Reasonable: Yes
  - Reason: People share work among machines or people and want everyone done as soon as possible
- Why this specific skill: It tells the agent to search exactly instead of using a quick rule, which can end above the best split
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the split is valid and its heaviest batch is the least possible. The expected value comes from an exhaustive search in batches.py over the items in the prompt, and any optimal split passes, as the skill says. The Batch and Heaviest lines are in the skill, and No split for fewer items than batches
- Too vague, what it would miss: Not too vague; it needs every item exactly once, exactly the right number of batches and the exact least Heaviest, reported correctly
- Corner cases: None found; ties between equal optimal splits are accepted, and case 005 needs exactly the single line No split

Feedback from human on verifiers:

TBA
