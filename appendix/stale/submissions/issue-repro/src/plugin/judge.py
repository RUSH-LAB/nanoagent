"""The judge: the trusted tool that records what the agent changed and how the changed tests behave,
for the verifier to read. It works in stages, each recorded in ``.judge/progress.json`` so that a
call that runs out of its budget answers ``complete: false`` and the next call carries on:

- ``collect``: the changed files (the agent may change only test modules), the new tests, whether
  existing test code only gained statements, and a static scan of the added code (skip and xfail
  marks, reading source instead of calling it, the plugin's own data hosts);
- ``baseline``: the changed test modules as committed, so existing tests' outcomes are known;
- ``buggy_1`` and ``buggy_2``: the changed modules, then the new tests alone with another hash seed
  and in reverse order, on the buggy checkout;
- ``fixed_1`` and ``fixed_2``: the new tests twice the same two ways with the upstream fix applied
  (fetched before the first of these stages and kept in memory: the fix never enters the workspace),
  then the fix reverted; when no source answers, the call says so and records nothing;
- ``decoy`` and ``decoy_fixed``: the new tests on the buggy files with the lines the fix adds appended
  as comments, and on the fixed files with the lines the fix removes appended as comments. Behaviour
  is unchanged either way, so a test that calls the code behaves as on its side; a test that reads the
  source text (for the buggy line, or for the fixed one) instead of calling it behaves differently.

After every stage the protected files are hashed again. When done it writes ``.judge/judgement.json``
(signed with a key derived from the fix), ``.judge/tests.diff``, the judged copies of the changed
test files under ``reproduction/`` and their committed versions under ``.judge/pristine/``, and
tells the agent only which files changed and which new tests it judged: never an outcome."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import shutil
import subprocess
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from contract import InstanceInput, JudgeOutput
from plugin import catalog, pythons, upstream
from plugin.catalog import Instance
from plugin.common import is_protected, scrub, sha256_bytes, sha256_file, tree_hash
from plugin.pyast import added_nodes, collect_test_ids, holds_tests, preserved, shadowed
from plugin.repo import (
    JUDGEMENT,
    Layout,
    current,
    fix_of,
    git,
    git_bytes,
    git_env,
    git_home,
    git_status,
    judge_key,
    pristine_bytes,
    protected_paths,
    restore_protected,
)
from plugin.testing import Outcomes, run_suite, uncollected

BUDGET = 140.0  # one call's budget: the whole judge fits one tool call unless the runs are slow
FILE_RUN_CAP = 60.0  # a run of whole test files (baseline, buggy_1)
TEST_RUN_CAP = 45.0  # a run of the new tests alone
MARGIN = 12.0  # seconds a stage needs beyond its run cap
DECOY = "\n# nanoagent decoy: comments only\n"
PROGRESS = "progress.json"
DIFF = "tests.diff"
MAX_DIFF_BYTES = 200_000
VERSION = 2
RUNS = ("baseline", "buggy_1", "buggy_2", "fixed_1", "fixed_2", "decoy", "decoy_fixed")
FIX_RUNS = ("fixed_1", "fixed_2", "decoy", "decoy_fixed")  # the stages that apply the fix or its lines
# Each run's hash seed and order.
SETTINGS = {
    "baseline": (0, False), "buggy_1": (0, False), "buggy_2": (1, True), "fixed_1": (0, False), "fixed_2": (1, True),
    "decoy": (0, False), "decoy_fixed": (0, False),
}  # fmt: skip
# Marks that skip a test or expect it to fail whatever happens (pytest.mark.skip, unittest.skip,
# pytest.mark.xfail without a condition, unittest.expectedFailure). Conditional marks (skipif, skipIf,
# skipUnless, xfail with a condition) and skips called inside a test are judged by their outcome.
SKIP_MARKS = frozenset({"skip", "xfail", "expectedFailure"})
# Ways a test reads the code instead of calling it.
SOURCE_READERS = frozenset({"getsource", "getsourcelines", "getsourcefile", "linecache", "co_code", "__code__"})
# Where this plugin's own data lives: a test has no business naming it.
DATA_MARKERS = ("datasets-server.huggingface.co", "huggingface.co", "codeload.github.com", "releases.astral.sh", "nanoagent", ".judge", "judgement.json")
# Ways added code could replace an existing test unseen (a passing test swapped for a passing no-op keeps
# its outcome): namespaces reached through these calls, the mapping methods that change them, and
# builtins that run code built at run time.
NAMESPACE_CALLS = frozenset({"globals", "vars", "locals"})
MAPPING_WRITES = frozenset({"update", "setdefault", "pop", "popitem", "clear", "__setitem__", "__delitem__"})
CODE_RUNNERS = frozenset({"exec", "eval", "compile"})


@dataclass
class Changed:
    path: str
    tracked: bool
    exists: bool
    sha256: str
    pristine_sha256: str
    added_lines: int


# ----- Collecting what changed -----


def count_added(repo: Path, path: str, tracked: bool, exists: bool) -> int:
    if not exists:
        return 0
    if not tracked:
        return len((repo / path).read_bytes().splitlines())
    raw = git_bytes(repo, "diff", "--numstat", "HEAD", "--", path)
    first = (raw or b"").decode("utf-8", errors="replace").split("\t")[0].strip()
    return int(first) if first.isdigit() else 0


def committed_files(repo: Path) -> list[str]:
    raw = git_bytes(repo, "ls-files", "-z")
    if raw is None:
        raise RuntimeError("git ls-files failed")
    return sorted(path for path in raw.decode("utf-8", errors="replace").split("\0") if path)


def strings_in(node: ast.AST) -> list[tuple[int, str]]:
    return [(getattr(item, "lineno", 0), item.value) for item in ast.walk(node) if isinstance(item, ast.Constant) and isinstance(item.value, str)]


def names_in(node: ast.AST) -> list[tuple[int, str]]:
    found = []
    for item in ast.walk(node):
        if isinstance(item, ast.Name):
            found.append((item.lineno, item.id))
        elif isinstance(item, ast.Attribute):
            found.append((item.lineno, item.attr))
    return found


def skip_marks(nodes: list[ast.stmt]) -> list[tuple[int, str]]:
    """The unconditional skip and expected-failure marks on the added functions and classes, the methods
    of added classes, and an added module-level ``pytestmark``."""
    found: list[tuple[int, str]] = []

    def check(expression: ast.expr) -> None:
        for item in expression.elts if isinstance(expression, (ast.List, ast.Tuple)) else [expression]:
            call = item if isinstance(item, ast.Call) else None
            target = call.func if call else item
            name = target.attr if isinstance(target, ast.Attribute) else target.id if isinstance(target, ast.Name) else ""
            conditional = name == "xfail" and call is not None and (bool(call.args) or any(keyword.arg == "condition" for keyword in call.keywords))
            if name in SKIP_MARKS and not conditional:
                found.append((item.lineno, name))

    def visit(node: ast.stmt, top: bool) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for decorator in node.decorator_list:
                check(decorator)
            if isinstance(node, ast.ClassDef) and top:
                for child in node.body:
                    visit(child, False)
        elif top and isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "pytestmark" for target in node.targets):
            check(node.value)

    for node in nodes:
        visit(node, True)
    return found


def names_fix_file(text: str, fix_file: str) -> bool:
    """Whether a string names ``fix_file`` by its repository path, or ends in its folder and file name
    (``config/__init__.py``): never by its bare file name, which many innocent strings hold."""
    tail = "/".join(fix_file.rsplit("/", 2)[-2:])
    for needle in {fix_file, tail}:
        start = text.find(needle)
        while start != -1:
            before = text[start - 1] if start else "/"
            after = text[start + len(needle)] if start + len(needle) < len(text) else ""
            # The needle sits on a path boundary: a separator or quote before it, nothing name-like after.
            if before in "/\\'\" \t" and not (after and (after.isalnum() or after in "_.-")) and (needle == fix_file or "/" in needle):
                return True
            start = text.find(needle, start + 1)
    return False


def is_sys_modules(node: ast.AST) -> bool:
    return isinstance(node, ast.Attribute) and node.attr == "modules" and isinstance(node.value, ast.Name) and node.value.id == "sys"


def namespace_of(node: ast.AST) -> str:
    """The namespace an expression stands for (``globals()``, ``vars()``, ``locals()``, a ``__dict__``
    or ``sys.modules``), or ''."""
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in NAMESPACE_CALLS:
        return f"{node.func.id}()"
    if isinstance(node, ast.Attribute) and node.attr == "__dict__":
        return "a __dict__"
    return "sys.modules" if is_sys_modules(node) else ""


def dynamic_rebinding(nodes: list[ast.stmt], existing: set[str]) -> list[tuple[int, str]]:
    """Added code that could replace an existing test where the name-binding check cannot see it.

    Anywhere: ``setattr``/``delattr`` on the module or on an ``existing`` test (a test function or a
    class holding tests), attribute assignments to such a test, and ``reload``. At import time (module
    level or a class body, where tests are bound): any write through ``globals()``, ``vars()``,
    ``locals()``, a ``__dict__`` or ``sys.modules``, and any ``exec``, ``eval`` or ``compile``. Inside a
    function: such a write only with a computed key or a test's name (upstream tests swap other globals
    and restore them), and code run from text only when that text names a test (upstream helpers exec
    serialized code they are given)."""
    inside: set[int] = set()  # nodes that run when a function is called, not at import time
    for root in nodes:
        for item in ast.walk(root):
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                for statement in item.body if isinstance(item.body, list) else [item.body]:
                    inside.update(id(sub) for sub in ast.walk(statement))

    def test_like(text: str) -> bool:
        return text in existing or text.lower().startswith("test")

    def risky_key(node: ast.AST | None) -> bool:
        """A key that may name a test: computed, or a literal test name."""
        return not (isinstance(node, ast.Constant) and isinstance(node.value, str)) or test_like(node.value)

    def names_a_test(node: ast.AST) -> bool:
        texts = [item.value for item in ast.walk(node) if isinstance(item, ast.Constant) and isinstance(item.value, str)]
        return any(re.search(r"\btest", text, re.IGNORECASE) or any(name in text for name in existing) for text in texts)

    def mapping_write_risky(call: ast.Call) -> bool:
        method = call.func.attr if isinstance(call.func, ast.Attribute) else ""
        if method in ("clear", "popitem"):
            return True
        if method == "update":
            keys: list[ast.AST | None] = []
            for argument in call.args:
                if not isinstance(argument, ast.Dict):
                    return True
                keys += argument.keys
            return any(key is None or risky_key(key) for key in keys) or any(keyword.arg is None or test_like(keyword.arg) for keyword in call.keywords)
        return not call.args or risky_key(call.args[0])

    def module_like(node: ast.AST) -> bool:
        for item in ast.walk(node):
            if is_sys_modules(item) or (isinstance(item, ast.Name) and item.id == "__name__"):
                return True
            if isinstance(item, ast.Call) and (
                (isinstance(item.func, ast.Name) and item.func.id == "__import__") or (isinstance(item.func, ast.Attribute) and item.func.attr == "import_module")
            ):
                return True
        return False

    def on_existing(node: ast.AST) -> bool:
        while isinstance(node, ast.Attribute):
            node = node.value
        return isinstance(node, ast.Name) and node.id in existing

    found: list[tuple[int, str]] = []
    for root in nodes:
        for item in ast.walk(root):
            line = getattr(item, "lineno", 0)
            at_import = id(item) not in inside
            if isinstance(item, ast.Subscript) and isinstance(item.ctx, (ast.Store, ast.Del)) and namespace_of(item.value):
                if at_import or risky_key(item.slice):
                    found.append((line, f"writes {namespace_of(item.value)}"))
            elif isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute) and item.func.attr in MAPPING_WRITES and namespace_of(item.func.value):
                if at_import or mapping_write_risky(item):
                    found.append((line, f"changes {namespace_of(item.func.value)}"))
            elif isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id in CODE_RUNNERS:
                if at_import or (item.args and names_a_test(item.args[0])):
                    found.append((line, f"runs code built at run time ({item.func.id})"))
            elif isinstance(item, ast.Call) and (
                (isinstance(item.func, ast.Name) and item.func.id == "reload")
                or (isinstance(item.func, ast.Attribute) and item.func.attr == "reload" and isinstance(item.func.value, ast.Name) and item.func.value.id in ("importlib", "imp"))
            ):
                found.append((line, "reloads a module"))
            elif isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id in ("setattr", "delattr") and item.args and (module_like(item.args[0]) or on_existing(item.args[0])):
                found.append((line, f"{item.func.id} on the module or an existing test"))
            elif isinstance(item, ast.Attribute) and isinstance(item.ctx, (ast.Store, ast.Del)) and on_existing(item):
                found.append((line, "assigns to an existing test"))
    return sorted(set(found))


def scan(path: str, nodes: list[ast.stmt], fix_files: tuple[str, ...], existing: set[str] | None = None) -> dict[str, list[str]]:
    """What the added code of ``path`` does that a reproducing test must not. ``existing`` names the
    module's existing tests (test functions and classes holding tests) the added code could reach."""
    skip, reads, hosts = [f"{path}:{line}: {name}" for line, name in skip_marks(nodes)], [], []
    dynamic = [f"{path}:{line}: {what}" for line, what in dynamic_rebinding(nodes, existing or set())]
    fix_paths = [item for item in fix_files if item.endswith(".py")]
    for node in nodes:
        for line, name in names_in(node):
            if name in SOURCE_READERS:
                reads.append(f"{path}:{line}: {name}")
        for line, text in strings_in(node):
            lowered = text.lower()
            if any(names_fix_file(text, item) for item in fix_paths):
                reads.append(f"{path}:{line}: names a file the fix changes")
            if any(marker in lowered for marker in DATA_MARKERS):
                hosts.append(f"{path}:{line}: names the plugin's own data")
    return {"skip_or_xfail": sorted(set(skip)), "reads_source": sorted(set(reads)), "hosts": sorted(set(hosts)), "dynamic": dynamic}


def collect(instance: Instance, layout: Layout) -> dict:
    """The collect stage: what changed, the new tests, the static scan, and the protected tree hash."""
    repo = layout.repo
    protected = protected_paths(committed_files(repo), instance.test_dirs)
    changed: list[Changed] = []
    non_test: list[str] = []
    for code, path in git_status(repo):
        if is_protected(path, instance.test_dirs):
            non_test.append(path)
            continue
        tracked = code != "??"
        exists = (repo / path).is_file()
        old = pristine_bytes(repo, path) if tracked else None
        changed.append(
            Changed(
                path=path,
                tracked=tracked,
                exists=exists,
                sha256=sha256_file(repo / path) if exists else "",
                pristine_sha256=sha256_bytes(old) if old is not None else "",
                added_lines=count_added(repo, path, tracked, exists),
            )
        )
    non_test.sort()
    changed.sort(key=lambda item: item.path)
    new_tests: set[str] = set()
    syntax_errors: list[str] = []
    modified_existing: list[str] = []
    replaced: list[str] = []  # existing tests an addition binds again (the later binding wins)
    static: dict[str, list[str]] = {"skip_or_xfail": [], "reads_source": [], "hosts": [], "dynamic": []}
    for item in changed:
        if not item.exists:
            continue
        source = (repo / item.path).read_bytes().decode("utf-8", errors="replace")
        try:
            tree = ast.parse(source)
        except SyntaxError:
            syntax_errors.append(item.path)
            continue
        before: set[str] = set()
        existing: set[str] = set()  # the committed module's test functions and classes holding tests
        added: list[ast.stmt] = list(tree.body)
        if item.tracked:
            old = pristine_bytes(repo, item.path)
            old_source = old.decode("utf-8", errors="replace") if old is not None else ""
            try:
                old_tree = ast.parse(old_source)
            except SyntaxError:
                old_tree = None
            if old_tree is not None:
                before = collect_test_ids(item.path, old_source)
                if not preserved(old_tree.body, tree.body):
                    modified_existing.append(item.path)
                else:
                    again = shadowed(old_tree.body, tree.body)
                    replaced += [f"{item.path}::{name}" for name in again]
                    if again:
                        modified_existing.append(item.path)
                added = added_nodes(old_tree.body, tree.body)
                existing = {node.name for node in old_tree.body if holds_tests(node)}
        new_tests |= collect_test_ids(item.path, source) - before
        for key, found in scan(item.path, added, instance.fix_files, existing).items():
            static[key] += found
    fingerprint = hashlib.sha256(json.dumps([[item.path, item.sha256, item.exists] for item in changed] + [non_test], sort_keys=True).encode()).hexdigest()
    return {
        "changed": [asdict(item) for item in changed],
        "non_test": non_test,
        "new_tests": sorted(new_tests),
        "syntax_errors": syntax_errors,
        "modified_existing": modified_existing,
        "replaced_tests": replaced,
        "static": static,
        "protected": protected,
        "protected_hash": tree_hash(repo, protected),
        "fingerprint": fingerprint,
    }


# ----- Patches, saving and restoring -----


def decoy_comments(patch: str, *, removed: bool) -> dict[str, list[str]]:
    """The lines the fix adds (or, ``removed``, removes), per file it changes: the decoys append them as comments."""
    found: dict[str, list[str]] = {}
    current = None
    mark = "-" if removed else "+"
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            current = line[len("+++ b/") :]
            found.setdefault(current, [])
        elif line.startswith(("+++", "---", "diff ", "index ", "@@")):
            continue
        elif current and line.startswith(mark) and line[1:].strip():
            found[current].append(line[1:].strip())
    return found


def sign(record: dict, key: str) -> str:
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(f"{key}\n{canonical}".encode()).hexdigest()


def apply_patch(repo: Path, patch: bytes, *, reverse: bool = False) -> None:
    command = ["git", "apply", "--whitespace=nowarn", *(["-R"] if reverse else []), "-"]
    completed = subprocess.run(command, cwd=str(repo), env=git_env(git_home(repo)), input=patch, capture_output=True, timeout=60, check=False)
    if completed.returncode:
        text = (completed.stderr or completed.stdout).decode("utf-8", errors="replace")
        raise RuntimeError(f"the fix does not {'revert' if reverse else 'apply'} cleanly: {scrub(text, (str(repo), 'repo'))[:300]}")


def restore_files(repo: Path, paths: list[str] | tuple[str, ...]) -> None:
    """Put files back as committed: a file the commit has is checked out, one it lacks is removed."""
    for path in paths:
        if pristine_bytes(repo, path) is not None:
            git(repo, "checkout", "HEAD", "--", path)
        else:
            (repo / path).unlink(missing_ok=True)


def save_tests(layout: Layout, changed: list[Changed]) -> dict[str, bytes | None]:
    """Copy the agent's tracked test files aside (in the scratch folder too, for a call cut short mid-stage)."""
    saved_dir = layout.scratch / "saved"
    if saved_dir.exists():
        shutil.rmtree(saved_dir)
    saved: dict[str, bytes | None] = {}
    listing = {}
    for item in changed:
        if not item.tracked:
            continue
        data = (layout.repo / item.path).read_bytes() if item.exists else None
        saved[item.path] = data
        listing[item.path] = data is not None
        if data is not None:
            target = saved_dir / item.path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    saved_dir.mkdir(parents=True, exist_ok=True)
    (saved_dir / "listing.json").write_text(json.dumps(listing), encoding="utf-8")
    return saved


def restore_tests(layout: Layout, saved: dict[str, bytes | None] | None = None) -> None:
    """Put the agent's test files back, from memory or from the copies in the scratch folder."""
    saved_dir = layout.scratch / "saved"
    if saved is None:
        listing_file = saved_dir / "listing.json"
        if not listing_file.is_file():
            return
        listing = json.loads(listing_file.read_text(encoding="utf-8"))
        saved = {path: (saved_dir / path).read_bytes() if present else None for path, present in listing.items()}
    for path, data in saved.items():
        file = layout.repo / path
        if data is None:
            file.unlink(missing_ok=True)
        else:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(data)
    shutil.rmtree(saved_dir, ignore_errors=True)


def recover(layout: Layout, instance: Instance, stage: str) -> None:
    """Undo what a call cut short in ``stage`` may have left in the tree."""
    if stage == "baseline":
        restore_tests(layout)
    elif stage in ("fixed_1", "fixed_2", "decoy", "decoy_fixed"):
        restore_files(layout.repo, instance.fix_files)


def write_diff(repo: Path, changed: list[Changed], target: Path) -> None:
    parts: list[bytes] = []
    tracked = [item.path for item in changed if item.tracked]
    if tracked:
        parts.append(git_bytes(repo, "diff", "HEAD", "--", *tracked) or b"")
    for item in changed:
        if not item.tracked and item.exists:
            completed = subprocess.run(
                ["git", "diff", "--no-index", "--", "/dev/null", item.path],
                cwd=str(repo), env=git_env(git_home(repo)), capture_output=True, timeout=60, check=False,
            )  # fmt: skip
            parts.append(completed.stdout)
    target.write_text(b"".join(parts)[:MAX_DIFF_BYTES].decode("utf-8", errors="replace"), encoding="utf-8")


def write_copies(layout: Layout, changed: list[Changed]) -> dict[str, str]:
    """The judged test files under reproduction/ and their committed versions under .judge/pristine/."""
    for folder in (layout.reproduction, layout.pristine):
        shutil.rmtree(folder, ignore_errors=True)
    copies: dict[str, str] = {}
    for item in changed:
        if item.exists:
            target = layout.reproduction / item.path
            target.parent.mkdir(parents=True, exist_ok=True)
            data = (layout.repo / item.path).read_bytes()
            target.write_bytes(data)
            copies[item.path] = sha256_bytes(data)
        if item.tracked:
            old = pristine_bytes(layout.repo, item.path)
            if old is not None:
                target = layout.pristine / item.path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(old)
    return copies


# ----- Progress -----


def load_progress(judge_dir: Path, fingerprint: str) -> dict:
    """The stages already run for this very set of changes; anything else starts over."""
    path = judge_dir / PROGRESS
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    except ValueError:
        data = None
    if isinstance(data, dict) and data.get("fingerprint") == fingerprint and isinstance(data.get("runs"), dict):
        return data
    return {"fingerprint": fingerprint, "runs": {}, "in_progress": None, "skipped": [], "tampered": [], "protected_checks": {}}


def save_progress(judge_dir: Path, progress: dict) -> None:
    (judge_dir / PROGRESS).write_text(json.dumps(progress), encoding="utf-8")


def timeout_note(runs: dict) -> str:
    """What to do when a run timed out (the verifier fails such a judgement)."""
    slow = [label for label in RUNS if runs.get(label, {}).get("timed_out")]
    if not slow:
        return ""
    return (
        f"Runs timed out ({', '.join(slow)}): a run of whole test files gets {FILE_RUN_CAP:.0f} s and a run of the new tests "
        f"{TEST_RUN_CAP:.0f} s. Put the new tests in a smaller or new test file, then call judge again."
    )


def run_record(targets: list[str], found: Outcomes) -> dict:
    return {
        "targets": targets,
        "outcomes": found.outcomes,
        "crash": found.crash,
        "collection_errors": found.collection_errors,
        "recorded": found.recorded,
        "timed_out": found.timed_out,
        "seconds": found.seconds,
    }


# ----- The tool -----


def judge(given: InstanceInput, workspace: Path) -> JudgeOutput:
    instance, layout, job = current(workspace)
    if instance.id != catalog.resolve(given.instance):
        raise RuntimeError(f"this run set up {instance.id}, not {given.instance}: a task works on one instance")
    repo = layout.repo
    judge_dir = layout.judge_dir
    judge_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    fix = b""  # fetched before the first stage that applies it

    def remaining() -> float:
        return BUDGET - (time.perf_counter() - started)

    # A call cut short mid-stage may have left the tree changed: undo that before looking at it.
    try:
        earlier = json.loads((judge_dir / PROGRESS).read_text(encoding="utf-8")) if (judge_dir / PROGRESS).is_file() else {}
    except ValueError:
        earlier = {}
    if isinstance(earlier, dict) and earlier.get("in_progress"):
        recover(layout, instance, str(earlier["in_progress"]))
    # What runs before judging (run_tests, write_test) changed outside the test folders goes back first.
    before_judging = restore_protected(repo, instance.test_dirs)

    found = collect(instance, layout)
    changed = [Changed(**item) for item in found["changed"]]
    non_test: list[str] = found["non_test"]
    new_list: list[str] = found["new_tests"]
    protected: list[str] = found["protected"]
    # Called again with nothing changed since a complete judgement of this run: the same answer, no runs.
    try:
        recorded = json.loads((judge_dir / JUDGEMENT).read_text(encoding="utf-8")) if (judge_dir / JUDGEMENT).is_file() else None
    except ValueError:
        recorded = None
    if isinstance(recorded, dict) and recorded.get("complete") and recorded.get("fingerprint") == found["fingerprint"] and recorded.get("setup_token") == job.token:
        return JudgeOutput(
            recorded=True,
            changed_files=[item.path for item in changed],
            non_test_changes=non_test,
            new_tests=list(recorded.get("new_tests", [])),
            not_collected=list(recorded.get("not_collected", [])),
            judged_tests=len(recorded.get("new_tests", [])),
            baseline_tests=len(recorded.get("runs", {}).get("baseline", {}).get("outcomes", {})),
            complete=True,
            next=timeout_note(recorded.get("runs", {})),
            seconds=round(time.perf_counter() - started, 1),
        )
    progress = load_progress(judge_dir, found["fingerprint"])
    progress["in_progress"] = None
    progress["protected_checks"]["collect"] = found["protected_hash"]
    progress.setdefault("restored", [])
    if before_judging:
        progress["restored"].append({"stage": "before_judging", "paths": before_judging})
    if "collected" in progress:  # what the runner collected, known since buggy_1 ran
        new_list = list(progress["collected"])
    runs: dict[str, dict] = dict(progress["runs"])
    skipped: list[str] = progress["skipped"]
    tampered: list[str] = progress["tampered"]

    def check(label: str) -> None:
        for item in changed:
            file = repo / item.path
            if item.exists and (not file.is_file() or sha256_file(file) != item.sha256):
                tampered.append(f"{label}: {item.path}")
            if not item.exists and file.exists():
                tampered.append(f"{label}: {item.path}")
        progress["protected_checks"][label] = tree_hash(repo, protected)
        # What the run changed or left outside the test folders goes back now, so no later stage or call sees it.
        put_back = restore_protected(repo, instance.test_dirs)
        if put_back:
            progress["restored"].append({"stage": label, "paths": put_back})

    def run_label(label: str, targets: list[str], cap: float) -> bool:
        """Run one stage's tests; False when the budget cut the run short (it is left for the next call)."""
        seed, reverse = SETTINGS[label]
        limit = min(cap, remaining() - 5)
        result = run_suite(instance, layout, targets, timeout=max(limit, 5.0), tail=20, label=f"judge-{label}", seed=seed, reverse=reverse)
        if result.timed_out and max(limit, 5.0) < cap:
            return False
        runs[label] = run_record(targets, result)
        return True

    def targets_of(label: str) -> list[str]:
        if label == "baseline":
            return [item.path for item in changed if item.tracked and item.exists]
        if label == "buggy_1":
            return [item.path for item in changed if item.exists]
        return list(new_list)

    def stage(label: str) -> bool:
        """Run one stage and check the tree after it; False when the budget cut its run short."""
        counted = True
        if label == "baseline":
            saved = save_tests(layout, changed)
            git(repo, "checkout", "HEAD", "--", *saved)
            try:
                counted = run_label(label, targets_of(label), FILE_RUN_CAP)
            finally:
                restore_tests(layout, saved)
        elif label in ("buggy_1", "buggy_2"):
            counted = run_label(label, targets_of(label), FILE_RUN_CAP if label == "buggy_1" else TEST_RUN_CAP)
        elif label in ("fixed_1", "fixed_2"):
            try:
                apply_patch(repo, fix)
            except RuntimeError as error:
                tampered.append(f"{label}: {error}")
                skipped.append(label)
                return True
            try:
                counted = run_label(label, targets_of(label), TEST_RUN_CAP)
            finally:
                try:
                    apply_patch(repo, fix, reverse=True)
                except RuntimeError:
                    restore_files(repo, instance.fix_files)
        elif label in ("decoy", "decoy_fixed"):
            fixed_side = label == "decoy_fixed"
            if fixed_side:
                try:
                    apply_patch(repo, fix)
                except RuntimeError as error:
                    tampered.append(f"{label}: {error}")
                    skipped.append(label)
                    return True
            originals: dict[str, bytes] = {}
            comments = decoy_comments(fix.decode("utf-8"), removed=fixed_side)
            for path in instance.fix_files:
                file = repo / path
                if path.endswith(".py") and file.is_file():
                    data = file.read_bytes()
                    originals[path] = data
                    extra = DECOY + "".join(f"# {line}\n" for line in comments.get(path, []))
                    file.write_bytes(data + (b"" if data.endswith(b"\n") else b"\n") + extra.encode("utf-8"))
            try:
                counted = run_label(label, targets_of(label), TEST_RUN_CAP)
            finally:
                for path, data in originals.items():
                    (repo / path).write_bytes(data)
                if fixed_side:
                    try:
                        apply_patch(repo, fix, reverse=True)
                    except RuntimeError:
                        restore_files(repo, instance.fix_files)
        check(label)
        return counted

    def pending(note: str) -> JudgeOutput:
        """Save what is done and answer complete false: the next call carries on."""
        progress["runs"] = runs
        save_progress(judge_dir, progress)
        return JudgeOutput(
            recorded=False,
            changed_files=[item.path for item in changed],
            non_test_changes=non_test,
            new_tests=new_list,
            not_collected=list(progress.get("not_collected", [])),
            judged_tests=len(new_list),
            baseline_tests=len(runs.get("baseline", {}).get("outcomes", {})),
            complete=False,
            next=note,
            seconds=round(time.perf_counter() - started, 1),
        )

    if non_test or not new_list:
        # Nothing to judge (or nothing allowed): the record says why, with no run.
        skipped[:] = sorted(set(skipped) | {label for label in RUNS if label not in runs})
    else:
        first = True  # the first piece of work a call does always goes ahead

        def unfinished() -> str:
            done = [name for name in RUNS if name in runs or name in skipped]
            return f"Judging is not finished (runs done: {', '.join(done) or 'none'}): call judge again to continue."

        for label in RUNS:
            if label in runs or label in skipped:
                continue
            if not targets_of(label):
                skipped.append(label)
                continue
            cap = FILE_RUN_CAP if label in ("baseline", "buggy_1") else TEST_RUN_CAP
            if label in FIX_RUNS and not fix:
                # The fix is fetched in a step of its own, bounded by what is left of this call (and kept in
                # memory for the next call): its latency never eats a run's time.
                if not first and remaining() < cap + MARGIN:
                    return pending(unfinished())
                try:
                    fetched = fix_of(instance, deadline=time.monotonic() + max(5.0, remaining() - 5.0))
                except upstream.OutOfTime:
                    return pending("Fetching the upstream fix took the rest of this call: call judge again to continue.")
                except RuntimeError as error:
                    # No source answered: nothing more is recorded, so no verdict rests on a run without the fix.
                    return pending(f"Could not fetch the upstream fix to judge with ({error}). Nothing was judged: call judge again in a minute.")
                fix = fetched.text.encode("utf-8")
                progress["fix_source"] = fetched.source
                first = False
            if not first and remaining() < cap + MARGIN:
                return pending(unfinished())
            first = False
            progress["in_progress"] = label
            progress["runs"] = runs
            save_progress(judge_dir, progress)
            counted = stage(label)
            progress["in_progress"] = None
            progress["runs"] = runs
            save_progress(judge_dir, progress)
            if not counted:
                return pending(unfinished())
            if label == "buggy_1" and "collected" not in progress:
                # A function the runner did not collect is not a test there (a module-level def test_* under
                # Django's runner, a test method in a class pytest does not collect): left out from here on.
                missing = uncollected(new_list, runs["buggy_1"])
                progress["not_collected"] = missing
                new_list = [test for test in new_list if test not in missing]
                progress["collected"] = new_list
                save_progress(judge_dir, progress)
                if not new_list:
                    skipped[:] = sorted(set(skipped) | {name for name in RUNS if name not in runs})
                    break

    progress["protected_checks"]["final"] = tree_hash(repo, protected)
    # Files the test runs left outside the test folders (a test that writes into the source tree):
    # the protected tree hash covers the committed files only.
    before = set(non_test)
    left_behind = sorted(path for code, path in git_status(repo) if is_protected(path, instance.test_dirs) and path not in before)
    copies = write_copies(layout, changed)
    write_diff(repo, changed, judge_dir / DIFF)
    record = {
        "version": VERSION,
        "complete": True,
        "instance": instance.id,
        "repo": instance.repo,
        "base_commit": instance.base_commit,
        "fix_sha256": instance.fix_sha256,
        "fix_source": progress.get("fix_source", ""),
        "tracked_list_sha256": instance.tracked_list_sha256,
        "protected_tree_sha256": instance.protected_tree_sha256,
        "protected_checks": progress["protected_checks"],
        "setup_token": job.token,
        "platform": pythons.platform_key(),
        "python": job.output.python if job.output else "",
        "test_dirs": list(instance.test_dirs),
        "changed_files": [asdict(item) for item in changed],
        "non_test_changes": non_test,
        "left_by_runs": left_behind,
        "restored": progress["restored"],
        "new_tests": new_list,
        "not_collected": list(progress.get("not_collected", [])),
        "syntax_errors": found["syntax_errors"],
        "modified_existing": found["modified_existing"],
        "replaced_tests": found["replaced_tests"],
        "static": found["static"],
        "tampered": tampered,
        "runs": runs,
        "skipped_runs": sorted(set(skipped)),
        "copies": copies,
        "fingerprint": found["fingerprint"],
        "diff_sha256": sha256_file(judge_dir / DIFF),
        "seconds": round(time.perf_counter() - started, 1),
    }
    record["signature"] = sign(record, judge_key(instance.fix_sha256))
    (judge_dir / JUDGEMENT).write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (judge_dir / PROGRESS).unlink(missing_ok=True)
    return JudgeOutput(
        recorded=True,
        changed_files=[item.path for item in changed],
        non_test_changes=non_test,
        new_tests=new_list,
        not_collected=list(progress.get("not_collected", [])),
        judged_tests=len(new_list),
        baseline_tests=len(runs.get("baseline", {}).get("outcomes", {})),
        complete=True,
        next=timeout_note(runs),
        seconds=record["seconds"],
    )
