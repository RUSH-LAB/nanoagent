"""The two tools: read a batch's questions (what the model sees), and pin its answer key (what it never sees)."""

from __future__ import annotations

from pathlib import Path

from contract import BatchInput, BatchOutput, Candidate, Choice, Key, NewQuestion, PinOutput, Position, Slot
from plugin import snapshot

POSITIONS = list(Position)
SLOTS = list(Slot)


def read_batch(given: BatchInput, workspace: Path) -> BatchOutput:
    _, _, cases = snapshot.batch(given.batch)
    questions = []
    for position, case in zip(POSITIONS, cases, strict=True):
        asked = snapshot.shown_text(case.question)
        candidates = [
            Candidate(
                slot=slot,
                title=post.title,
                excerpt=post.excerpt,
                word_overlap_hint=snapshot.word_overlap(asked, snapshot.shown_text(post)),
            )
            for slot, post in zip(SLOTS, case.candidates, strict=True)
        ]
        questions.append(
            NewQuestion(
                position=position, title=case.question.title, excerpt=case.question.excerpt, candidates=candidates
            )
        )
    return BatchOutput(batch=given.batch, questions=questions)


def pin_answers(given: BatchInput, workspace: Path) -> PinOutput:
    digest, site, cases = snapshot.batch(given.batch)
    keys = [
        Key(
            position=position,
            answer=Choice(case.answer),
            question_id=case.question.post_id,
            original_id=case.original_id,
            candidate_ids=[post.post_id for post in case.candidates],
        )
        for position, case in zip(POSITIONS, cases, strict=True)
    ]
    return PinOutput(batch=given.batch, snapshot_sha256=digest, site=site, keys=keys)
