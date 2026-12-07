"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


@dataclass
class ReceiptInput(Output):
    seed: Annotated[
        int, "Which receipt to scan: a whole number from 0 to 999999; the same seed always scans the same receipt"
    ]
