"""Compute and verify the workflow policy from the original checkout."""

import re
import tomllib
from pathlib import Path, PurePosixPath

import yaml

FIXTURES = Path(__file__).resolve().parents[1] / "use-cases" / "files"
WORKFLOW = ".github/workflows/ci.yml"


class WorkflowLoader(yaml.SafeLoader):
    """Parse GitHub's string key 'on' and reject duplicate YAML keys."""

    yaml_implicit_resolvers = {
        initial: [(tag, pattern) for tag, pattern in rules if tag != "tag:yaml.org,2002:bool"]
        for initial, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in result:
                raise ValueError(f"Duplicate YAML key {key!r}")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


WorkflowLoader.add_implicit_resolver(
    "tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$", re.I), list("tTfF")
)


def policy(case):
    original = FIXTURES / case
    guide = (original / "CONTRIBUTING.md").read_text()
    events = re.search(r"^CI events: (.*)\.$", guide, re.M)[1]
    runner = re.search(r"^Runner: `([^`]+)`\.$", guide, re.M)[1]
    checkout, setup = re.findall(r"^Pinned [^:]+: `([^`]+)`\.$", guide, re.M)
    packages = {}
    for manifest in original.rglob("pyproject.toml"):
        package = tomllib.loads(manifest.read_text())["project"]["name"]
        packages[package] = manifest.parent.relative_to(original).as_posix()

    installs, checks = {}, {}
    for package, kind, command in re.findall(r"^\| `([^`]+)` \| (Install|Test|Lint|Build) \| `([^`]+)` \|$", guide, re.M):
        directory = packages[package]
        if kind == "Install":
            installs[directory] = command
        else:
            checks.setdefault(directory, []).append(command)
    return re.findall(r"`([^`]+)`", events), runner, [checkout, setup], installs, checks


def answer(case):
    events, runner, actions, installs, checks = policy(case)
    jobs = {
        f"checks-{index}": {
            "runs-on": runner,
            "defaults": {"run": {"working-directory": directory}},
            "steps": [{"uses": action} for action in actions] + [{"run": cmd} for cmd in [installs[directory], *commands]],
        }
        for index, (directory, commands) in enumerate(sorted(checks.items()), 1)
    }
    workflow = {"name": "CI checks", "on": events, "permissions": {"contents": "read"}, "jobs": jobs}
    return {WORKFLOW: yaml.safe_dump(workflow, sort_keys=False)}


def mapping(value, permitted, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a mapping")
    if extra := value.keys() - permitted:
        raise ValueError(f"{label} has unsupported keys {sorted(extra, key=str)!r}")
    return value


def check_workflow(text, case):
    expected_events, runner, actions, installs, checks = policy(case)
    workflow = mapping(yaml.load(text, Loader=WorkflowLoader), {"name", "on", "permissions", "jobs"}, "Workflow")
    if "name" in workflow and not isinstance(workflow["name"], str):
        raise ValueError("Workflow name must be text")
    events = workflow.get("on")
    if isinstance(events, str):
        events = [events]
    elif isinstance(events, dict):
        if any(value is not None and value != {} for value in events.values()):
            raise ValueError(f"Workflow event filters are not allowed: {events!r}")
        events = list(events)
    if not isinstance(events, list) or not all(isinstance(event, str) for event in events) or sorted(events) != sorted(expected_events):
        raise ValueError(f"Workflow has events {events!r}; expected {sorted(expected_events)!r}")
    if workflow.get("permissions") != {"contents": "read"}:
        raise ValueError(f"Workflow permissions are {workflow.get('permissions')!r}; expected contents: read")

    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        raise ValueError("Workflow must define at least one job")

    remaining = {(directory, command) for directory, commands in checks.items() for command in commands}
    for name, job in jobs.items():
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", name):
            raise ValueError(f"Invalid job ID {name!r}")
        label = f"Job {name}"
        mapping(job, {"name", "runs-on", "defaults", "steps"}, label)
        if "name" in job and not isinstance(job["name"], str):
            raise ValueError(f"{label} name must be text")
        if job.get("runs-on") != runner:
            raise ValueError(f"{label} runs on {job.get('runs-on')!r}; expected {runner!r}")
        default = mapping(job.get("defaults", {}), {"run"}, f"{label} defaults")
        default_run = mapping(default.get("run", {}), {"working-directory"}, f"{label} run defaults")
        steps = job.get("steps")
        if not isinstance(steps, list) or len(steps) < 4:
            raise ValueError(f"{label} needs the two setup actions, install and a check")
        for index, step in enumerate(steps, 1):
            fields = {"name", "uses"} if index <= 2 else {"name", "run", "working-directory"}
            mapping(step, fields, f"{label} step {index}")
            if "name" in step and not isinstance(step["name"], str):
                raise ValueError(f"{label} step {index} name must be text")
        for step, action in zip(steps[:2], actions):
            if step.get("uses") != action:
                raise ValueError(f"{label} uses {step.get('uses')!r}; expected {action!r}")

        directory = None
        for index, step in enumerate(steps[2:], 3):
            cwd = step.get("working-directory", default_run.get("working-directory", "."))
            if not isinstance(cwd, str) or not cwd or ".." in PurePosixPath(cwd).parts:
                raise ValueError(f"{label} has invalid working directory {cwd!r}")
            normalized = PurePosixPath(cwd).as_posix()
            if index == 3:
                directory = normalized
            if normalized != directory or normalized not in installs:
                raise ValueError(f"{label} step {index} has unexpected working directory {cwd!r}")
            run = step.get("run")
            if not isinstance(run, str) or len(run.strip().splitlines()) != 1:
                raise ValueError(f"{label} step {index} must have one command, found {run!r}")
            command = re.sub(r"[ \t]+", " ", run.strip(" \t\n"))
            if index == 3:
                if command != installs[normalized]:
                    raise ValueError(f"{label} install is {run!r}; expected {installs[normalized]!r}")
            elif (normalized, command) not in remaining:
                raise ValueError(f"{label} has unexpected or repeated check {run!r} in {cwd!r}")
            else:
                remaining.remove((normalized, command))
    if remaining:
        raise ValueError(f"Missing required checks: {sorted(remaining)!r}")


def check_answer(run, case):
    workspace = (Path(run) / "workspace").resolve()
    original = FIXTURES / case
    try:
        for path in original.rglob("*"):
            rel = path.relative_to(original)
            if not path.is_file() or rel.as_posix() == WORKFLOW:
                continue
            candidate = workspace / rel
            if (
                candidate.resolve() != candidate
                or not candidate.is_file()
                or candidate.stat().st_size != path.stat().st_size
                or candidate.read_bytes() != path.read_bytes()
            ):
                return {"correct": False, "reason": f"Preserve the supplied file {rel}"}
        candidate = workspace / WORKFLOW
        if candidate.resolve() != candidate or not candidate.is_file():
            raise ValueError(f"Missing regular file {WORKFLOW}")
        if candidate.stat().st_size > 64_000:
            raise ValueError(f"{WORKFLOW} exceeds 64 KB")
        check_workflow(candidate.read_text(), case)
    except (OSError, RecursionError, TypeError, ValueError, yaml.YAMLError) as error:
        return {"correct": False, "reason": str(error)}
    return {"correct": True, "reason": "Workflow runs the required pinned checks in the checkout's package directories."}
