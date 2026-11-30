"""The gold transform: SWE-bench's upstream test rewritten as additions only."""

from __future__ import annotations

import ast

import pytest

from plugin.pyast import collect_test_ids, preserved
from plugin.tools_dev.gold import GoldError, build, make

BASE = '''import pytest

from calc import add


@pytest.fixture
def two():
    return 2


def test_add_zero():
    assert add(2, 0) == 2


class TestAdd:
    def setup_method(self):
        self.base = 1

    def test_one(self):
        assert add(self.base, 0) == 1
'''


def final(base: str, made) -> str:
    return base + made.content if made.mode == "append" else made.content


def check_additions(base: str, made) -> ast.Module:
    tree = ast.parse(final(base, made))
    assert preserved(ast.parse(base).body, tree.body)
    return tree


def never(_statement: str) -> bool:
    return False


def test_a_new_module_level_test_is_copied_as_it_is() -> None:
    patched = BASE + "\n\ndef test_add_sums(two):\n    assert add(two, 3) == 5\n"
    made = make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::test_add_sums"], never)
    check_additions(BASE, made)
    assert made.mode == "append" and made.tests == ["tests/test_calc.py::test_add_sums"]
    assert "def test_add_sums(two):" in made.content and "def two" not in made.content  # the fixture is the base's


def test_a_modified_test_is_copied_under_a_new_name() -> None:
    patched = BASE.replace("assert add(2, 0) == 2", "assert add(2, 0) == 2\n    assert add(2, 3) == 5")
    made = make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::test_add_zero"], never)
    check_additions(BASE, made)
    assert made.tests == ["tests/test_calc.py::test_add_zero_repro"] and "assert add(2, 3) == 5" in made.content


def test_a_method_of_an_existing_class_goes_into_a_repro_class() -> None:
    patched = BASE + "\n    def test_two(self):\n        assert add(self.base, 1) == 2\n"
    made = make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::TestAdd::test_two"], never)
    tree = check_additions(BASE, made)
    assert made.tests == ["tests/test_calc.py::TestAddRepro::test_two"]
    repro = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "TestAddRepro")
    assert [member.name for member in repro.body] == ["setup_method", "test_two"]  # its other tests stay behind


def test_an_added_import_moves_into_the_test_body() -> None:
    patched = BASE.replace("from calc import add", "from calc import add\nfrom calc import subtract") + "\n\ndef test_subtract():\n    assert subtract(3, 1) == 2\n"
    made = make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::test_subtract"], never)
    tree = check_additions(BASE, made)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "test_subtract")
    assert isinstance(function.body[0], ast.ImportFrom) and function.body[0].module == "calc"


def test_an_import_needed_outside_a_body_must_import_on_the_buggy_code() -> None:
    patched = BASE.replace("import pytest", "import pytest\nfrom calc import marker") + "\n\n@marker\ndef test_marked():\n    assert True\n"
    with pytest.raises(GoldError, match="needed outside a test body"):
        make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::test_marked"], never)
    made = make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::test_marked"], lambda statement: True)
    assert made.content.lstrip().startswith("from calc import marker")


def test_added_helpers_and_fixtures_come_along() -> None:
    patched = BASE + "\n\nLIMIT = 10\n\n\n@pytest.fixture\ndef three():\n    return 3\n\n\ndef test_limit(three):\n    assert add(three, LIMIT) == 13\n"
    made = make("tests/test_calc.py", BASE, patched, ["tests/test_calc.py::test_limit"], never)
    check_additions(BASE, made)
    assert "LIMIT = 10" in made.content and "def three" in made.content


def test_a_new_module_keeps_only_the_chosen_tests() -> None:
    patched = "from calc import add\n\n\ndef test_a():\n    assert add(1, 1) == 2\n\n\ndef test_b():\n    assert add(1, 2) == 3\n"
    made = make("tests/test_new.py", None, patched, ["tests/test_new.py::test_b"], never)
    assert made.mode == "create" and made.tests == ["tests/test_new.py::test_b"]
    assert "def test_a" not in made.content and "from calc import add" not in made.content.split("def test_b")[0]


def test_refusals() -> None:
    changed_helper = BASE.replace("return 2", "return 20") + "\n\ndef test_x(two):\n    assert two == 20\n"
    with pytest.raises(GoldError, match="changes the existing helper two"):
        make("tests/test_calc.py", BASE, changed_helper, ["tests/test_calc.py::test_x"], never)
    nested = BASE + "\n\nclass TestOuter:\n    class TestInner:\n        def test_deep(self):\n            assert True\n"
    with pytest.raises(GoldError, match="nested deeper"):
        make("tests/test_calc.py", BASE, nested, ["tests/test_calc.py::TestOuter::TestInner::test_deep"], never)


def test_build_picks_the_shortest_tests_of_one_module() -> None:
    patched = BASE + "".join(f"\n\ndef test_extra_{index}():\n" + "    assert True\n" * (index + 1) for index in range(5))
    made = build({"tests/test_calc.py": BASE}, {"tests/test_calc.py": patched}, [f"tests/test_calc.py::test_extra_{index}" for index in range(5)], never)
    assert made.tests == ["tests/test_calc.py::test_extra_0", "tests/test_calc.py::test_extra_1", "tests/test_calc.py::test_extra_2"]
    assert collect_test_ids("tests/test_calc.py", final(BASE, made)) >= set(made.tests)
