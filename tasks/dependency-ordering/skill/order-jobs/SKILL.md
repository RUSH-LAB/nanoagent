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
- If the person asks only what has to finish before one job, list just the jobs that one needs, directly or through other jobs. Leave out that job itself and every job it doesn't need, such as the ones that come after it.
- If the person asks for the jobs inside the workflows this one calls (`uses: ./.github/workflows/<file>.yml`), list those jobs and no others, once for every call, each written `<calling job>/<job>`: when the jobs `app` and `site` both call a workflow with a job `scan`, they are `app/scan` and `site/scan`. The jobs of a called workflow wait for everything the calling job needs, and a job that needs the calling job waits for all of them. This holds through the jobs you leave out, too.
- If the person asks about a change that isn't merged yet, such as a pull request saved as a `.patch` file, order the workflow as it will be after the change: with the jobs it adds, without the ones it removes, and with the `needs` it changes.
- Write job ids exactly as the file does.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own. When an order exists, the lines are `Status: ordered` and then `Order: <job ids>`, the ids separated by `, ` (a called workflow's job as `<calling job>/<job>`, without spaces); when there is no job to list, that line is just `Order:`. When the needs form a cycle, the only line is `Status: cycle`. For example:

```
<answer>
Status: ordered
Order: lint, test, build
</answer>
```
