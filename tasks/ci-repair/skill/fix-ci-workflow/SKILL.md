---
name: fix-ci-workflow
description: Repair a GitHub Actions workflow after a CI failure using the repository's contribution guide, package locations and failed run log.
---

# Repair a repository's CI workflow

Use the checkout's `CONTRIBUTING.md` for the required CI events, runner, pinned
actions and package checks. Use the checked-in package manifests to locate the
packages by their project names. The failed run log shows what went wrong in
the current workflow.

Every job starts with the pinned checkout action and then the pinned uv
setup action. Each job runs the listed install command before its checks.
All its commands run from the package directory, using a job default or
the working directory on each command step. At the checkout root, an omitted
working directory is fine. A path with a leading `./` or a trailing slash also
works. Each job serves one package. You can group a package's checks in one
job or split them across jobs. Each requested check must run exactly once.

## Output format

Edit `.github/workflows/ci.yml` in place and preserve the other supplied
files. The YAML can have a workflow name and must set root permissions to
`contents: read`. It must run on exactly the listed events without filters.
Use one event string, an event list, or an event mapping with an empty body
for each event. Jobs may use any valid job IDs and optional display names.
Every job must declare the runner from the guide and contain only the two
pinned action steps, the listed install command and at least one listed
check. Use the commands from the guide as written, with ordinary whitespace
between words. Use separate command steps with optional display names.
The workflow can put its working directory in the job's default run
settings or in a command step. Conditional steps, ignored failures,
command chaining, extra permissions and other workflow options are outside
the repository's CI policy.
