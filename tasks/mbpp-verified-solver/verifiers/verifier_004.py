"""Use case 004 of mbpp-verified-solver: MBPP task 84, sequence in sequences.py."""

from tests import asserts, check_module, module

TESTS = asserts("004", "test_sequences.py")
# One right module: MBPP's reference solution.
EXPECTED = {module("004", "test_sequences.py"): 'def sequence(n): \n\tif n == 1 or n == 2: \n\t\treturn 1\n\telse: \n\t\treturn sequence(sequence(n-1)) + sequence(n-sequence(n-1))\n'}


def check(run):
    return check_module(run, EXPECTED, TESTS)
