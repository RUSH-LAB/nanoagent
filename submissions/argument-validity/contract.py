"""Propositional arguments and independently checkable models/refutations."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    EVALUATE_ARGUMENT = "evaluate_argument"


class Task(Enum):
    ARGUMENT_VALIDITY = "argument-validity"


class Validity(Enum):
    VALID = "valid"
    INVALID = "invalid"


@dataclass
class Proposition(Output):
    name: Annotated[str, "Unique case-sensitive identifier, e.g. P or HasPermission; no logical keywords"]
    meaning: Annotated[str, "The single proposition this identifier represents; preserve the user's meaning"]


@dataclass
class Statement(Output):
    text: Annotated[str, "Original premise or conclusion, for checking the chat's interpretation"]
    formula: Annotated[
        str,
        "Formula using declared identifiers, parentheses, not, and, xor, or, ->, <->, TRUE, FALSE. "
        "Precedence: not > and > xor > or > -> > <->. Implication associates right. "
        "Use parentheses to make intended scope explicit; never invent an unstated premise.",
    ]


@dataclass
class ArgumentInput(Output):
    propositions: Annotated[list[Proposition], "0 to 256 distinct atomic propositions with their meanings"]
    premises: Annotated[list[Statement], "0 to 512 assumed premises; include every stated assumption, no extras"]
    conclusion: Statement


@dataclass
class TruthValue(Output):
    proposition: str
    value: bool


@dataclass
class ArgumentOutput(Output):
    argument: Annotated[ArgumentInput, "The interpreted premises, conclusion, and proposition legend"]
    validity: Annotated[Validity, "valid exactly when every model of the premises satisfies the conclusion"]
    premises_consistent: Annotated[bool, "False means no truth assignment can satisfy all premises together"]
    counterexample: Annotated[
        list[TruthValue], "For invalid arguments, one complete assignment making all premises true and conclusion false"
    ]
    consistency_witness: Annotated[list[TruthValue], "A complete model of the premises, or [] if inconsistent"]
    validity_certificate: Annotated[
        list[int],
        "For valid arguments: prefix refutation tree for premises AND NOT conclusion. 0 is a unit-conflict leaf; "
        "positive i splits proposition i (1-based legend position), false subtree then true subtree. Otherwise [].",
    ]
    inconsistency_certificate: Annotated[
        list[int], "Same proof format for inconsistent premises; otherwise []. Independently checked without an LLM."
    ]


TOOLS = {Tool.EVALUATE_ARGUMENT: (ArgumentInput, ArgumentOutput)}
TASKS = {Task.ARGUMENT_VALIDITY: (ArgumentInput, ArgumentOutput)}
