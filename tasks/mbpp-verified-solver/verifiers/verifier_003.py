"""Use case 003 of mbpp-verified-solver: MBPP task 33, decimal_To_Binary in conversions.py."""

from tests import asserts, check_module, module

TESTS = asserts("003", "test_conversions.py")
# One right module: MBPP's reference solution.
EXPECTED = {module("003", "test_conversions.py"): 'def decimal_To_Binary(N): \n    B_Number = 0\n    cnt = 0\n    while (N != 0): \n        rem = N % 2\n        c = pow(10,cnt)  \n        B_Number += rem*c  \n        N //= 2 \n        cnt += 1\n    return B_Number\n'}


def check(run):
    return check_module(run, EXPECTED, TESTS)
