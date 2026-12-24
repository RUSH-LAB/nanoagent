"""The instance input (every tool that takes one), pin_instance (the task's reference) and start_instance."""

from . import catalog, ids
from .checks import (
    FITS,
    ISSUE_FILE,
    JUDGE_DIR,
    READY,
    SHA256,
    TASK_DIR,
    TOKEN,
    path_problem,
    read_json,
    result,
    task_root,
)

MAX_TOP_LEVEL = 30
MAX_RELATED = 10
MAX_DEFINITIONS = 6
MAX_ISSUE = 4200


def verify_input(value):
    problem = catalog.problem(value.instance)
    if problem:
        return result(False, problem)
    return result(True, "the instance is offered", instance=ids.canonical(value.instance))


def verify_pin_output(input_value, output_value, workspace):
    instance = ids.canonical(input_value.instance)
    entry = catalog.entry(input_value.instance)
    if entry is None or output_value.instance != instance:
        return result(False, "the pin is for another instance")
    hashes = (output_value.issue_sha256, output_value.fix_sha256, output_value.judge_key, output_value.tracked_list_sha256, output_value.protected_tree_sha256)
    if not all(SHA256.fullmatch(value) for value in hashes):
        return result(False, "every hash must be a sha256")
    if output_value.prior_judgement_sha256 and not SHA256.fullmatch(output_value.prior_judgement_sha256):
        return result(False, "prior_judgement_sha256 must be a sha256 or empty")
    pinned = {
        "repo": output_value.repo, "base_commit": output_value.base_commit, "issue_sha256": output_value.issue_sha256,
        "fix_sha256": output_value.fix_sha256, "tracked_list_sha256": output_value.tracked_list_sha256,
        "protected_tree_sha256": output_value.protected_tree_sha256, "test_dirs": output_value.test_dirs,
        "fix_files": output_value.fix_files, "env": output_value.environment, "fit": output_value.fit,
    }  # fmt: skip
    differing = sorted(key for key, value in pinned.items() if entry.get(key) != value)
    if differing:
        return result(False, f"the pin differs from the catalog: {', '.join(differing)}")
    limits = entry["limits"]
    if (output_value.max_new_tests, output_value.max_added_lines, output_value.max_changed_files) != (limits["max_new_tests"], limits["max_added_lines"], limits["max_changed_files"]):
        return result(False, "the pin's limits differ from the catalog")
    if not output_value.test_dirs or any(path_problem(folder) for folder in output_value.test_dirs):
        return result(False, "test_dirs must be relative folders inside the repository")
    if output_value.fit not in FITS:
        return result(False, "fit must be hosted or local")
    if list(output_value.fix_sources) != (["dataset", "pull_request"] if entry.get("fix_fallback") else ["dataset"]):
        return result(False, "the pin's fix sources differ from the catalog")
    return result(True, "the instance is pinned", instance=instance, fit=output_value.fit)


def verify_start_output(input_value, output_value, workspace):
    instance = ids.canonical(input_value.instance)
    expected = f"{TASK_DIR}/{instance}"
    if output_value.root != expected or output_value.instance != instance:
        return result(False, f"the task folder must be {expected}")
    if output_value.framework not in ("pytest", "django"):
        return result(False, "framework must be pytest or django")
    if output_value.fit not in FITS:
        return result(False, "fit must be hosted or local")
    if not output_value.complete:
        if not output_value.next.strip():
            return result(False, "an unfinished set-up must say what to do next")
        return result(True, "set-up continues on the next call", complete=False)
    if output_value.next.strip():
        return result(False, "a finished set-up has nothing to do next")
    if len(output_value.top_level) > MAX_TOP_LEVEL or len(output_value.related_tests) > MAX_RELATED or len(output_value.definitions) > MAX_DEFINITIONS:
        return result(False, f"at most {MAX_TOP_LEVEL} top-level entries, {MAX_RELATED} related tests and {MAX_DEFINITIONS} definitions")
    if any(path_problem(path) for path in output_value.related_tests):
        return result(False, "related tests must be paths inside the repository")
    if not output_value.issue.strip() or len(output_value.issue) > MAX_ISSUE or not output_value.test_dirs:
        return result(False, "the issue text (at most 4000 characters) and the test folders must be given")
    root = task_root(workspace, instance)
    ready = read_json(root / JUDGE_DIR / READY)
    if not isinstance(ready, dict) or ready.get("instance") != instance or not TOKEN.fullmatch(str(ready.get("setup_token", ""))):
        return result(False, "set-up did not record .judge/ready.json for this instance")
    if not (root / ISSUE_FILE).is_file():
        return result(False, "set-up did not write issue.md")
    return result(True, "the instance is set up", complete=True, python=output_value.python)
