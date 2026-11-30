"""Environment recipes: for each repository version, the CPython minor its tests run on, how tests
run, and the requirements to resolve. SWE-bench's harness specs are the starting point
(swebench/harness/constants/python.py, v4.0.4); a Python older than 3.8 is raised to 3.8, the
oldest uv still builds.

``resolve_with`` names the project's own nearest release: the lock is resolved with it (so pip-style
backtracking picks dependencies that release accepts, as SWE-bench's ``pip install -e .`` did) and
then the project itself is dropped from the lock, since the checkout provides it."""

from __future__ import annotations

# CPython minor per repository version (SWE-bench's, raised to >= 3.8).
PYTHON = {
    # Django 3.0-4.0 on 3.9, not SWE-bench's 3.6/3.8: backports.zoneinfo, PyYAML and argon2 have no
    # macOS arm64 wheels for 3.8, and 3.9 is the oldest these releases' extras install on.
    "django/django": {"1.11": "3.8", "2.2": "3.8", "3.0": "3.9", "3.1": "3.9", "3.2": "3.9", "4.0": "3.9", "4.1": "3.9", "4.2": "3.9", "5.0": "3.11"},
    "sympy/sympy": "3.9",
    "sphinx-doc/sphinx": "3.9",
    "pytest-dev/pytest": "3.9",
    "pallets/flask": {"2.3": "3.11"},
    "psf/requests": "3.9",
    "pylint-dev/pylint": "3.9",
    "pydata/xarray": "3.10",
    "mwaskom/seaborn": "3.9",
}
RUNNER = {"django/django": "django"}
IMPORT = {
    "django/django": "django", "sympy/sympy": "sympy", "sphinx-doc/sphinx": "sphinx", "pytest-dev/pytest": "pytest",
    "pallets/flask": "flask", "psf/requests": "requests", "pylint-dev/pylint": "pylint", "pydata/xarray": "xarray",
    "mwaskom/seaborn": "seaborn",
}  # fmt: skip
PATH_ENTRIES = {"pytest-dev/pytest": ["src"], "pallets/flask": ["src"]}
DIST = {
    "django/django": "Django", "sympy/sympy": "sympy", "sphinx-doc/sphinx": "Sphinx", "pallets/flask": "Flask",
    "psf/requests": "requests", "pylint-dev/pylint": "pylint", "pytest-dev/pytest": "pytest",
}  # fmt: skip
# Test modules the repository runs beyond test*.py and tests.py (its own pytest configuration).
TEST_GLOBS = {"pytest-dev/pytest": ["testing/python/*.py", "testing/*/*_test.py"], "pylint-dev/pylint": ["tests/*unittest_*.py", "tests/**/unittest_*.py"]}
PYTEST = ["pytest>=7.4,<8", "pluggy>=1.3,<2", "iniconfig", "packaging"]
DJANGO_EXTRAS = {
    "aiosmtpd", "asgiref", "argon2-cffi", "backports.zoneinfo", "bcrypt", "docutils", "geoip2", "jinja2", "numpy", "pillow",
    "pymemcache", "python-memcached", "pytz", "pyyaml", "sqlparse", "tblib", "tzdata", "black",
}  # fmt: skip
SPHINX_OLD = {"3.0", "3.1", "3.2", "3.3", "3.4", "3.5", "4.0", "4.1", "4.2", "4.3", "4.4"}
PYTEST_PINS = {
    "4.5": ["attrs==23.1.0", "more-itertools==10.1.0", "pluggy==0.11.0", "py==1.11.0", "setuptools==68.0.0", "six==1.16.0", "wcwidth==0.2.6"],
    "4.6": ["attrs==23.1.0", "more-itertools==10.1.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "six==1.16.0", "wcwidth==0.2.6"],
    "5.0": ["attrs==23.1.0", "more-itertools==10.1.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "wcwidth==0.2.6"],
    "5.1": ["attrs==23.1.0", "more-itertools==10.1.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "wcwidth==0.2.6"],
    "5.2": ["attrs==23.1.0", "more-itertools==10.1.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "wcwidth==0.2.6"],
    "5.3": ["attrs==23.1.0", "more-itertools==10.1.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "wcwidth==0.2.6"],
    "5.4": ["py==1.11.0", "packaging==23.1", "attrs==23.1.0", "more-itertools==10.1.0", "pluggy==0.13.1"],
    "6.0": ["attrs==23.1.0", "iniconfig==2.0.0", "more-itertools==10.1.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "toml==0.10.2"],
    "6.2": ["attrs==23.1.0", "iniconfig==2.0.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "toml==0.10.2"],
    "6.3": ["attrs==23.1.0", "iniconfig==2.0.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "toml==0.10.2"],
    "7.0": ["attrs==23.1.0", "iniconfig==2.0.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0"],
    "7.1": ["attrs==23.1.0", "iniconfig==2.0.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "tomli==2.0.1"],
    "7.2": ["attrs==23.1.0", "iniconfig==2.0.0", "packaging==23.1", "pluggy==0.13.1", "py==1.11.0", "tomli==2.0.1"],
}
SEABORN = [
    "contourpy==1.1.0", "cycler==0.11.0", "fonttools==4.42.1", "importlib-resources==6.0.1", "kiwisolver==1.4.5", "matplotlib==3.7.2",
    "numpy==1.25.2", "packaging==23.1", "pandas==2.0.0", "pillow==10.0.0", "pyparsing==3.0.9", "pytest>=7.4,<8", "python-dateutil==2.8.2",
    "pytz==2023.3.post1", "scipy==1.11.2", "six==1.16.0", "tzdata==2023.1", "zipp==3.16.2",
]  # fmt: skip
XARRAY = [
    "numpy==1.23.0", "packaging==23.1", "pandas==1.5.3", "pytest==7.4.0", "python-dateutil==2.8.2", "pytz==2023.3", "six==1.16.0",
    "scipy==1.11.1", "setuptools==68.0.0", "dask==2022.8.1",
]  # fmt: skip


def python_of(repo: str, version: str) -> str | None:
    found = PYTHON.get(repo)
    if isinstance(found, dict):
        return found.get(version)
    return found


def post_setup(repo: str, version: str) -> list[dict]:
    if repo == "pytest-dev/pytest":
        number = f"{version}.0.dev0"
        parts = ", ".join(repr(part) if not part.isdigit() else part for part in number.split("."))
        content = (
            "# file generated by setuptools_scm\n# don't change, don't track in version control\n"
            f"__version__ = version = {number!r}\n__version_tuple__ = version_tuple = ({parts})\n"
        )
        return [{"path": "src/_pytest/_version.py", "content": content}]
    return []


def pytest_args(repo: str, version: str) -> list[str]:
    if repo in ("pallets/flask", "pytest-dev/pytest"):
        # The projects' own configs turn every warning into an error; newer Pythons' deprecations are not the bug.
        return ["-W", "ignore::DeprecationWarning"]
    return []


def requirements(repo: str, version: str, django_extras: list[str] | None = None) -> tuple[list[str], str | None]:
    """The requirements to resolve and the project's own requirement to resolve them with (None: pins only)."""
    if repo == "django/django":
        extras = sorted(set(django_extras or []))
        return extras, f"Django~={version}.0"
    if repo == "sympy/sympy":
        return ["mpmath==1.3.0", *PYTEST], None
    if repo == "sphinx-doc/sphinx":
        extra = ["Jinja2<3.0", "markupsafe<=2.0.1"] if version in SPHINX_OLD else ["Jinja2==3.0.3"]
        if int(version.split(".")[0]) < 7:
            # SWE-bench's caps: releases of these helpers before they required Sphinx 5, and the docutils
            # of their time (Sphinx 3's metadata caps neither; docutils 0.22 dropped the roman module it imports).
            extra += [
                "sphinxcontrib-applehelp<=1.0.4", "sphinxcontrib-devhelp<=1.0.2", "sphinxcontrib-qthelp<=1.0.3",
                "sphinxcontrib-htmlhelp<=2.0.1", "sphinxcontrib-serializinghtml<=1.1.5", "alabaster<0.7.12", "docutils<0.21",
            ]
        # Its test fixtures import pkg_resources (setuptools); SWE-bench's environments had it from pip.
        return [*extra, "html5lib", "cython<3", "setuptools==68.0.0", *PYTEST], f"Sphinx~={version}.0"
    if repo == "pytest-dev/pytest":
        # SWE-bench's pins over the release's own requirements (its pip install -e . installed those too).
        pins = [pin for pin in PYTEST_PINS.get(version, PYTEST_PINS["7.2"]) if not pin.startswith("atomicwrites")]
        pins = pins if any(pin.startswith("setuptools") for pin in pins) else [*pins, "setuptools==68.0.0"]
        if tuple(int(part) for part in version.split(".")[:2]) < (6, 0):
            # Its setup.py required importlib-metadata unconditionally then; the release's metadata only below 3.8.
            pins = [*pins, "importlib-metadata>=0.12"]
        # "6.3" names the dev commits that became 7.0; there is no 6.3 release to steer with.
        return pins, "pytest~=7.0.0" if version == "6.3" else f"pytest~={version}.0"
    if repo == "pallets/flask":
        return ["Werkzeug==2.3.7", "Jinja2>=3.1.2,<3.2", "MarkupSafe>=2.1.3", "itsdangerous>=2.1.2,<3", "click>=8.1.3,<8.2", "blinker>=1.6.2", "asgiref>=3.7.2", "python-dotenv>=1.0.0", *PYTEST], None
    if repo == "psf/requests":
        # Releases before 2.16 vendor their dependencies (and some ship no wheel): pins only.
        major, minor = (int(part) for part in version.split(".")[:2])
        steer = f"requests~={version}.0" if (major, minor) >= (2, 16) else None
        return ["pytest>=7.4,<8", "pytest-httpbin", "pytest-mock", "trustme", "PySocks"], steer
    if repo == "pylint-dev/pylint":
        return ["pytest>=7.4,<8", "pytest-timeout", "typing-extensions", "setuptools"], f"pylint~={version}.0"
    if repo == "pydata/xarray":
        return XARRAY, None
    if repo == "mwaskom/seaborn":
        return SEABORN, None
    raise KeyError(repo)


def recipe(repo: str, version: str, *, django_extras: list[str] | None = None) -> dict | None:
    """The environment recipe for ``repo`` at ``version``, or None when none covers it."""
    python = python_of(repo, version)
    if python is None:
        return None
    reqs, resolve_with = requirements(repo, version, django_extras)
    return {
        "repo": repo,
        "version": version,
        "python": python,
        "runner": RUNNER.get(repo, "pytest"),
        "path_entries": PATH_ENTRIES.get(repo, ["."]),
        "post_setup": post_setup(repo, version),
        "pytest_args": pytest_args(repo, version),
        "import_check": IMPORT[repo],
        "test_globs": TEST_GLOBS.get(repo, []),
        "requirements": reqs,
        "resolve_with": resolve_with,
        "dist": DIST.get(repo, ""),
    }
