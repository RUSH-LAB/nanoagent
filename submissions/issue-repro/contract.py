"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_INSTANCE = "pin_instance"
    START_INSTANCE = "start_instance"
    LIST_FILES = "list_files"
    READ_FILE = "read_file"
    SEARCH = "search"
    WRITE_TEST = "write_test"
    RUN_TESTS = "run_tests"
    JUDGE = "judge"


class Task(Enum):
    REPRODUCE_ISSUE = "reproduce-issue"


class WriteMode(Enum):
    CREATE = "create"
    APPEND = "append"
    REPLACE = "replace"


PATH = "A path relative to the repository root"
INSTANCE = (
    "The bug report to reproduce: a SWE-bench Verified instance id such as django__django-16485, "
    "its GitHub pull request URL (https://github.com/django/django/pull/16485) or owner/repo#16485"
)


@dataclass
class InstanceInput(Output):
    instance: Annotated[str, INSTANCE]


@dataclass
class PinOutput(Output):
    instance: Annotated[str, "The instance's canonical id"]
    repo: Annotated[str, "GitHub owner/name"]
    base_commit: Annotated[str, "The buggy commit"]
    dataset_revision: Annotated[str, "The SWE-bench Verified revision the catalog was built from"]
    issue_sha256: Annotated[str, "sha256 of the bug report as the dataset serves it (bundled with the plugin)"]
    fix_sha256: Annotated[str, "sha256 of the upstream fix the judge applies"]
    fix_sources: Annotated[list[str], "Where the judge may take the fix from: dataset, and pull_request where the build proved its diff gives the same fix"]
    judge_key: Annotated[str, "Signs the judgement; derived from the fix's digest (tamper evidence: the fix is public)"]
    tracked_list_sha256: Annotated[str, "sha256 of the sorted list of the checkout's files"]
    protected_tree_sha256: Annotated[str, "Tree hash of every protected file: all files outside the test folders, and protected names inside them"]
    test_dirs: Annotated[list[str], "Folders new tests may go in"]
    fix_files: Annotated[list[str], "The files the upstream fix changes"]
    max_new_tests: int
    max_added_lines: int
    max_changed_files: int
    python: Annotated[str, "The CPython version the instance's tests run on"]
    environment: Annotated[str, "The environment recipe, <repo>-<version>"]
    fit: Annotated[str, "hosted (fits a hosted run) or local (local runner only)"]
    prior_judgement_sha256: Annotated[str, "sha256 of a judgement already in the workspace before this run, or ''"]


@dataclass
class StartOutput(Output):
    root: Annotated[str, "The task folder in the workspace: issue-repro/<instance>"]
    instance: Annotated[str, "The instance's canonical id"]
    repo: Annotated[str, "GitHub owner/name"]
    base_commit: str
    framework: Annotated[str, "pytest or django: how tests run"]
    python: Annotated[str, "The CPython version tests run on"]
    environment: Annotated[str, "The environment recipe, <repo>-<version>"]
    issue: Annotated[str, "The bug report, cut to 4000 characters (the whole report is in issue.md)"]
    test_dirs: Annotated[list[str], "Folders new tests may go in, relative to the repository root"]
    run_hint: Annotated[str, "How to name tests for run_tests and write_test"]
    top_level: Annotated[list[str], "The repository's top-level entries, at most 30"]
    definitions: Annotated[list[str], "At most 6 places (path:line: the line) defining names the report mentions"]
    related_tests: Annotated[list[str], "Existing test modules whose names match words of the report, at most 10: a place to look, nothing more"]
    related_head: Annotated[str, "The first lines of the first related test module, to see how its tests are written"]
    fit: Annotated[str, "hosted or local"]
    fit_note: Annotated[str, "Whether a hosted run has the time this instance needs, in plain words"]
    complete: Annotated[bool, "Whether set-up finished; when false, call again with the same instance to continue"]
    next: Annotated[str, "What to do when complete is false; empty otherwise"]


@dataclass
class ListFilesInput(Output):
    path: Annotated[str, "A folder relative to the repository root; '' for the root itself"]
    max_entries: Annotated[int, "Entries to return, 1 to 500"]


@dataclass
class Entry(Output):
    name: str
    kind: Annotated[str, "file or dir"]
    size: Annotated[int, "Bytes for a file, entries for a folder"]


@dataclass
class ListFilesOutput(Output):
    path: str
    entries: list[Entry]
    total: int
    truncated: bool


@dataclass
class ReadFileInput(Output):
    path: Annotated[str, PATH]
    start_line: Annotated[int, "The first line to return, from 1"]
    max_lines: Annotated[int, "Lines to return, 1 to 200"]


@dataclass
class ReadFileOutput(Output):
    path: str
    start_line: int
    end_line: int
    total_lines: int
    content: Annotated[str, "The lines start_line to end_line"]
    truncated: Annotated[bool, "Whether lines after end_line exist"]


@dataclass
class SearchInput(Output):
    pattern: Annotated[str, "A Python regular expression, matched against each line"]
    glob: Annotated[str, "Which files, e.g. *.py or tests/*.py; * also matches across folders"]
    max_hits: Annotated[int, "Hits to return, 1 to 50"]


@dataclass
class Hit(Output):
    path: str
    line: int
    text: str


@dataclass
class SearchOutput(Output):
    pattern: str
    hits: list[Hit]
    total: Annotated[int, "Hits found, up to 1000"]
    truncated: bool


@dataclass
class RunSummary(Output):
    command: str
    exit_code: int
    passed: int
    failed: int
    errors: int
    skipped: int
    failed_tests: Annotated[list[str], "Up to 20 tests that failed or errored"]
    tail: Annotated[str, "The last lines of the output"]
    seconds: float
    restored: Annotated[list[str], "Files outside the test folders the run changed or left: put back (tests may not change the code)"]


@dataclass
class WriteTestInput(Output):
    path: Annotated[str, "A test file inside a test folder: test*.py or tests.py; never conftest.py, __init__.py or configuration"]
    mode: Annotated[WriteMode, "create a new file, append to an existing file, or replace it whole"]
    content: Annotated[str, "Python source, at most 64 KB"]
    run: Annotated[bool, "Run the file's new tests on the buggy checkout right after writing"]


@dataclass
class WriteTestOutput(Output):
    path: str
    bytes: Annotated[int, "The file's size now"]
    created: bool
    tests: Annotated[list[str], "The file's new test functions, as test ids (path::Class::name)"]
    run: Annotated[RunSummary | None, "The run of those tests on the buggy checkout, when run was true"]
    not_collected: Annotated[list[str], "Of those, the ones the run did not collect, so they are not tests there (empty unless run was true)"]


@dataclass
class RunTestsInput(Output):
    tests: Annotated[list[str], "1 to 20 test files or tests, e.g. tests/test_x.py or tests/test_x.py::TestClass::test_name"]
    max_lines: Annotated[int, "Output lines to keep, 1 to 60"]


@dataclass
class RunTestsOutput(Output):
    command: str
    exit_code: int
    passed: int
    failed: int
    errors: int
    skipped: int
    failed_tests: Annotated[list[str], "Up to 20 tests that failed or errored"]
    tail: Annotated[str, "The last lines of the output"]
    seconds: float
    restored: Annotated[list[str], "Files outside the test folders the run changed or left: put back (tests may not change the code)"]


@dataclass
class JudgeOutput(Output):
    recorded: Annotated[bool, "The judgement is written"]
    changed_files: Annotated[list[str], "Every changed file in the test folders, relative to the repository root"]
    non_test_changes: Annotated[list[str], "Changed files outside the test folders; the task fails while any remain"]
    new_tests: Annotated[list[str], "The new test functions judged, as test ids: those the test runner collects"]
    not_collected: Annotated[list[str], "New test functions the test runner does not collect, so they are not judged"]
    judged_tests: Annotated[int, "How many new tests were judged"]
    baseline_tests: Annotated[int, "Existing tests re-run from the changed files"]
    complete: Annotated[bool, "Whether judging finished and the judgement is written; when false, call again to continue"]
    next: Annotated[str, "What to do when complete is false, or which runs timed out and where to move the tests; empty otherwise"]
    seconds: float


@dataclass
class ReproductionOutput(Output):
    instance: Annotated[str, "The instance id start_instance returned"]
    tests: Annotated[list[str], "Every new test, as write_test or judge listed it (path::Class::name)"]
    files: Annotated[list[str], "Every file you changed, relative to the repository root"]
    claim: Annotated[str, "20 to 600 characters: what the test asserts and how the bug makes it fail"]


TOOLS = {
    Tool.PIN_INSTANCE: (InstanceInput, PinOutput),
    Tool.START_INSTANCE: (InstanceInput, StartOutput),
    Tool.LIST_FILES: (ListFilesInput, ListFilesOutput),
    Tool.READ_FILE: (ReadFileInput, ReadFileOutput),
    Tool.SEARCH: (SearchInput, SearchOutput),
    Tool.WRITE_TEST: (WriteTestInput, WriteTestOutput),
    Tool.RUN_TESTS: (RunTestsInput, RunTestsOutput),
    Tool.JUDGE: (InstanceInput, JudgeOutput),
}
TASKS = {Task.REPRODUCE_ISSUE: (InstanceInput, ReproductionOutput)}
