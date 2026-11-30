"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_ANSWERS = "pin_answers"
    READ_BATCH = "read_batch"


class Task(Enum):
    TRIAGE_BATCH = "triage-batch"


class Position(Enum):
    Q1 = "q1"
    Q2 = "q2"
    Q3 = "q3"
    Q4 = "q4"
    Q5 = "q5"
    Q6 = "q6"


class Slot(Enum):
    C1 = "c1"
    C2 = "c2"
    C3 = "c3"
    C4 = "c4"
    C5 = "c5"


class Choice(Enum):
    C1 = "c1"
    C2 = "c2"
    C3 = "c3"
    C4 = "c4"
    C5 = "c5"
    NONE = "none"


BATCH = "Which batch of 6 new questions to triage, from 0 to 149; every batch is fixed"
POSITION = "The new question's place in its batch, q1 to q6"
CHOICE = "The candidate (c1 to c5) that this new question duplicates, or none when no candidate does"


@dataclass
class BatchInput(Output):
    batch: Annotated[int, BATCH]


@dataclass
class Candidate(Output):
    slot: Annotated[Slot, "The candidate's place among the new question's five, c1 to c5"]
    title: Annotated[str, "The existing question's title"]
    excerpt: Annotated[str, "The start of the existing question's body as plain text, at most 400 characters"]
    word_overlap_hint: Annotated[
        float,
        "Share of distinct non-stopword words the two questions' title and excerpt have in common "
        "(Jaccard, 0 to 1, 2 decimals): a hint, not a verdict",
    ]


@dataclass
class NewQuestion(Output):
    position: Annotated[Position, POSITION]
    title: Annotated[str, "The new question's title"]
    excerpt: Annotated[str, "The start of the new question's body as plain text, at most 400 characters"]
    candidates: Annotated[list[Candidate], "Five existing questions, c1 to c5; at most one is a duplicate of it"]


@dataclass
class BatchOutput(Output):
    batch: Annotated[int, "The batch number, as asked"]
    questions: Annotated[list[NewQuestion], "The batch's 6 new questions, q1 to q6, in order"]


@dataclass
class Key(Output):
    position: Annotated[Position, POSITION]
    answer: Annotated[Choice, "The right choice: the slot holding the question's original, or none when it is left out"]
    question_id: Annotated[int, "The new question's Stack Exchange post id"]
    original_id: Annotated[int, "The post id of the question the new one was closed as a duplicate of"]
    candidate_ids: Annotated[list[int], "The post ids of the five candidates, c1 to c5"]


@dataclass
class PinOutput(Output):
    batch: Annotated[int, "The batch number, as asked"]
    snapshot_sha256: Annotated[str, "SHA-256 of the bundled snapshot file the key was read from"]
    site: Annotated[str, "The Stack Exchange site the questions come from; a post's page is https://<site>/q/<id>"]
    keys: Annotated[list[Key], "The batch's answer key, one entry per new question, q1 to q6"]


# The six choices come in three pairs: the decide runner asks each nested level in a request of its
# own, so each request weighs two new questions instead of all six, which ran past the 2,048-token
# reply limit while the model was still comparing.
@dataclass
class FirstPair(Output):
    q1: Annotated[Choice, CHOICE]
    q2: Annotated[Choice, CHOICE]


@dataclass
class SecondPair(Output):
    q3: Annotated[Choice, CHOICE]
    q4: Annotated[Choice, CHOICE]


@dataclass
class ThirdPair(Output):
    q5: Annotated[Choice, CHOICE]
    q6: Annotated[Choice, CHOICE]


@dataclass
class TriageOutput(Output):
    batch: Annotated[int, "The batch number, as given"]
    q1_q2: Annotated[FirstPair, "The choices for q1 and q2"]
    q3_q4: Annotated[SecondPair, "The choices for q3 and q4"]
    q5_q6: Annotated[ThirdPair, "The choices for q5 and q6"]


TOOLS = {
    Tool.PIN_ANSWERS: (BatchInput, PinOutput),
    Tool.READ_BATCH: (BatchInput, BatchOutput),
}
TASKS = {Task.TRIAGE_BATCH: (BatchInput, TriageOutput)}
