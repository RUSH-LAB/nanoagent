"""SWE-bench test names as this plugin's test ids (``path::Class::name[param]``).

- pytest-style repositories already name tests by node id;
- sympy names a test function alone: it is looked up in the test files;
- Django names ``test_x (module.Class)`` or, from Python 3.11, ``test_x (module.Class.test_x)``,
  and a test with a docstring by the docstring's first line, which is looked up in the test files."""

from __future__ import annotations

import ast
import re

from plugin.pyast import collect_test_ids

DJANGO = re.compile(r"^(\w+) \(([\w.]+)\)$")


def base_id(test: str) -> str:
    """A test id without its parameters: ``a.py::f[1]`` -> ``a.py::f``."""
    return test.split("[", 1)[0]


def docstring_ids(files: dict[str, str]) -> dict[str, list[str]]:
    """Each test method's docstring first line (as Django's runner prints it) -> the test ids carrying it."""
    found: dict[str, list[str]] = {}
    for path, source in files.items():
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue

        def visit(body, prefix, path=path):
            for node in body:
                if isinstance(node, ast.ClassDef):
                    visit(node.body, [*prefix, node.name], path)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                    doc = ast.get_docstring(node)
                    if doc:
                        line = doc.strip().split("\n")[0].strip()
                        found.setdefault(line, []).append("::".join([path, *prefix, node.name]))

        visit(tree.body, [])
    return found


def map_names(repo: str, names: list[str], files: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    """``{name: test id}`` for the names found in ``files`` (path -> source), and the names not found."""
    ids = {path: collect_test_ids(path, source) for path, source in files.items()}
    every = {test for found in ids.values() for test in found}
    mapped: dict[str, str] = {}
    missing: list[str] = []
    docstrings = docstring_ids(files) if repo == "django/django" else {}
    for name in names:
        test = None
        if repo == "django/django":
            match = DJANGO.fullmatch(name)
            if match:
                method, dotted = match.groups()
                parts = dotted.split(".")
                if parts[-1] == method and len(parts) > 2:
                    parts = parts[:-1]
                candidate = "tests/" + "/".join(parts[:-1]) + f".py::{parts[-1]}::{method}"
                test = candidate if candidate in every else None
            elif len(docstrings.get(name, [])) == 1:
                test = docstrings[name][0]
        elif repo == "sympy/sympy":
            found = sorted(test for test in every if test.rsplit("::", 1)[-1] == name)
            test = found[0] if len(found) == 1 else None
        elif "::" in name and base_id(name) in every:
            test = name
        if test is None:
            missing.append(name)
        else:
            mapped[name] = test
    return mapped, missing
