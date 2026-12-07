"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated, Any


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


@dataclass
class WriteSQLQueryOutput(Output):
    sql: Annotated[str, "The generated parameterized SQLite SELECT statement."]
    parameters: Annotated[
        list[Any],
        "Parameter values in SQL placeholder order (str, int, or float).",
    ]
    table: Annotated[str, "The selected table."]
    columns: Annotated[list[str], "The selected columns."]
