---
name: order-jobs
description: Put the jobs of a GitHub Actions workflow in an order that runs each job after the jobs it needs, or find that their needs form a cycle.
---

# Order a workflow's jobs

A GitHub Actions workflow lives in `.github/workflows/<name>.yml`. Its `jobs:` map holds one entry per job, keyed by the job's id. A job's `needs:` names the jobs that must finish before it starts, either as one id (`needs: build`) or as a list (`needs: [build, test]`, or one id per line under `needs:`). A job without `needs:` needs nothing.

## The rules

- Work only on the workflow the person asks about. Each workflow file is its own graph: a job's `needs` refers to jobs of the same file, even when another workflow has jobs with the same ids.
- Every entry under `jobs:` is a job, including one that calls a reusable workflow with `uses:` instead of having `steps:`, and a job no other job needs and that needs nothing. Nothing else (steps, matrix entries, environments, `if:` conditions) changes the graph: a job with an `if:` is still in the order.
- If the needs can be ordered, list every job exactly once, each after all the jobs it needs. Any such order is right. The order the jobs are written in the file is not an order by itself: a job often needs one written below it.
- If the needs loop back on themselves (a job needing itself through any chain of needs), no order exists: GitHub rejects the workflow, and the answer is a cycle.
- Write job ids exactly as the file does.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own. When an order exists, the lines are `Status: ordered` and then `Order: <job ids>`, the ids separated by `, `. When the needs form a cycle, the only line is `Status: cycle`. For example:

```
<answer>
Status: ordered
Order: lint, test, build
</answer>
```
