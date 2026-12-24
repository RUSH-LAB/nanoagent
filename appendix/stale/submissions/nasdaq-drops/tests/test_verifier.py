from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import ChangesInput, ChangesOutput, DropsInput, DropsOutput
from plugin import price_changes, screen_drops

DROPS = {"as_of": "2026-10-27", "days": 5, "min_drop_percent": 5.0}


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def rebuilt(value, cls):
    return build_output(plain_output(value), cls)


def test_approves_the_tools_outputs(tmp_path: Path) -> None:
    given = build_output({"as_of": "2026-10-27", "days": 5}, ChangesInput)
    assert verifier.verify_input("price_changes", given)["valid"] is True
    made = rebuilt(price_changes(given, tmp_path), ChangesOutput)
    assert verifier.verify_output("price_changes", given, made, str(tmp_path))["valid"] is True
    given = build_output(DROPS, DropsInput)
    assert verifier.verify_input("screen_drops", given)["valid"] is True
    made = rebuilt(screen_drops(given, tmp_path), DropsOutput)
    assert verifier.verify_output("screen_drops", given, made, str(tmp_path))["valid"] is True


def test_refuses_a_malformed_window() -> None:
    for bad in ({**DROPS, "as_of": "10/27/2026"}, {**DROPS, "days": 21}, {**DROPS, "min_drop_percent": 0.0}):
        assert verifier.verify_input("screen_drops", build_output(bad, DropsInput))["valid"] is False


def test_approves_the_reference_drops_and_refuses_any_other(tmp_path: Path) -> None:
    given = build_output(DROPS, DropsInput)
    reference = rebuilt(screen_drops(given, tmp_path), DropsOutput)
    assert verifier.verify_task("find-drops", given, reference, reference, str(tmp_path))["valid"] is True

    missing = replace(reference, drops=reference.drops[:1])
    verdict = verifier.verify_task("find-drops", given, missing, reference, str(tmp_path))
    assert verdict["valid"] is False and verdict["details"]["missing"] == ["BBB"] and verdict["score"] == 0.5


def test_refuses_drops_that_contradict_their_closes_or_order(tmp_path: Path) -> None:
    given = build_output(DROPS, DropsInput)
    reference = rebuilt(screen_drops(given, tmp_path), DropsOutput)
    first, second = reference.drops
    for bad, message in (
        ([replace(first, change_percent=-6.0), second], "not the change between its closes"),
        ([second, first], "largest first"),
        ([first, replace(second, start_close=44.0, change_percent=-13.64)], None),
    ):
        verdict = verifier.verify_task("find-drops", given, replace(reference, drops=bad), reference, str(tmp_path))
        assert verdict["valid"] is False
        assert message is None or message in verdict["message"]
    other = replace(reference, days=4)
    assert "as_of or days" in verifier.verify_task("find-drops", given, other, reference, str(tmp_path))["message"]
