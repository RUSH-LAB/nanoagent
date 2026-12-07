"""Use case 001 of mbpp-verified-solver: MBPP task 11, remove_Occ in text_tools.py."""

from tests import asserts, check_module, module

TESTS = asserts("001", "test_text_tools.py")
# One right module: MBPP's reference solution.
EXPECTED = {module("001", "test_text_tools.py"): 'def remove_Occ(s,ch): \n    for i in range(len(s)): \n        if (s[i] == ch): \n            s = s[0 : i] + s[i + 1:] \n            break\n    for i in range(len(s) - 1,-1,-1):  \n        if (s[i] == ch): \n            s = s[0 : i] + s[i + 1:] \n            break\n    return s\n'}


def check(run):
    return check_module(run, EXPECTED, TESTS)
