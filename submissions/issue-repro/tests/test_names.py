"""SWE-bench test names as test ids."""

from __future__ import annotations

from plugin.tools_dev.names import map_names

DJANGO = '''from django.test import SimpleTestCase


class FunctionTests(SimpleTestCase):
    def test_zero(self):
        pass

    def test_described(self):
        """Zero values format without a sign.

        More words."""
'''


def test_django_forms() -> None:
    files = {"tests/template_tests/filter_tests/test_floatformat.py": DJANGO}
    mapped, missing = map_names(
        "django/django",
        [
            "test_zero (template_tests.filter_tests.test_floatformat.FunctionTests)",
            "test_zero (template_tests.filter_tests.test_floatformat.FunctionTests.test_zero)",
            "Zero values format without a sign.",
            "test_gone (template_tests.filter_tests.test_floatformat.FunctionTests)",
        ],
        files,
    )
    path = "tests/template_tests/filter_tests/test_floatformat.py::FunctionTests::"
    assert mapped == {
        "test_zero (template_tests.filter_tests.test_floatformat.FunctionTests)": path + "test_zero",
        "test_zero (template_tests.filter_tests.test_floatformat.FunctionTests.test_zero)": path + "test_zero",
        "Zero values format without a sign.": path + "test_described",
    }
    assert missing == ["test_gone (template_tests.filter_tests.test_floatformat.FunctionTests)"]


def test_sympy_and_pytest_forms() -> None:
    sympy = {"sympy/core/tests/test_numbers.py": "def test_issue_24543():\n    pass\n"}
    assert map_names("sympy/sympy", ["test_issue_24543", "test_missing"], sympy) == ({"test_issue_24543": "sympy/core/tests/test_numbers.py::test_issue_24543"}, ["test_missing"])
    flask = {"tests/test_blueprints.py": "import pytest\n\n\n@pytest.mark.parametrize('x', [1])\ndef test_names(x):\n    pass\n"}
    mapped, missing = map_names("pallets/flask", ["tests/test_blueprints.py::test_names[1]", "tests/test_other.py::test_x"], flask)
    assert mapped == {"tests/test_blueprints.py::test_names[1]": "tests/test_blueprints.py::test_names[1]"} and missing == ["tests/test_other.py::test_x"]
