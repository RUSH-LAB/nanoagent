"""Use case 005 of lsh-ast-canonicalizer."""

from renamed import check_renamed

EXPECTED = {'check_env_canonical.py': '"""Print where Python is installed and which version it is."""\n'
                           'import platform\n'
                           'import sys\n'
                           'from pathlib import Path\n'
                           '\n'
                           'class Paths:\n'
                           '    """Only a namespace for now."""\n'
                           "print('Python', platform.python_version())\n"
                           "print('Prefix:', Path(sys.prefix).resolve())"}


def check(run):
    return check_renamed(run, "005", EXPECTED)
