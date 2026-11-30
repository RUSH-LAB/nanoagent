from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path

import pytest
from conftest import FIXTURE_BATCHES, fixture_snapshot, gzipped

from contract import BatchInput, Choice, Position, Slot
from plugin import snapshot
from plugin.triage import pin_answers, read_batch


def test_read_batch_shows_one_whole_batch_in_order(tmp_path: Path) -> None:
    output = read_batch(BatchInput(batch=2), tmp_path)
    assert output.batch == 2
    assert [question.position for question in output.questions] == list(Position)
    for question in output.questions:
        assert [candidate.slot for candidate in question.candidates] == list(Slot)
        for candidate in question.candidates:
            expected = snapshot.word_overlap(
                question.title + " " + question.excerpt, candidate.title + " " + candidate.excerpt
            )
            assert candidate.word_overlap_hint == expected
    assert not list(tmp_path.iterdir()), "reading a batch writes nothing"


def test_read_batch_shows_excerpts_of_at_most_400_characters(tmp_path: Path) -> None:
    first = read_batch(BatchInput(batch=0), tmp_path).questions[0]
    assert 390 < len(first.excerpt) <= 400 and first.excerpt.endswith("…")


def test_read_batch_never_shows_the_answer_or_post_ids(tmp_path: Path) -> None:
    shown = read_batch(BatchInput(batch=1), tmp_path)
    text = repr(shown)
    for entry in pin_answers(BatchInput(batch=1), tmp_path).keys:
        for post_id in [entry.question_id, entry.original_id, *entry.candidate_ids]:
            assert str(post_id) not in text
    assert "none" not in text and "original" not in text and "url" not in text and "license" not in text


def test_read_batch_holds_no_int_but_the_batch(tmp_path: Path) -> None:
    # With the decide runner every int in a tool's output is a value the output's batch could be copied from.
    shown = read_batch(BatchInput(batch=3), tmp_path)
    ints = [shown.batch]
    for question in shown.questions:
        ints += [v for v in vars(question).values() if isinstance(v, int) and not isinstance(v, bool)]
        for candidate in question.candidates:
            ints += [v for v in vars(candidate).values() if isinstance(v, int) and not isinstance(v, bool)]
    assert ints == [3]


def test_pin_answers_has_the_fixed_composition(tmp_path: Path) -> None:
    for batch in range(FIXTURE_BATCHES):
        keys = pin_answers(BatchInput(batch=batch), tmp_path).keys
        counts = Counter(entry.answer for entry in keys)
        assert counts[Choice.NONE] == 2 and max(n for c, n in counts.items() if c is not Choice.NONE) <= 2
        assert [entry.position for entry in keys] == list(Position)


def test_batches_are_fixed(tmp_path: Path) -> None:
    def every():
        return [
            [k.question_id for k in pin_answers(BatchInput(batch=b), tmp_path).keys] for b in range(FIXTURE_BATCHES)
        ]

    first = every()
    snapshot.load.cache_clear()
    assert every() == first
    ids = [post_id for batch in first for post_id in batch]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("batch", [-1, FIXTURE_BATCHES])
def test_refuses_a_batch_out_of_range(tmp_path: Path, batch: int) -> None:
    with pytest.raises(ValueError, match="batch must be from 0"):
        read_batch(BatchInput(batch=batch), tmp_path)


def test_refuses_a_changed_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    changed = gzipped(fixture_snapshot(batches=FIXTURE_BATCHES - 1))
    monkeypatch.setattr(snapshot, "read_bytes", lambda: changed)
    with pytest.raises(RuntimeError, match="changed"):
        pin_answers(BatchInput(batch=0), tmp_path)


def accept(monkeypatch: pytest.MonkeyPatch, value: dict) -> None:
    data = gzipped(value)
    monkeypatch.setattr(snapshot, "read_bytes", lambda: data)
    monkeypatch.setattr(snapshot, "SNAPSHOT_SHA256", hashlib.sha256(data).hexdigest())


def test_refuses_a_batch_that_breaks_the_composition(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    value = fixture_snapshot()
    entry = value["batches"][0][1]  # a none question: put its original among its candidates
    entry["original"] = entry["candidates"][0]
    accept(monkeypatch, value)
    with pytest.raises(ValueError, match="composition"):
        read_batch(BatchInput(batch=0), tmp_path)


def test_refuses_candidates_out_of_hash_order(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    value = fixture_snapshot()
    value["batches"][0][0]["candidates"].reverse()
    accept(monkeypatch, value)
    with pytest.raises(ValueError, match="SHA-256"):
        read_batch(BatchInput(batch=0), tmp_path)


def test_refuses_a_missing_post(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    value = fixture_snapshot()
    del value["posts"][str(value["batches"][0][0]["candidates"][2])]
    accept(monkeypatch, value)
    with pytest.raises(ValueError, match="no post"):
        read_batch(BatchInput(batch=0), tmp_path)


def test_word_overlap_ignores_case_punctuation_and_stopwords() -> None:
    assert snapshot.word_overlap("The Mean of X?", "mean, x") == 1.0
    assert snapshot.word_overlap("variance of a sample", "variance of the mean") == round(1 / 3, 2)
    assert snapshot.word_overlap("", "the a") == 0.0
