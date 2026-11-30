"""write_test: the one tool that changes the repository, held to the test-file rules."""

from pathlib import PurePosixPath

from .checks import PROTECTED_BASENAMES, path_problem, result
from .runs import summary_problem

MAX_BYTES = 64 * 1024


def verify_input(value):
    # The instance's own test globs are not known here: the path's safety and the protected names are,
    # and the tool and the task's verdict hold the rest.
    path = value.path.strip().strip("/")
    problem = path_problem(path)
    if problem:
        return result(False, problem)
    if not path.endswith(".py") or PurePosixPath(path).name in PROTECTED_BASENAMES:
        return result(False, "only test modules (.py, never conftest.py, __init__.py or configuration) may be written")
    if "\0" in value.content:
        return result(False, "content may not hold a NUL byte")
    if len(value.content.encode("utf-8")) > MAX_BYTES:
        return result(False, "content is over 64 KB")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    path = input_value.path.strip().strip("/")
    if output_value.path != path:
        return result(False, "the output names another path")
    if output_value.bytes < len(input_value.content.encode("utf-8")) or output_value.bytes < 1:
        return result(False, "the file is smaller than the content written")
    if any(not test.startswith(path + "::") for test in output_value.tests):
        return result(False, "a listed test is not in the written file")
    if input_value.run != (output_value.run is not None):
        return result(False, "a run is returned exactly when one was asked for")
    if not set(output_value.not_collected) <= set(output_value.tests) or (output_value.not_collected and output_value.run is None):
        return result(False, "not_collected lists some of the new tests, and only after a run")
    if output_value.run is not None:
        problem = summary_problem(output_value.run, 30)
        if problem:
            return result(False, problem)
    return result(True, "the test file is written", tests=len(output_value.tests))
