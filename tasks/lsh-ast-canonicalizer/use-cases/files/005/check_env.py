#!/usr/bin/env python3
"""Print where Python is installed and which version it is."""
import platform
import sys
from pathlib import Path


class Paths:
    """Only a namespace for now."""


print("Python", platform.python_version())   # the version
print("Prefix:", Path(sys.prefix).resolve())
