"""Use case 002 of mbpp-verified-solver: MBPP task 68, is_Monotonic in checks.py."""

from tests import asserts, check_module, module

TESTS = asserts("002", "test_checks.py")
# One right module: MBPP's reference solution.
EXPECTED = {module("002", "test_checks.py"): 'def is_Monotonic(A): \n    return (all(A[i] <= A[i + 1] for i in range(len(A) - 1)) or\n            all(A[i] >= A[i + 1] for i in range(len(A) - 1)))\n'}


def check(run):
    return check_module(run, EXPECTED, TESTS)
