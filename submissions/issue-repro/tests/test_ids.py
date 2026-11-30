"""How a member names an instance, and what is said when it is not offered: the same in the tools and the verifier."""

from __future__ import annotations

from pathlib import Path

import pytest

from plugin import ids
from plugin.common import glob_regex as plugin_glob
from verifier import checks
from verifier import ids as verifier_ids

ROOT = Path(__file__).resolve().parents[1]
OFFERED = {"django__django-16485": {}, "pallets__flask-5014": {}}
REJECTED = {"astropy__astropy-12907": "its repository builds C extensions, which these environments do not compile"}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("django__django-16485", "django__django-16485"),
        ("  Django__Django-16485 ", "django__django-16485"),
        ("https://github.com/django/django/pull/16485", "django__django-16485"),
        ("github.com/django/django/pull/16485/files", "django__django-16485"),
        ("https://www.github.com/Django/Django/pull/016485?x=1", "django__django-16485"),
        ("django/django#16485", "django__django-16485"),
        ("https://github.com/django/django/pull/16485.diff", "django__django-16485"),
        ("https://github.com/django/django/pull/16485.patch", "django__django-16485"),
        ("HTTPS://GITHUB.COM/django/django/pull/16485", "django__django-16485"),
        ("https://github.com/django/django/pull/16485.diffs", None),
        ("pytest-dev/pytest#10356", "pytest-dev__pytest-10356"),
        ("sphinx-doc__sphinx-11445", "sphinx-doc__sphinx-11445"),
        ("", None),
        ("16485", None),
        ("https://github.com/django/django/issues/16485", None),
        ("django django 16485", None),
        ("x" * 400, None),
    ],
)
def test_canonical_forms(text: str, expected: str | None) -> None:
    assert ids.canonical(text) == expected
    assert verifier_ids.canonical(text) == expected


def test_problems_say_why_and_suggest() -> None:
    assert ids.problem("django/django#16485", OFFERED, REJECTED) is None
    assert "not offered: its repository builds C extensions" in ids.problem("astropy__astropy-12907", OFFERED, REJECTED)
    near = ids.problem("django__django-16486", OFFERED, REJECTED)
    assert "not a SWE-bench Verified issue this plugin offers" in near and "closest offered: django__django-16485" in near
    assert "is not an instance id" in ids.problem("the floatformat bug", OFFERED, REJECTED)


def test_the_two_copies_are_identical() -> None:
    assert (ROOT / "src" / "plugin" / "ids.py").read_bytes() == (ROOT / "verifier" / "ids.py").read_bytes()


@pytest.mark.parametrize(
    ("path", "glob", "matches"),
    [
        ("testing/python/metafunc.py", "testing/python/*.py", True),
        ("testing/python/deep/x.py", "testing/python/*.py", False),
        ("tests/checkers/unittest_base.py", "tests/**/unittest_*.py", True),
        ("tests/unittest_lint.py", "tests/**/unittest_*.py", True),
        ("src/unittest_x.py", "tests/**/unittest_*.py", False),
        ("tests/a.py", "tests/?.py", True),
    ],
)
def test_globs_agree(path: str, glob: str, matches: bool) -> None:
    import re

    assert bool(re.fullmatch(plugin_glob(glob), path)) is matches
    assert checks.matches_glob(path, (glob,)) is matches
    assert plugin_glob(glob) == checks.glob_regex(glob)
