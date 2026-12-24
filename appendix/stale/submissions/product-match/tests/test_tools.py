from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from conftest import FIXTURE_BATCHES, fixture_rows, gzipped

from contract import BatchInput, Slot
from plugin import wdc
from plugin.pairs import pin_pairs, read_pairs


def test_read_pairs_shows_one_whole_batch_in_slot_order(tmp_path: Path) -> None:
    output = read_pairs(BatchInput(batch=4), tmp_path)
    assert output.batch == 4
    assert [pair.slot for pair in output.pairs] == list(Slot)
    for pair in output.pairs:
        assert pair.title_overlap == wdc.title_overlap(pair.left.title, pair.right.title)
    assert not list(tmp_path.iterdir()), "reading a batch writes nothing"


def test_read_pairs_cleans_crawl_artifacts_and_shortens_descriptions(tmp_path: Path) -> None:
    left = read_pairs(BatchInput(batch=0), tmp_path).pairs[0].left
    assert '"' not in left.title and "@en" not in left.title
    assert left.title.startswith("Acme Camera X")
    assert left.brand == "Acme"
    assert left.description is not None and len(left.description) == 300 and left.description.endswith("…")


def test_read_pairs_never_shows_the_answer(tmp_path: Path) -> None:
    shown = repr(read_pairs(BatchInput(batch=1), tmp_path))
    for key in pin_pairs(BatchInput(batch=1), tmp_path).keys:
        assert key.pair_id not in shown
    assert "same" not in shown and "label" not in shown


def test_pin_pairs_has_two_to_four_matches_by_batch(tmp_path: Path) -> None:
    for batch in range(FIXTURE_BATCHES):
        keys = pin_pairs(BatchInput(batch=batch), tmp_path).keys
        assert sum(key.same for key in keys) == 2 + batch % 3
        assert [key.slot for key in keys] == list(Slot)


def test_batches_are_fixed_and_never_reuse_a_pair(tmp_path: Path) -> None:
    first = [[key.pair_id for key in pin_pairs(BatchInput(batch=b), tmp_path).keys] for b in range(FIXTURE_BATCHES)]
    wdc.load.cache_clear()
    again = [[key.pair_id for key in pin_pairs(BatchInput(batch=b), tmp_path).keys] for b in range(FIXTURE_BATCHES)]
    assert first == again
    every = [pair_id for batch in first for pair_id in batch]
    assert len(every) == len(set(every))


def test_batches_do_not_depend_on_the_file_order() -> None:
    rows = fixture_rows()
    forward = wdc.cut(wdc.parse(gzipped(rows)), FIXTURE_BATCHES)
    backward = wdc.cut(wdc.parse(gzipped(list(reversed(rows)))), FIXTURE_BATCHES)
    assert [[r.pair_id for r in batch] for batch in forward] == [[r.pair_id for r in batch] for batch in backward]


@pytest.mark.parametrize("batch", [-1, FIXTURE_BATCHES])
def test_refuses_a_batch_out_of_range(tmp_path: Path, batch: int) -> None:
    with pytest.raises(ValueError, match="batch must be from 0"):
        read_pairs(BatchInput(batch=batch), tmp_path)


def test_refuses_a_changed_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    changed = gzipped(fixture_rows()[:-1])
    monkeypatch.setattr(wdc, "fetch_bytes", lambda: changed)
    with pytest.raises(RuntimeError, match="changed"):
        pin_pairs(BatchInput(batch=0), tmp_path)


def test_refuses_a_label_that_is_not_0_or_1(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    rows = fixture_rows()
    rows[3]["label"] = "maybe"
    data = gzipped(rows)
    monkeypatch.setattr(wdc, "fetch_bytes", lambda: data)
    monkeypatch.setattr(wdc, "SOURCE_SHA256", hashlib.sha256(data).hexdigest())
    with pytest.raises(ValueError, match="label"):
        read_pairs(BatchInput(batch=0), tmp_path)


def test_refuses_a_file_too_small_for_its_batches() -> None:
    with pytest.raises(ValueError, match="too few pairs"):
        wdc.cut(wdc.parse(gzipped(fixture_rows(same=5, different=20))), FIXTURE_BATCHES)


def test_clean_keeps_text_and_drops_crawl_tags() -> None:
    assert wdc.clean(' "GoPro HDMI Cable"@en Cable AHDMC-301 - Filmtools"@en') == "GoPro HDMI Cable Cable AHDMC-301 - Filmtools"
    assert wdc.clean('"C@nonical"@en-us') == "C@nonical"
    assert wdc.clean("   ") is None and wdc.clean(None) is None
